"""H1 (secondary, predictive) and H2 (exploratory) analyses.

Decision unit: one latest-value coupler selection per backend x gate (cz, rzz) x weekly cutoff.
This is an OUTCOME analysis: it reads vendor-reported gate_error values, so it must only
receive rows through the fail-closed reader (development by default). Pure Python.

H1 outcome views (reported together): raw absolute change at the selected coupler's next
new measurement; the measurement-to-measurement interval; change per hour; next-snapshot
reported regret. Predictors: benchmark age of the selected coupler; backend age.
Statistics per backend x gate stratum, combined as a stratum-size-weighted mean; partial
Spearman via rank residualization. No causal claim.

H2 rules (exploratory, fixed 2026-11-30): R1 exclude stragglers (age > snapshot median + 24 h);
R2 rolling-4 mean when snapshot median age > 72 h, else latest; R3 defer when snapshot median
age > 72 h. Reported: intervention count/rate and paired differences vs latest.
"""

from __future__ import annotations

import math
import random
import statistics
from collections import defaultdict
from typing import Iterable, Mapping

from .timestamp_audit import _hours, _parse_time, quantile

GATES = ("cz", "rzz")
UNAVAILABLE = 1.0
STALE_H = 72.0
STRAGGLER_H = 24.0


# ---------- rank statistics ----------
def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        average = (i + j) / 2 + 1
        for k in range(i, j + 1):
            out[order[k]] = average
        i = j + 1
    return out


def pearson(x: list[float], y: list[float]) -> float | None:
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx <= 0 or syy <= 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy)


def spearman(x: list[float], y: list[float]) -> float | None:
    return pearson(ranks(x), ranks(y))


def _residualize(y: list[float], controls: list[list[float]]) -> list[float] | None:
    """OLS residuals of y on [1, controls...] (small k; Gaussian elimination)."""
    n, k = len(y), len(controls) + 1
    design = [[1.0] + [c[i] for c in controls] for i in range(n)]
    xtx = [[sum(design[r][a] * design[r][b] for r in range(n)) for b in range(k)] for a in range(k)]
    xty = [sum(design[r][a] * y[r] for r in range(n)) for a in range(k)]
    m = [row[:] + [v] for row, v in zip(xtx, xty)]
    for col in range(k):
        pivot = max(range(col, k), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) < 1e-12:
            return None
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(k):
            if r != col:
                factor = m[r][col] / m[col][col]
                m[r] = [a - factor * b for a, b in zip(m[r], m[col])]
    beta = [m[i][k] / m[i][i] for i in range(k)]
    return [y[i] - sum(beta[j] * design[i][j] for j in range(k)) for i in range(n)]


def partial_spearman(x: list[float], y: list[float], controls: list[list[float]]) -> float | None:
    if len(x) < len(controls) + 3:
        return None
    rc = [ranks(c) for c in controls]
    rx = _residualize(ranks(x), rc)
    ry = _residualize(ranks(y), rc)
    if rx is None or ry is None:
        return None
    return pearson(rx, ry)


# ---------- decisions ----------
def load_groups(rows: Iterable[Mapping]) -> dict:
    """{(backend, gate): sorted [(decision_time, backend_cal, {coupler: (value, measured_dt, age_h)})]}"""
    groups: dict[tuple, dict] = defaultdict(dict)
    calibration: dict[tuple, str] = {}
    for row in rows:
        gate = row["entity"].split(":", 1)[0]
        if row["metric"] != "gate_error" or gate not in GATES:
            continue
        value = float(row["value"])
        if value >= UNAVAILABLE:
            continue
        decision = row["decision_time"]
        measured = _parse_time(row["measured_at"])
        age = _hours(_parse_time(decision), measured)
        if age < 0:
            continue
        qubits = sorted(int(q) for q in row["entity"].split(":", 1)[1].split(","))
        coupler = f"{gate}:{qubits[0]},{qubits[1]}"
        key = (row["backend"], gate)
        calibration[(row["backend"], decision)] = row["backend_calibration_time"]
        snapshot = groups[key].setdefault(decision, {})
        previous = snapshot.get(coupler)
        if previous is not None and previous[0] != value:
            raise ValueError(f"directional value mismatch {key} {decision} {coupler}")
        if previous is None or measured < previous[1]:
            snapshot[coupler] = (value, measured, age)
    return {
        key: [(t, calibration[(key[0], t)], snaps[t]) for t in sorted(snaps)]
        for key, snaps in groups.items()
    }


def _snapshot_median_age(candidates: dict) -> float:
    return quantile(sorted(c[2] for c in candidates.values()), 0.5)


def build_decisions(groups: dict) -> list[dict]:
    decisions = []
    for (backend, gate), sequence in groups.items():
        history: dict[str, list] = defaultdict(list)
        seen: dict[str, set] = defaultdict(set)
        for step, (t, calibration, current) in enumerate(sequence):
            for name, (value, measured, _) in current.items():
                if measured not in seen[name]:
                    history[name].append(value)
                    seen[name].add(measured)
            if len(current) < 2 or step + 1 >= len(sequence):
                continue
            future = sequence[step + 1][2]
            selected = min(current, key=lambda n: (current[n][0], n))
            value, measured, age = current[selected]
            backend_age = _hours(_parse_time(t), _parse_time(calibration))
            raw_change = interval = None
            for _, _, later in sequence[step + 1:]:
                if selected in later and later[selected][1] != measured:
                    raw_change = abs(later[selected][0] - value)
                    interval = _hours(later[selected][1], measured)
                    break
            comparable = set(current) & set(future)
            oracle = min((future[n][0] for n in comparable), default=None)

            def regret(name):
                return (future[name][0] - oracle) if (oracle is not None and name in future) else None

            median_age = _snapshot_median_age(current)
            fresh = {n: c for n, c in current.items() if c[2] <= median_age + STRAGGLER_H}
            r1 = min(fresh, key=lambda n: (fresh[n][0], n))
            if median_age > STALE_H:
                rolling = {n: statistics.fmean(history[n][-4:]) for n in current}
                r2 = min(rolling, key=lambda n: (rolling[n], n))
            else:
                r2 = selected
            decisions.append(
                {
                    "backend": backend, "gate": gate, "decision_time": t, "week": step,
                    "benchmark_age_h": age, "backend_age_h": backend_age,
                    "raw_change": raw_change, "interval_h": interval,
                    "change_per_h": (raw_change / interval) if raw_change is not None and interval else None,
                    "regret_latest": regret(selected),
                    "snapshot_median_age_h": median_age,
                    "r1_selected_differs": r1 != selected, "regret_r1": regret(r1),
                    "r2_selected_differs": r2 != selected, "regret_r2": regret(r2),
                    "r3_defers": median_age > STALE_H,
                }
            )
    return decisions


# ---------- H1 ----------
H1_STATS = (
    ("spearman_benchmark_age_vs_raw_change", lambda d: spearman(*_pair(d, "benchmark_age_h", "raw_change"))),
    ("spearman_benchmark_age_vs_regret", lambda d: spearman(*_pair(d, "benchmark_age_h", "regret_latest"))),
    ("spearman_backend_age_vs_raw_change", lambda d: spearman(*_pair(d, "backend_age_h", "raw_change"))),
    ("spearman_backend_age_vs_regret", lambda d: spearman(*_pair(d, "backend_age_h", "regret_latest"))),
    ("partial_benchmark_age_vs_regret_given_backend_age", lambda d: _partial(d, "regret_latest", ["backend_age_h"])),
    ("partial_benchmark_age_vs_raw_change_given_backend_age_and_interval", lambda d: _partial(d, "raw_change", ["backend_age_h", "interval_h"])),
    ("spearman_benchmark_age_vs_change_per_h", lambda d: spearman(*_pair(d, "benchmark_age_h", "change_per_h"))),
)


def _pair(decisions, x, y):
    rows = [(d[x], d[y]) for d in decisions if d[x] is not None and d[y] is not None]
    return [a for a, _ in rows], [b for _, b in rows]


def _partial(decisions, y, controls):
    rows = [d for d in decisions if d[y] is not None and all(d[c] is not None for c in controls)]
    return partial_spearman([d["benchmark_age_h"] for d in rows], [d[y] for d in rows], [[d[c] for d in rows] for c in controls])


def stratified(decisions: list[dict], statistic) -> float | None:
    by_stratum = defaultdict(list)
    for d in decisions:
        by_stratum[(d["backend"], d["gate"])].append(d)
    total = weight = 0.0
    for rows in by_stratum.values():
        value = statistic(rows)
        if value is not None:
            total += value * len(rows)
            weight += len(rows)
    return total / weight if weight else None


def _resample_weeks(decisions, rng, block):
    by_backend = defaultdict(lambda: defaultdict(list))
    for d in decisions:
        by_backend[d["backend"]][d["week"]].append(d)
    sample = []
    for weeks in by_backend.values():
        ordered = sorted(weeks)
        chosen = []
        while len(chosen) < len(ordered):
            start = rng.randrange(len(ordered))
            chosen.extend(ordered[(start + i) % len(ordered)] for i in range(block))
        for week in chosen[: len(ordered)]:
            sample.extend(weeks[week])
    return sample


def h1(decisions, replicates=2000, block=4, seed=20261130) -> dict:
    point = {name: stratified(decisions, fn) for name, fn in H1_STATS}
    rng = random.Random(seed)
    draws = defaultdict(list)
    for _ in range(replicates):
        sample = _resample_weeks(decisions, rng, block)
        for name, fn in H1_STATS:
            value = stratified(sample, fn)
            if value is not None:
                draws[name].append(value)
    return {
        name: {
            "estimate": point[name],
            "interval_95": ([quantile(sorted(draws[name]), 0.025), quantile(sorted(draws[name]), 0.975)] if draws[name] else None),
            "valid_replicates": len(draws[name]),
        }
        for name, _ in H1_STATS
    }


# ---------- H2 ----------
def _tail(values):
    ordered = sorted(values)
    p95 = quantile(ordered, 0.95)
    tail = [v for v in ordered if v >= p95]
    return p95, statistics.fmean(tail)


def _h2_point(decisions):
    out = {}
    base = [d["regret_latest"] for d in decisions if d["regret_latest"] is not None]
    if not base:
        return out
    b_p95, b_cvar = _tail(base)
    b_mean = statistics.fmean(base)
    for rule in ("r1", "r2"):
        values = [d[f"regret_{rule}"] for d in decisions if d[f"regret_{rule}"] is not None]
        if values:
            p95, cvar = _tail(values)
            out[rule] = {"mean": statistics.fmean(values) - b_mean, "p95": p95 - b_p95, "cvar95": cvar - b_cvar}
    committed = [d["regret_latest"] for d in decisions if not d["r3_defers"] and d["regret_latest"] is not None]
    if committed:
        p95, cvar = _tail(committed)
        out["r3"] = {"mean": statistics.fmean(committed) - b_mean, "p95": p95 - b_p95, "cvar95": cvar - b_cvar}
    return out


def h2(decisions, replicates=2000, block=4, seed=20261131) -> dict:
    n = len(decisions)
    interventions = {
        "r1": sum(d["r1_selected_differs"] for d in decisions),
        "r2": sum(d["r2_selected_differs"] for d in decisions),
        "r3": sum(d["r3_defers"] for d in decisions),
    }
    point = _h2_point(decisions)
    rng = random.Random(seed)
    draws = defaultdict(lambda: defaultdict(list))
    for _ in range(replicates):
        for rule, stats in _h2_point(_resample_weeks(decisions, rng, block)).items():
            for metric, value in stats.items():
                draws[rule][metric].append(value)
    result = {"decisions": n, "interventions": {r: {"count": c, "rate": c / n if n else None} for r, c in interventions.items()}}
    for rule, stats in point.items():
        result[rule] = {}
        for metric, value in stats.items():
            values = sorted(draws[rule][metric])
            interval = [quantile(values, 0.025), quantile(values, 0.975)] if values else None
            includes_zero = interval is not None and interval[0] <= 0 <= interval[1]
            result[rule][metric] = {
                "difference_vs_latest": value,
                "interval_95": interval,
                "reading": "direction not determined (underpowered)" if includes_zero else "interval excludes zero",
            }
    return result

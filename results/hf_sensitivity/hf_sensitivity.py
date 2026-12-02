"""HF external sensitivity analysis (DEV-013, DEV-014). NOT a replication of F3.

Source: Hugging Face `phanerozoic/qiskit-calibration-drift` (third party), pinned revision.
Only timestamp and key columns are ever read (READ_COLUMNS); metric values, value-derived
flags (is_new_measurement, is_failure_ceiling) and environment columns are never loaded.

F3-HF (event-weighted): one row per calibration event
  key = (backend, property, min(qubit_a, qubit_b), max(...), calibrated_time),
  first observation kept (earliest observed_time);
  u_h = snapshot_update_time - calibrated_time, in hours.
  This differs from registered F3, which weights by component appearance per retrieved snapshot.
  Run only after forward-window analyses exist (guard in run_f3_hf).

F4-HF: for each published layout component, exact benchmark age at the selection time
  = t_sel - latest calibrated_time <= t_sel, read with a row filter calibrated_time <= max t_sel.
"""

from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from quantum_calibration_staleness.timestamp_audit import quantile  # noqa: E402

READ_COLUMNS = (
    "backend", "property_family", "property", "qubit_a", "qubit_b",
    "observed_time", "calibrated_time", "snapshot_update_time",
)
FORBIDDEN_COLUMNS = ("value", "is_new_measurement", "is_failure_ceiling", "unit", "chipwide_recal_event_id")
BACKENDS = ("ibm_fez", "ibm_kingston", "ibm_marrakesh")
# (property_family, property) -> registered F3 family label. Unknown pairs are counted, never guessed.
FAMILY_MAP = {
    ("cz_error", "cz_gate_error"): "cz|gate_error",
    ("rzz_error", "rzz_gate_error"): "rzz|gate_error",
    ("readout_error", "readout_error"): "qubit|readout_error",
    ("T1", "T1"): "qubit|T1",
    ("T2", "T2"): "qubit|T2",
}
THRESHOLDS_H = (24.0, 72.0, 168.0)
FORWARD_SUMMARY = ROOT / "data" / "summaries" / "f3_tables_forward_blind.json"
LABEL = ("event-weighted external sensitivity analysis on a third-party archive (DEV-013); "
         "estimand differs from registered snapshot-appearance-weighted F3; not a replication")


class GuardError(RuntimeError):
    pass


def _ts(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        text = str(value)
        if text in ("", "NaT", "nan", "None", "<NA>"):
            return None
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if hasattr(dt, "to_pydatetime"):
        dt = dt.to_pydatetime()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _qubit(value) -> int | None:
    if value is None:
        return None
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return None if f != f else int(f)


def read_rows(files: list[Path], max_calibrated_time: datetime | None = None) -> list[dict]:
    """Read only READ_COLUMNS from parquet files (optionally row-filtered on calibrated_time)."""
    import pyarrow.parquet as pq  # local import so tests can run the pure functions without pyarrow

    rows: list[dict] = []
    filters = [("calibrated_time", "<=", max_calibrated_time)] if max_calibrated_time else None
    for f in files:
        table = pq.read_table(f, columns=list(READ_COLUMNS), filters=filters)
        assert not set(table.column_names) & set(FORBIDDEN_COLUMNS)
        rows.extend(table.to_pylist())
    return rows


def events(rows: list[dict]) -> dict:
    """Deduplicate to calibration events; return events plus value-free counts."""
    first: dict[tuple, dict] = {}
    counts = defaultdict(int)
    unmapped = defaultdict(int)
    for r in rows:
        extra = set(r) - set(READ_COLUMNS)
        if extra:
            raise GuardError(f"non-timestamp columns supplied: {sorted(extra)}")
        if r["backend"] not in BACKENDS:
            counts["other_backend"] += 1
            continue
        family = FAMILY_MAP.get((r["property_family"], r["property"]))
        if family is None:
            unmapped[f'{r["property_family"]}|{r["property"]}'] += 1
            continue
        qa, qb = _qubit(r["qubit_a"]), _qubit(r["qubit_b"])
        pair = (qa, None) if qb is None else (min(qa, qb), max(qa, qb))
        cal, obs, upd = _ts(r["calibrated_time"]), _ts(r["observed_time"]), _ts(r["snapshot_update_time"])
        if cal is None or obs is None:
            counts["missing_time"] += 1
            continue
        key = (r["backend"], family, pair, cal)
        prev = first.get(key)
        if prev is None or obs < prev["observed"]:
            first[key] = {"backend": r["backend"], "family": family, "pair": pair,
                          "calibrated": cal, "observed": obs, "updated": upd}
    out, excluded = [], defaultdict(lambda: {"missing_snapshot_update_time": 0, "order_violation": 0})
    for e in first.values():
        k = (e["backend"], e["family"])
        if e["updated"] is None:
            excluded[k]["missing_snapshot_update_time"] += 1
        elif e["observed"] < e["calibrated"]:
            excluded[k]["order_violation"] += 1
        else:
            e["u_h"] = (e["updated"] - e["calibrated"]).total_seconds() / 3600
            out.append(e)
    return {"events": out, "excluded": dict(excluded), "counts": dict(counts), "unmapped": dict(unmapped),
            "duplicate_rows_collapsed": len(rows) - sum(counts.values()) - sum(unmapped.values()) - len(first)}


def statistics_of(values: list[float]) -> dict:
    v = sorted(values)
    n = len(v)
    out = {"events": n, "median_u_h": quantile(v, 0.5) if n else None}
    for t in THRESHOLDS_H:
        out[f"share_u_gt_{int(t)}h"] = (sum(x > t for x in v) / n) if n else None
    return out


def _week(dt: datetime) -> str:
    iso = dt.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def f3_tables(ev: list[dict], replicates: int = 2000, block: int = 4, seed: int = 20261130) -> list[dict]:
    """Per backend and pooled, per family; circular block bootstrap over ISO weeks of first observation."""
    by = defaultdict(lambda: defaultdict(list))  # (backend, family) -> week -> [u]
    for e in ev:
        by[(e["backend"], e["family"])][_week(e["observed"])].append(e["u_h"])
    families = sorted({f for _, f in by})
    backends = sorted({b for b, _ in by})
    rows = []
    for family in families:
        for bset in [(b,) for b in backends if (b, family) in by] + [tuple(b for b in backends if (b, family) in by)]:
            per = {b: by[(b, family)] for b in bset}
            point = statistics_of([u for weeks in per.values() for us in weeks.values() for u in us])
            rng = random.Random(f"{seed}|hf|{'+'.join(bset)}|{family}")
            draws = defaultdict(list)
            for _ in range(replicates):
                pooled = []
                for weeks in per.values():
                    keys = sorted(weeks)
                    sampled = []
                    while len(sampled) < len(keys):
                        s = rng.randrange(len(keys))
                        sampled.extend(keys[(s + i) % len(keys)] for i in range(block))
                    for k in sampled[: len(keys)]:
                        pooled.extend(weeks[k])
                for k, v in statistics_of(pooled).items():
                    if k != "events" and v is not None:
                        draws[k].append(v)
            rows.append({"backend": bset[0] if len(bset) == 1 else "all_backends", "family": family,
                         "weeks": sum(len(w) for w in per.values()), **point,
                         "interval_95": {k: [quantile(sorted(v), 0.025), quantile(sorted(v), 0.975)] for k, v in draws.items()}})
    return rows


def f4_ages(ev_all: list[dict], layouts: dict) -> list[dict]:
    """Exact component benchmark age at each published selection time, from HF event history."""
    hist = defaultdict(list)
    for e in ev_all:
        hist[(e["backend"], e["family"], e["pair"])].append(e["calibrated"])
    for v in hist.values():
        v.sort()
    coverage_start = {b: min((e["observed"] for e in ev_all if e["backend"] == b), default=None) for b in BACKENDS}
    results = []
    for campaign in layouts["campaigns"]:
        groups = defaultdict(lambda: {"layouts": 0, "components": {}})
        for circuit in campaign["circuits"]:
            b = circuit["backend"]
            snap = campaign["snapshots"][b]
            t_sel, updated = _ts(snap["selection_time"]), _ts(snap["actual_update_datetime"])
            g = groups[b]
            g["layouts"] += 1
            g["t_sel"], g["backend_age_h"] = t_sel, (t_sel - updated).total_seconds() / 3600
            q = sorted(set(int(x) for x in circuit["physical_qubits"]))
            comps = [(b, fam, (x, None)) for x in q for fam in ("qubit|T1", "qubit|T2", "qubit|readout_error")]
            comps += [k for k in hist if k[0] == b and k[1] == "cz|gate_error" and k[2][1] is not None and set(k[2]) <= set(q)]
            for k in comps:
                if k in g["components"]:
                    continue
                times = [c for c in hist.get(k, []) if c <= t_sel]
                start = coverage_start.get(b)
                if times and start is not None and start <= t_sel:
                    g["components"][k] = {"status": "exact_hf", "age_h": (t_sel - times[-1]).total_seconds() / 3600}
                else:
                    g["components"][k] = {"status": "unidentified_hf", "age_h": None}
        for b, g in sorted(groups.items()):
            ages = [c["age_h"] for c in g["components"].values() if c["status"] == "exact_hf"]
            n = len(ages)
            by_metric = defaultdict(lambda: {"exact_hf": 0, "unidentified_hf": 0})
            for k, c in g["components"].items():
                by_metric[k[1]][c["status"]] += 1
            results.append({
                "campaign": campaign["campaign"], "backend": b, "selection_time": g["t_sel"].isoformat(),
                "published_backend_age_h": g["backend_age_h"], "layouts": g["layouts"],
                "distinct_components": len(g["components"]), "identification_by_family": dict(by_metric),
                "exact_component_age_h": {"n": n, "median": quantile(sorted(ages), 0.5) if n else None,
                                          "max": max(ages) if n else None},
                "share_component_age_gt_backend_age": (sum(a > g["backend_age_h"] for a in ages) / n) if n else None,
                "share_component_age_gt_backend_age_plus_24h": (sum(a > g["backend_age_h"] + 24 for a in ages) / n) if n else None,
            })
    return results


def require_forward_done(path: Path = FORWARD_SUMMARY) -> None:
    if not path.exists():
        raise GuardError(f"refused: {path.name} not found; the full-range HF F3 run overlaps the "
                         "forward window and waits until forward analyses exist (DEV-014)")

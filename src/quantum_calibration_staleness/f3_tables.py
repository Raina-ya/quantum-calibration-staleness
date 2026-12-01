"""F3: how much the backend timestamp understates per-property benchmark age.

u = last_update_date - measured_at (hours) for each canonical, available component
appearance without a cutoff-order violation. Reads SAFE_FIELDS only (via
timestamp_audit.canonicalize); never touches metric values.

Uncertainty: circular block bootstrap over each backend's weekly snapshots
(whole snapshots resampled, preserving within-snapshot dependence).
"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Iterable, Mapping

from .timestamp_audit import _hours, _parse_time, canonicalize, quantile

FAMILIES = {
    ("gate", "cz", "gate_error"): "cz|gate_error",
    ("gate", "rzz", "gate_error"): "rzz|gate_error",
    ("qubit", "-", "readout_error"): "qubit|readout_error",
    ("qubit", "-", "T1"): "qubit|T1",
    ("qubit", "-", "T2"): "qubit|T2",
}
THRESHOLDS_H = (24.0, 72.0, 168.0)


def collect(rows: Iterable[Mapping]) -> dict:
    """{(backend, family): {decision_time: [u_hours, ...]}} plus exclusion counts."""
    components, _ = canonicalize(rows)
    data: dict[tuple, dict] = defaultdict(lambda: defaultdict(list))
    excluded = defaultdict(lambda: {"unavailable": 0, "cutoff_violation": 0})
    for c in components:
        family = FAMILIES.get((c["entity_type"], c["gate"], c["metric"]))
        if family is None:
            continue
        key = (c["backend"], family)
        if not c["available"]:
            excluded[key]["unavailable"] += 1
            continue
        decision = _parse_time(c["decision_time"])
        measured = _parse_time(c["measured_at"])
        if _hours(decision, measured) < 0:
            excluded[key]["cutoff_violation"] += 1
            continue
        u = _hours(_parse_time(c["backend_calibration_time"]), measured)
        data[key][c["decision_time"]].append(u)
    return {"data": data, "excluded": excluded}


def statistics_of(values: list[float]) -> dict:
    ordered = sorted(values)
    n = len(ordered)
    out = {"appearances": n, "median_u_h": quantile(ordered, 0.5) if n else None}
    for t in THRESHOLDS_H:
        out[f"share_u_gt_{int(t)}h"] = (sum(v > t for v in ordered) / n) if n else None
    return out


def _resample(snapshots: list[str], rng: random.Random, block: int) -> list[str]:
    ordered = sorted(snapshots)
    sampled: list[str] = []
    while len(sampled) < len(ordered):
        start = rng.randrange(len(ordered))
        sampled.extend(ordered[(start + i) % len(ordered)] for i in range(block))
    return sampled[: len(ordered)]


def tables(collected: dict, replicates: int = 2000, block: int = 4, seed: int = 20261130) -> list[dict]:
    data = collected["data"]
    rows = []
    families = sorted({family for _, family in data})
    backends = sorted({backend for backend, _ in data})
    targets = [((b,), f) for f in families for b in backends if (b, f) in data] + [(tuple(backends), f) for f in families]
    for backend_set, family in targets:
        per_backend = {b: data[(b, family)] for b in backend_set if (b, family) in data}
        if not per_backend:
            continue
        point = statistics_of([u for snaps in per_backend.values() for values in snaps.values() for u in values])
        rng = random.Random(f"{seed}|{'+'.join(backend_set)}|{family}")
        draws = defaultdict(list)
        for _ in range(replicates):
            pooled = []
            for b, snaps in per_backend.items():
                for snapshot in _resample(list(snaps), rng, block):
                    pooled.extend(snaps[snapshot])
            for key, value in statistics_of(pooled).items():
                if key != "appearances" and value is not None:
                    draws[key].append(value)
        intervals = {
            key: [quantile(sorted(values), 0.025), quantile(sorted(values), 0.975)] for key, values in draws.items()
        }
        rows.append(
            {
                "backend": backend_set[0] if len(backend_set) == 1 else "all_backends",
                "family": family,
                "snapshots": sum(len(s) for s in per_backend.values()),
                **point,
                "interval_95": intervals,
                "excluded": {b: collected["excluded"].get((b, family), {"unavailable": 0, "cutoff_violation": 0}) for b in per_backend},
            }
        )
    return rows

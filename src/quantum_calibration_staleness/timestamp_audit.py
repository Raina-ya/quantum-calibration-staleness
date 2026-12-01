"""Metadata-only timestamp integrity audit and snapshot-level staleness diagnostic.

Every function here reads rows exclusively through :data:`SAFE_FIELDS` (one key
at a time); it never reads, copies, iterates over, sorts, aggregates, or hashes
a metric ``value``. Availability comes from an explicit boolean column created by
``scripts/build_safe_timestamp_projection.py``; this module never compares a
metric value against a sentinel.

Outputs are metadata-derived diagnostics of vendor timestamp bookkeeping. They
are not measurements of latent hardware health or of application performance.
"""

from __future__ import annotations

import math
from collections import defaultdict
from datetime import datetime
from typing import Iterable, Mapping

SAFE_FIELDS = (
    "backend",
    "decision_time",
    "backend_calibration_time",
    "entity_type",
    "entity",
    "metric",
    "measured_at",
    "split",
    "available",
    "availability_source",
)
FORBIDDEN_FIELDS = ("value", "unit", "age_hours", "event_id", "source_file")
AGE_THRESHOLDS_H = (24.0, 72.0, 168.0)
FRESH_MAX_H = 24.0
AGING_MAX_H = 72.0
WEEK_H = 168.0
STRAGGLER_MARGIN_H = 24.0
# Pre-specified core fields for analysis comparability (entity_type, gate, metric).
CORE_ANALYSIS_FIELDS = (
    ("gate", "cz", "gate_error"),
    ("gate", "rzz", "gate_error"),
    ("qubit", "-", "T1"),
    ("qubit", "-", "T2"),
    ("qubit", "-", "readout_error"),
)
REGIME_DEFINITIONS = {
    "full_telemetry_schema_regime": (
        "Full signature: set of (entity_type, gate, metric) present in the snapshot. Primary data-integrity view; "
        "transient gates (e.g. xslow) and new gates (e.g. measure_2) are genuine telemetry schema differences."
    ),
    "metric_vocabulary_regime": (
        "Coarse vocabulary view: set of metric names only. Retained as the historical comparison to the earlier "
        "audit; must not be called a complete schema regime."
    ),
    "analysis_eligibility_regime": (
        "Presence pattern of the pre-specified core fields (cz/rzz gate_error, T1, T2, readout_error). Used only to "
        "judge comparability across backends and time; unaffected by unrelated fields such as xslow, measure_2, "
        "or threshold."
    ),
}


class AuditDataError(ValueError):
    """Inconsistent metadata that the audit refuses to paper over."""


def _parse_time(text: str) -> datetime:
    text = text.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        raise AuditDataError(f"timestamp without timezone: {text}")
    return parsed


def _hours(later: datetime, earlier: datetime) -> float:
    return (later - earlier).total_seconds() / 3600.0


def _bool(text: str) -> bool:
    lowered = str(text).strip().lower()
    if lowered in {"true", "1"}:
        return True
    if lowered in {"false", "0"}:
        return False
    raise AuditDataError(f"availability must be an explicit boolean, got {text!r}")


def safe_view(row: Mapping) -> dict:
    """Extract only SAFE_FIELDS, one key at a time. Never touches other keys."""
    return {field: row[field] for field in SAFE_FIELDS}


def canonical_entity(entity_type: str, entity: str) -> tuple[str, str]:
    """Return (gate_name, canonical_entity). Two-qubit gates become undirected pairs."""
    if entity_type != "gate":
        return "-", str(entity)
    gate, _, qubits = str(entity).partition(":")
    if not qubits:
        return gate, gate
    ordered = sorted(int(q) for q in qubits.split(","))
    return gate, f"{gate}:{','.join(map(str, ordered))}"


def quantile(sorted_values: list[float], probability: float) -> float:
    """Linear-interpolation quantile (type 7) of an already sorted list."""
    if not sorted_values:
        raise ValueError("empty")
    position = (len(sorted_values) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return sorted_values[lower]
    weight = position - lower
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight


def describe(values: Iterable[float]) -> dict | None:
    ordered = sorted(values)
    if not ordered:
        return None
    return {
        "count": len(ordered),
        "min": ordered[0],
        "p10": quantile(ordered, 0.10),
        "p25": quantile(ordered, 0.25),
        "median": quantile(ordered, 0.50),
        "p75": quantile(ordered, 0.75),
        "p90": quantile(ordered, 0.90),
        "p99": quantile(ordered, 0.99),
        "max": ordered[-1],
    }


def snapshot_label(median_age_h: float) -> str:
    if median_age_h <= FRESH_MAX_H:
        return "fresh"
    if median_age_h <= AGING_MAX_H:
        return "aging"
    return "stale"


def canonicalize(rows: Iterable[Mapping]) -> tuple[list[dict], dict]:
    """Collapse directional duplicates into undirected components.

    Key: (backend, decision_time, entity_type, canonical entity, metric). The older
    measurement time is kept (conservative). Availability must agree across
    directions; disagreement is a hard error.
    """
    merged: dict[tuple, dict] = {}
    stats = {"input_rows": 0, "directional_duplicates_merged": 0, "directional_time_disagreements": 0}
    for raw in rows:
        row = safe_view(raw)
        stats["input_rows"] += 1
        gate, entity = canonical_entity(row["entity_type"], row["entity"])
        key = (row["backend"], row["decision_time"], row["entity_type"], entity, row["metric"])
        record = {
            "backend": row["backend"],
            "decision_time": row["decision_time"],
            "backend_calibration_time": row["backend_calibration_time"],
            "entity_type": row["entity_type"],
            "gate": gate,
            "entity": entity,
            "metric": row["metric"],
            "measured_at": row["measured_at"],
            "available": _bool(row["available"]),
            "availability_source": row["availability_source"],
        }
        previous = merged.get(key)
        if previous is None:
            merged[key] = record
            continue
        stats["directional_duplicates_merged"] += 1
        if previous["available"] != record["available"]:
            raise AuditDataError(f"directional availability disagreement for {key}")
        if previous["measured_at"] != record["measured_at"]:
            stats["directional_time_disagreements"] += 1
            if _parse_time(record["measured_at"]) < _parse_time(previous["measured_at"]):
                previous["measured_at"] = record["measured_at"]
    return list(merged.values()), stats


def _regimes(schema: dict, projector) -> dict:
    """Assign regimes per backend for one definition; signatures come from `projector(fields)`."""
    per_backend = {}
    sequences = {}
    for backend, by_time in sorted(schema.items()):
        signatures: dict[tuple, list[str]] = {}
        sequence = []
        for decision_time in sorted(by_time):
            signature = projector(by_time[decision_time])
            signatures.setdefault(signature, []).append(decision_time)
            if not sequence or sequence[-1][0] != signature:
                sequence.append((signature, decision_time))
        ordered = sorted(signatures.items(), key=lambda kv: kv[1][0])
        index = {signature: i for i, (signature, _) in enumerate(ordered)}
        per_backend[backend] = {
            "regime_count": len(ordered),
            "regimes": [
                {
                    "regime": index[signature],
                    "snapshots": len(times),
                    "first_decision_time": times[0],
                    "last_decision_time": times[-1],
                    "signature": list(signature),
                }
                for signature, times in ordered
            ],
            "change_points": [time for _, time in sequence[1:]],
        }
        sequences[backend] = [signature for signature, _ in sequence]
    distinct_sequences = {tuple(seq) for seq in sequences.values()}
    return {
        "per_backend": per_backend,
        "identical_signature_sequence_across_backends": len(distinct_sequences) == 1 if sequences else None,
    }


def _group_key(component: dict) -> str:
    return "|".join((component["backend"], component["entity_type"], component["gate"], component["metric"]))


def run_audit(rows: Iterable[Mapping]) -> dict:
    """Compute the audit from metadata rows. Returns a JSON-serializable dict."""
    components, canon_stats = canonicalize(rows)

    groups: dict[str, dict] = defaultdict(
        lambda: {
            "component_age_h": [],
            "backend_age_h": {},
            "understatement_h": [],
            "appearances": 0,
            "unavailable": 0,
            "component_cutoff_violations": 0,
            "backend_cutoff_violations": set(),
            "events": defaultdict(set),
        }
    )
    snapshots: dict[tuple, list[float]] = defaultdict(list)
    schema: dict[str, dict[str, set]] = defaultdict(lambda: defaultdict(set))

    for component in components:
        key = _group_key(component)
        group = groups[key]
        decision = _parse_time(component["decision_time"])
        calibration = _parse_time(component["backend_calibration_time"])
        measured = _parse_time(component["measured_at"])
        schema[component["backend"]][component["decision_time"]].add(
            (component["entity_type"], component["gate"], component["metric"])
        )
        group["appearances"] += 1
        backend_age = _hours(decision, calibration)
        if backend_age < 0:
            group["backend_cutoff_violations"].add(component["decision_time"])
        group["backend_age_h"][component["decision_time"]] = backend_age
        event = (component["entity"], component["measured_at"])
        group["events"][event].add(component["decision_time"])
        if not component["available"]:
            group["unavailable"] += 1
            continue
        component_age = _hours(decision, measured)
        if component_age < 0:
            group["component_cutoff_violations"] += 1
            continue
        group["component_age_h"].append(component_age)
        group["understatement_h"].append(_hours(calibration, measured))
        snapshots[(key, component["decision_time"])].append(component_age)

    snapshot_records = []
    per_group_snapshots: dict[str, list[dict]] = defaultdict(list)
    for (key, decision_time), ages in sorted(snapshots.items()):
        ordered = sorted(ages)
        median = quantile(ordered, 0.5)
        iqr = quantile(ordered, 0.75) - quantile(ordered, 0.25)
        stragglers = sum(age > median + STRAGGLER_MARGIN_H for age in ordered)
        record = {
            "group": key,
            "decision_time": decision_time,
            "components": len(ordered),
            "median_age_h": median,
            "age_iqr_h": iqr,
            "max_age_h": ordered[-1],
            "straggler_count": stragglers,
            "label": snapshot_label(median),
            "contains_over_168h": ordered[-1] > WEEK_H,
        }
        snapshot_records.append(record)
        per_group_snapshots[key].append(record)

    group_output = {}
    for key in sorted(groups):
        group = groups[key]
        backend, entity_type, gate, metric = key.split("|")
        ages = group["component_age_h"]
        under = group["understatement_h"]
        reuse = [len(times) for times in group["events"].values()]
        snaps = per_group_snapshots.get(key, [])
        n = len(ages)
        group_output[key] = {
            "backend": backend,
            "entity_type": entity_type,
            "gate": None if gate == "-" else gate,
            "metric": metric,
            "component_appearances": group["appearances"],
            "unavailable_appearances": group["unavailable"],
            "component_cutoff_order_violations": group["component_cutoff_violations"],
            "backend_cutoff_order_violation_snapshots": len(group["backend_cutoff_violations"]),
            "component_age_h": describe(ages),
            "backend_age_h_per_snapshot": describe(group["backend_age_h"].values()),
            "backend_understatement_h": describe(under),
            "share_component_age_gt": {f"{int(t)}h": (sum(a > t for a in ages) / n if n else None) for t in AGE_THRESHOLDS_H},
            "share_understatement_gt": {f"{int(t)}h": (sum(u > t for u in under) / n if n else None) for t in AGE_THRESHOLDS_H},
            "measurement_events": len(reuse),
            "event_reuse_count": describe(reuse),
            "share_events_reused_in_2plus_snapshots": (sum(r > 1 for r in reuse) / len(reuse) if reuse else None),
            "snapshots": len(snaps),
            "share_snapshots_age_iqr_zero": (sum(s["age_iqr_h"] == 0 for s in snaps) / len(snaps) if snaps else None),
            "share_snapshots_age_iqr_le_1min": (sum(s["age_iqr_h"] <= 1 / 60 for s in snaps) / len(snaps) if snaps else None),
            "share_snapshots_age_iqr_le_1h": (sum(s["age_iqr_h"] <= 1.0 for s in snaps) / len(snaps) if snaps else None),
            "snapshot_age_iqr_h": describe(s["age_iqr_h"] for s in snaps),
            "straggler_share": (sum(s["straggler_count"] for s in snaps) / n if n else None),
            "snapshot_labels": {label: sum(s["label"] == label for s in snaps) for label in ("fresh", "aging", "stale")},
            "share_snapshots_containing_over_168h": (sum(s["contains_over_168h"] for s in snaps) / len(snaps) if snaps else None),
        }

    regimes_output = {
        name: _regimes(schema, projector)
        for name, projector in (
            ("full_telemetry_schema_regime", lambda fields: tuple(sorted("|".join(f) for f in fields))),
            ("metric_vocabulary_regime", lambda fields: tuple(sorted({f[2] for f in fields}))),
            (
                "analysis_eligibility_regime",
                lambda fields: tuple("|".join(core) for core in CORE_ANALYSIS_FIELDS if core in fields),
            ),
        )
    }

    return {
        "canonicalization": canon_stats,
        "groups": group_output,
        "snapshots": snapshot_records,
        "schema_regimes": regimes_output,
    }

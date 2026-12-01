"""Case study: backend-level calibration age vs component benchmark age for published layouts.

Given layouts selected at known times by a published study (physical qubits per
circuit, the backend `last_update_date` it used, and its selection time), this
module bounds the benchmark age of each selected component at selection time,
using only per-property measurement timestamps from our weekly development
snapshots (value-free projection, SAFE_FIELDS only).

Identification (per component, metric):
  Let S_prev <= t_sel < S_next be the nearest weekly retrievals, with latest
  measurement times m_prev (at S_prev) and m_next (at S_next).
  * if m_next <= t_sel: no measurement lies in (m_next, S_next], so the latest
    measurement at t_sel is m_next and the age t_sel - m_next is EXACT;
  * else, the latest measurement at t_sel lies in [m_prev, t_sel], so the age
    is only BOUNDED: 0 <= age <= t_sel - m_prev;
  * without S_prev and a usable S_next the age is UNIDENTIFIED.

Metadata-derived; says nothing about device health or about the published
study's hardware results.
"""

from __future__ import annotations

import bisect
from collections import defaultdict
from datetime import datetime
from typing import Iterable, Mapping

from .timestamp_audit import _bool, _parse_time, canonical_entity, describe, safe_view

QUBIT_METRICS = ("T1", "T2", "readout_error")
COUPLER_GATE = "cz"


def build_history(rows: Iterable[Mapping]) -> dict:
    """{(backend, entity_type, canonical_entity, metric): sorted [(decision_dt, measured_dt, available)]}"""
    history: dict[tuple, dict] = defaultdict(dict)
    for raw in rows:
        row = safe_view(raw)
        if row["entity_type"] == "qubit" and row["metric"] not in QUBIT_METRICS:
            continue
        if row["entity_type"] == "gate" and (row["metric"] != "gate_error" or not str(row["entity"]).startswith(COUPLER_GATE + ":")):
            continue
        _, entity = canonical_entity(row["entity_type"], row["entity"])
        key = (row["backend"], row["entity_type"], entity, row["metric"])
        decision = _parse_time(row["decision_time"])
        measured = _parse_time(row["measured_at"])
        available = _bool(row["available"])
        previous = history[key].get(decision)
        if previous is None or measured < previous[0]:  # older directional time kept
            history[key][decision] = (measured, available)
    return {
        key: sorted((decision, measured, available) for decision, (measured, available) in by_time.items())
        for key, by_time in history.items()
    }


def age_at(series: list[tuple], t_sel: datetime) -> dict:
    """Identify benchmark age (hours) at t_sel from bracketing weekly retrievals."""
    decisions = [item[0] for item in series]
    index = bisect.bisect_right(decisions, t_sel)
    prev_item = series[index - 1] if index > 0 else None
    next_item = series[index] if index < len(series) else None
    if next_item is not None and next_item[1] <= t_sel:
        age = (t_sel - next_item[1]).total_seconds() / 3600
        return {"status": "exact", "lower_h": age, "upper_h": age, "available": next_item[2]}
    if prev_item is not None:
        upper = (t_sel - prev_item[1]).total_seconds() / 3600
        return {"status": "bounded", "lower_h": 0.0, "upper_h": upper, "available": prev_item[2]}
    return {"status": "unidentified", "lower_h": None, "upper_h": None, "available": None}


def layout_components(backend: str, qubits: list[int], history: dict) -> list[tuple]:
    selected = set(int(q) for q in qubits)
    components = [(backend, "qubit", str(q), metric) for q in sorted(selected) for metric in QUBIT_METRICS]
    for key in history:
        if key[0] != backend or key[1] != "gate":
            continue
        pair = [int(q) for q in key[2].split(":", 1)[1].split(",")]
        if len(pair) == 2 and set(pair) <= selected:
            components.append(key)
    return components


def analyze(layouts: dict, history: dict) -> dict:
    """Summarize backend age vs component benchmark age per campaign × backend."""
    results = []
    for campaign in layouts["campaigns"]:
        by_backend: dict[str, dict] = defaultdict(lambda: {"layouts": 0, "components": {}})
        for circuit in campaign["circuits"]:
            backend = circuit["backend"]
            snapshot = campaign["snapshots"][backend]
            t_sel = _parse_time(snapshot["selection_time"])
            group = by_backend[backend]
            group["layouts"] += 1
            group["t_sel"] = t_sel
            group["backend_age_h"] = (t_sel - _parse_time(snapshot["actual_update_datetime"])).total_seconds() / 3600
            for key in layout_components(backend, circuit["physical_qubits"], history):
                if key not in group["components"]:
                    series = history.get(key)
                    group["components"][key] = age_at(series, t_sel) if series else {"status": "missing"}
        for backend, group in sorted(by_backend.items()):
            comps = group["components"]
            backend_age = group["backend_age_h"]
            identified = [c for c in comps.values() if c["status"] in ("exact", "bounded") and c["available"] is not False]
            exact = [c["lower_h"] for c in identified if c["status"] == "exact"]
            lower = [c["lower_h"] for c in identified]
            upper = [c["upper_h"] for c in identified]
            n = len(identified)
            by_metric = defaultdict(lambda: {"exact": 0, "bounded": 0, "unidentified_or_missing": 0})
            for key, c in comps.items():
                bucket = c["status"] if c["status"] in ("exact", "bounded") else "unidentified_or_missing"
                by_metric[key[3]][bucket] += 1
            results.append(
                {
                    "campaign": campaign["campaign"],
                    "selection_time_basis": campaign["selection_time_field"],
                    "backend": backend,
                    "selection_time": group["t_sel"].isoformat(),
                    "published_backend_age_h": backend_age,
                    "layouts": group["layouts"],
                    "distinct_components": len(comps),
                    "identification_by_metric": dict(by_metric),
                    "unavailable_components": sum(c.get("available") is False for c in comps.values()),
                    "exact_component_age_h": describe(exact),
                    "share_exact": (len(exact) / n) if n else None,
                    # Certain understatement: even the lower bound exceeds the backend age.
                    "share_benchmark_age_certainly_gt_backend_age": (sum(lo > backend_age for lo in lower) / n) if n else None,
                    "share_benchmark_age_certainly_gt_backend_age_plus_24h": (sum(lo > backend_age + 24 for lo in lower) / n) if n else None,
                    "share_benchmark_age_possibly_gt_backend_age": (sum(up > backend_age for up in upper) / n) if n else None,
                    "max_component_age_bounds_h": [max(lower), max(upper)] if n else None,
                }
            )
    return {"by_campaign_backend": results}

"""Summarize observed changes in the development partition only."""

from __future__ import annotations

import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

try:
    from scripts import _bootstrap  # noqa: F401  (imported as package, e.g. from tests)
except ImportError:
    import _bootstrap  # noqa: F401  (run as `python scripts/<name>.py`)
from quantum_calibration_staleness import read_panel_rows


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "property_event_panel.csv"
OUTPUT = ROOT / "data" / "summaries" / "development_dynamics.json"
METRICS = ("gate_error", "readout_error")


def quantiles(values: list[float]) -> dict:
    ordered = sorted(values)
    at = lambda probability: ordered[round((len(ordered) - 1) * probability)]
    return {
        "count": len(values),
        "median": statistics.median(values),
        "p90": at(0.90),
        "p99": at(0.99),
        "max": max(values),
    }


def main() -> None:
    series = defaultdict(dict)
    for row in read_panel_rows(INPUT):
        if row["split"] != "development" or row["metric"] not in METRICS:
            continue
        if row["metric"] == "gate_error" and row["entity"].split(":", 1)[0] not in {"cz", "rzz"}:
            continue
        key = (row["backend"], row["entity_type"], row["entity"], row["metric"])
        event_time = datetime.fromisoformat(row["measured_at"])
        series[key][event_time] = float(row["value"])
    result = {"status": "development_only_observed_changes_not_identified_drift", "metrics": {}}
    for metric in METRICS:
        intervals = []
        absolute_changes = []
        slopes = []
        unavailable_observations = 0
        availability_transitions = 0
        for key, events in series.items():
            if key[-1] != metric:
                continue
            ordered = sorted(events.items())
            if metric == "gate_error":
                unavailable_observations += sum(value >= 1.0 for _, value in ordered)
            for (left_time, left_value), (right_time, right_value) in zip(ordered, ordered[1:]):
                hours = (right_time - left_time).total_seconds() / 3600
                if hours <= 0:
                    continue
                if metric == "gate_error" and (left_value >= 1.0 or right_value >= 1.0):
                    availability_transitions += 1
                    continue
                change = abs(right_value - left_value)
                intervals.append(hours)
                absolute_changes.append(change)
                slopes.append(change / hours)
        result["metrics"][metric] = {
            "update_interval_hours": quantiles(intervals),
            "absolute_reported_change": quantiles(absolute_changes),
            "absolute_reported_change_per_hour": quantiles(slopes),
            "unavailable_observations": unavailable_observations,
            "excluded_availability_transitions": availability_transitions,
        }
    result["interpretation_boundary"] = (
        "Successive reported changes combine latent drift, benchmark error, and possible method changes; "
        "their quantiles are sensitivity-grid anchors, not valid drift bounds."
    )
    OUTPUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"output={OUTPUT}")


if __name__ == "__main__":
    main()

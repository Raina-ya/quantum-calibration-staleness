"""Create a compact audit summary from normalized property timestamps."""

from __future__ import annotations

import csv
import json
import statistics
import argparse
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    return ordered[round((len(ordered) - 1) * probability)]


def describe(values: list[float]) -> dict:
    return {
        "count": len(values),
        "min": min(values),
        "median": statistics.median(values),
        "p90": quantile(values, 0.90),
        "p99": quantile(values, 0.99),
        "max": max(values),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", default="ibm_marrakesh")
    args = parser.parse_args()
    input_path = ROOT / "data" / "processed" / f"{args.backend}_property_timestamps.csv"
    output_path = ROOT / "data" / "summaries" / f"{args.backend}_timestamp_audit.json"
    with input_path.open(encoding="utf-8") as handle:
        records = list(csv.DictReader(handle))
    by_metric: dict[str, list[float]] = defaultdict(list)
    by_snapshot: dict[str, list[float]] = defaultdict(list)
    ages = []
    for record in records:
        age = float(record["age_hours"])
        ages.append(age)
        by_metric[record["metric"]].append(age)
        by_snapshot[record["decision_time"]].append(age)
    summary = {
        "status": "descriptive_data_quality_audit_not_physical_drift",
        "backend": records[0]["backend"],
        "snapshot_count": len(by_snapshot),
        "property_count": len(records),
        "decision_minus_property_time_hours": describe(ages),
        "anomaly_counts": {
            "property_time_after_decision_time": sum(age < 0 for age in ages),
            "older_than_24_hours": sum(age > 24 for age in ages),
            "older_than_7_days": sum(age > 168 for age in ages),
        },
        "selected_metrics": {
            metric: describe(by_metric[metric])
            for metric in ("gate_error", "readout_error", "T1", "T2")
            if by_metric[metric]
        },
        "within_decision_snapshot_range_hours": describe(
            [max(values) - min(values) for values in by_snapshot.values()]
        ),
        "interpretation_boundary": [
            "The difference is timestamp metadata, not a direct observation of physical drift.",
            "Negative differences would violate the requested historical cutoff and require investigation.",
            "Extreme positive differences may reflect retained measurements, missing refreshes, or reconstruction artifacts.",
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"output={output_path}")


if __name__ == "__main__":
    main()

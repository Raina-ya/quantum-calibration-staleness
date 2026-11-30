"""Audit comparability of normalized timestamp panels across backends."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BACKENDS = ("ibm_fez", "ibm_kingston", "ibm_marrakesh")
OUTPUT = ROOT / "data" / "summaries" / "cross_backend_panel_audit.json"


def main() -> None:
    report = {"status": "metadata_panel_audit", "backends": {}}
    metric_sets = {}
    for backend in BACKENDS:
        path = ROOT / "data" / "processed" / f"{backend}_property_timestamps.csv"
        with path.open(encoding="utf-8") as handle:
            records = list(csv.DictReader(handle))
        by_snapshot = defaultdict(list)
        for record in records:
            by_snapshot[record["snapshot_time"]].append(record)
        signatures = Counter()
        reused_times = Counter()
        for snapshot_records in by_snapshot.values():
            schema = sorted({(row["entity_type"], row["metric"]) for row in snapshot_records})
            signature = hashlib.sha256(json.dumps(schema).encode()).hexdigest()[:12]
            signatures[signature] += 1
            for row in snapshot_records:
                reused_times[(row["entity_type"], row["entity"], row["metric"], row["measured_at"])] += 1
        metrics = sorted({row["metric"] for row in records})
        metric_sets[backend] = set(metrics)
        report["backends"][backend] = {
            "snapshot_count": len(by_snapshot),
            "row_count": len(records),
            "metric_count": len(metrics),
            "schema_signature_counts": signatures,
            "rows_with_measurement_time_reused_across_snapshots": sum(
                count for count in reused_times.values() if count > 1
            ),
            "maximum_snapshot_reuse_for_one_measurement": max(reused_times.values()),
        }
    shared = set.intersection(*metric_sets.values())
    union = set.union(*metric_sets.values())
    report["metric_comparability"] = {
        "shared_metric_count": len(shared),
        "union_metric_count": len(union),
        "shared_metrics": sorted(shared),
        "backend_specific_metrics": {
            backend: sorted(metrics - shared) for backend, metrics in metric_sets.items()
        },
    }
    OUTPUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"output={OUTPUT}")


if __name__ == "__main__":
    main()

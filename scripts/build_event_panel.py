"""Build a deduplicated property-event panel and chronological split manifest."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BACKENDS = ("ibm_fez", "ibm_kingston", "ibm_marrakesh")
OUTPUT = ROOT / "data" / "processed" / "property_event_panel.csv"
SUMMARY = ROOT / "data" / "summaries" / "property_event_panel_audit.json"


def split_map(decision_times: list[str]) -> dict[str, str]:
    ordered = sorted(set(decision_times))
    if len(ordered) != 35:
        raise ValueError(f"expected 35 distinct snapshots, found {len(ordered)}")
    return {
        timestamp: "development" if index < 21 else "validation" if index < 28 else "holdout"
        for index, timestamp in enumerate(ordered)
    }


def main() -> None:
    output_rows = []
    conflicting_events = []
    split_counts = Counter()
    for backend in BACKENDS:
        path = ROOT / "data" / "processed" / f"{backend}_property_timestamps.csv"
        with path.open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        splits = split_map([row["decision_time"] for row in rows])
        values_by_event = defaultdict(set)
        for row in rows:
            event = (backend, row["entity_type"], row["entity"], row["metric"], row["measured_at"])
            values_by_event[event].add((row["value"], row["unit"]))
            split = splits[row["decision_time"]]
            split_counts[(backend, split)] += 1
            output_rows.append(row | {"split": split, "event_id": hashlib.sha256("|".join(event).encode()).hexdigest()[:16]})
        conflicting_events.extend(event for event, values in values_by_event.items() if len(values) > 1)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fields = list(output_rows[0])
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    summary = {
        "status": "split_manifest_current_later_partitions_exploratory",
        "confirmatory_note": (
            "One named coupler's later-partition values were displayed during a diagnostic after this panel "
            "was built. The partitions are not untouched confirmatory evidence; see docs/decision_log.md."
        ),
        "rows": len(output_rows),
        "distinct_event_ids": len({row["event_id"] for row in output_rows}),
        "conflicting_event_value_count": len(conflicting_events),
        "appearance_counts_by_backend_and_split": {
            f"{backend}:{split}": split_counts[(backend, split)]
            for backend in BACKENDS
            for split in ("development", "validation", "holdout")
        },
    }
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"rows={len(output_rows)} distinct_events={summary['distinct_event_ids']} conflicts={len(conflicting_events)}")


if __name__ == "__main__":
    main()

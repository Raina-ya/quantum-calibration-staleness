"""Normalize per-property timestamps from saved backend-property snapshots."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def rows(snapshot: dict, source: Path):
    snapshot_time = parse_time(snapshot["last_update_date"])
    common = {
        "backend": snapshot["backend_name"],
        "snapshot_time": snapshot_time.isoformat(),
        "source_file": source.name,
    }
    for qubit, properties in enumerate(snapshot.get("qubits", [])):
        for item in properties:
            measured = parse_time(item["date"])
            yield common | {
                "entity_type": "qubit",
                "entity": str(qubit),
                "metric": item["name"],
                "value": item.get("value"),
                "unit": item.get("unit", ""),
                "measured_at": measured.isoformat(),
                "age_hours": (snapshot_time - measured).total_seconds() / 3600,
            }
    for gate in snapshot.get("gates", []):
        entity = f'{gate["gate"]}:{",".join(map(str, gate["qubits"]))}'
        for item in gate.get("parameters", []):
            measured = parse_time(item["date"])
            yield common | {
                "entity_type": "gate",
                "entity": entity,
                "metric": item["name"],
                "value": item.get("value"),
                "unit": item.get("unit", ""),
                "measured_at": measured.isoformat(),
                "age_hours": (snapshot_time - measured).total_seconds() / 3600,
            }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", default="ibm_marrakesh")
    args = parser.parse_args()
    source_dir = ROOT / "data" / "raw" / "feasibility" / args.backend
    output_dir = ROOT / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"{args.backend}_property_timestamps.csv"
    records = []
    manifest_path = source_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        paths = [ROOT / item["file"] for item in manifest if item["status"] == "ok"]
    else:
        paths = sorted(path for path in source_dir.glob("*.json") if path.name != "manifest.json")
    for path in paths:
        snapshot = json.loads(path.read_text(encoding="utf-8"))
        records.extend(rows(snapshot, path))
    fields = [
        "backend", "snapshot_time", "entity_type", "entity", "metric",
        "value", "unit", "measured_at", "age_hours", "source_file",
    ]
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    print(f"rows={len(records)} snapshots={len({r['source_file'] for r in records})} output={output}")


if __name__ == "__main__":
    main()

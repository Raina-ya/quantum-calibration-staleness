"""Build the panel for one blind window and apply the frozen unit-eligibility rule.

Fail-closed (verifies the freeze record first). Reads data/raw/<window>/<backend>/manifest.json
and the listed compact snapshots; normalizes rows with the frozen-commit function
scripts/normalize_property_timestamps.rows; labels every row split=<window>; computes event_id
as in scripts/build_event_panel.py. Unit-eligibility (protocol #7): for the five core families,
rows whose unit differs from the development unit are excluded for that snapshot and family,
and counted. Writes:
  data/processed/property_event_panel_<window>.csv   (git-ignored; contains values)
  data/summaries/blind_panel_audit_<window>.json     (counts only; no values)

    python results/blind_tooling/build_blind_panel.py --window backcast_blind
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from common import BACKENDS, FREEZE_RECORD, ROOT, UNIT_RULE, family_key, require_access

FIELDS = ["backend", "decision_time", "backend_calibration_time", "entity_type", "entity", "metric", "value",
          "unit", "measured_at", "age_hours", "source_file", "split", "event_id"]


def eligible(row: dict) -> bool | None:
    """True/False for core families, None for non-core rows (no rule)."""
    required = UNIT_RULE.get(family_key(row["entity_type"], row["entity"], row["metric"]))
    if required is None:
        return None
    return (row.get("unit") or "") == required


def build(window: str, backends=BACKENDS):
    from scripts.normalize_property_timestamps import rows as normalize_rows

    out, audit = [], {"window": window, "backends": {}}
    for backend in backends:
        source_dir = ROOT / "data" / "raw" / window / backend
        manifest_path = source_dir / "manifest.json"
        if not manifest_path.is_file():
            audit["backends"][backend] = {"status": "no_manifest"}
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        counts = Counter()
        ineligible = Counter()
        for item in manifest:
            counts[f"manifest_{item['status']}"] += 1
            if item["status"] != "ok":
                continue
            source = ROOT / item["file"]
            snapshot = json.loads(source.read_text(encoding="utf-8"))
            for row in normalize_rows(snapshot, source, item["requested_at"]):
                verdict = eligible(row)
                if verdict is False:
                    ineligible["|".join(family_key(row["entity_type"], row["entity"], row["metric"]))] += 1
                    continue
                event = (backend, row["entity_type"], row["entity"], row["metric"], row["measured_at"])
                out.append(row | {"split": window, "event_id": hashlib.sha256("|".join(event).encode()).hexdigest()[:16]})
                counts["rows"] += 1
        audit["backends"][backend] = {"status": "built", **counts, "unit_ineligible_rows_by_family": dict(ineligible)}
    return out, audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True, choices=["backcast_blind", "forward_blind"])
    parser.add_argument("--freeze-record", default=str(FREEZE_RECORD))
    args = parser.parse_args()
    require_access(args.window, Path(args.freeze_record))
    rows, audit = build(args.window)
    panel = ROOT / "data" / "processed" / f"property_event_panel_{args.window}.csv"
    panel.parent.mkdir(parents=True, exist_ok=True)
    with panel.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    audit["panel"] = panel.relative_to(ROOT).as_posix()
    audit["panel_rows"] = len(rows)
    audit["unit_rule"] = {"|".join(k): v for k, v in UNIT_RULE.items()}
    summary = ROOT / "data" / "summaries" / f"blind_panel_audit_{args.window}.json"
    summary.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in audit.items() if k != "unit_rule"}, indent=2))


if __name__ == "__main__":
    main()

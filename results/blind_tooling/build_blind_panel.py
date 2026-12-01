"""Build the panel for one blind window and apply the frozen unit-eligibility rule.

Fail-closed order:
  1. verify the freeze record for the window;
  2. read data/raw/<window>/<backend>/manifest.json; every 'ok' entry's file must exist and match
     its recorded sha256 (else exit 4); requested_at must be in the pre-specified schedule (else exit 4);
  3. backcast_blind: every entry must carry probe_match == true (else exit 3);
  4. normalize with the frozen scripts/normalize_property_timestamps.rows;
  5. unit eligibility, protocol fixed data handling #7, at SNAPSHOT x FAMILY level: a core family is
     eligible in a snapshot only if present and every row's unit equals the development unit;
     otherwise all its rows in that snapshot are excluded and the snapshot is counted for that family.
     Only the unit field is read for this decision. Non-core rows pass through unchanged;
  6. label split=<window>; event_id as in scripts/build_event_panel.py.
Outputs: data/processed/property_event_panel_<window>.csv (git-ignored; contains values) and
data/summaries/blind_panel_audit_<window>.json (counts only).

    python results/blind_tooling/build_blind_panel.py --window backcast_blind
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import (BACKENDS, EXIT_HASH_MISMATCH, EXIT_INTEGRITY, EXIT_PRECONDITION, FREEZE_RECORD, ROOT, UNIT_RULE, append_log,
                    family_key, require_access, run_context, schedule, sha256_file)

FIELDS = ["backend", "decision_time", "backend_calibration_time", "entity_type", "entity", "metric", "value",
          "unit", "measured_at", "age_hours", "source_file", "split", "event_id"]


class PanelError(RuntimeError):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


def apply_unit_rule(snapshot_rows: list[dict]) -> tuple[list[dict], dict]:
    """Snapshot x family eligibility. Returns kept rows and {family: 'eligible'|'ineligible_unit'|'absent'}."""
    units = defaultdict(set)
    for row in snapshot_rows:
        family = family_key(row["entity_type"], row["entity"], row["metric"])
        if family in UNIT_RULE:
            units[family].add(row.get("unit") or "")
    verdict = {}
    for family, required in UNIT_RULE.items():
        if family not in units:
            verdict[family] = "absent"
        elif units[family] == {required}:
            verdict[family] = "eligible"
        else:
            verdict[family] = "ineligible_unit"
    kept = [
        row for row in snapshot_rows
        if verdict.get(family_key(row["entity_type"], row["entity"], row["metric"]), "eligible") == "eligible"
    ]
    return kept, verdict


def build(window: str, raw_root: Path, backends=BACKENDS):
    from scripts.normalize_property_timestamps import rows as normalize_rows

    allowed_times = {t.isoformat() for t in schedule(window)}
    out, audit = [], {"window": window, "backends": {}}
    for backend in backends:
        source_dir = raw_root / window / backend
        manifest_path = source_dir / "manifest.json"
        if not manifest_path.is_file():
            audit["backends"][backend] = {"status": "no_manifest"}
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        counts = Counter()
        family_snapshots = defaultdict(Counter)
        for item in manifest:
            counts[f"manifest_{item['status']}"] += 1
            if item["requested_at"] not in allowed_times:
                raise PanelError(f"{backend}: requested_at {item['requested_at']} not in the frozen schedule", EXIT_INTEGRITY)
            if window == "backcast_blind" and item["status"] != "future_skipped" and item.get("probe_match") is not True:
                raise PanelError(f"{backend}: {item['requested_at']} lacks probe_match=true", EXIT_HASH_MISMATCH)
            if item["status"] != "ok":
                continue
            source = Path(item["file"]) if Path(item["file"]).is_absolute() else ROOT / item["file"]
            if not source.is_file() or sha256_file(source) != item["sha256"]:
                raise PanelError(f"{backend}: integrity failure for {item['file']}", EXIT_INTEGRITY)
            snapshot = json.loads(source.read_text(encoding="utf-8"))
            kept, verdict = apply_unit_rule(list(normalize_rows(snapshot, source, item["requested_at"])))
            for family, state in verdict.items():
                family_snapshots["|".join(family)][state] += 1
            for row in kept:
                event = (backend, row["entity_type"], row["entity"], row["metric"], row["measured_at"])
                out.append(row | {"split": window, "event_id": hashlib.sha256("|".join(event).encode()).hexdigest()[:16]})
                counts["rows"] += 1
        audit["backends"][backend] = {
            "status": "built", **counts,
            "scheduled_cutoffs": len(allowed_times),
            "family_snapshot_eligibility": {k: dict(v) for k, v in family_snapshots.items()},
        }
    if not any(b.get("status") == "built" for b in audit["backends"].values()):
        raise PanelError(f"no acquired manifest for {window} under {raw_root}; run acquire_blind_window.py first", EXIT_PRECONDITION)
    return out, audit


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True, choices=["backcast_blind", "forward_blind"])
    parser.add_argument("--freeze-record", default=str(FREEZE_RECORD))
    args = parser.parse_args()
    try:
        require_access(args.window, Path(args.freeze_record))  # fail closed before anything else
    except Exception as error:  # SplitAccessError or unreadable record
        print(f"REFUSED (freeze verification): {error}", file=sys.stderr)
        return EXIT_PRECONDITION
    context = run_context("build_blind_panel.py", args.window, Path(args.freeze_record))
    try:
        rows, audit = build(args.window, ROOT / "data" / "raw")
    except PanelError as error:
        append_log(context | {"outcome": "refused", "reason": str(error), "exit": error.code})
        print(f"REFUSED: {error}", file=sys.stderr)
        return error.code
    panel = ROOT / "data" / "processed" / f"property_event_panel_{args.window}.csv"
    panel.parent.mkdir(parents=True, exist_ok=True)
    with panel.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    audit.update(panel=panel.relative_to(ROOT).as_posix(), panel_rows=len(rows), panel_sha256=sha256_file(panel),
                 unit_rule={"|".join(k): v for k, v in UNIT_RULE.items()}, run_id=context["run_id"])
    summary = ROOT / "data" / "summaries" / f"blind_panel_audit_{args.window}.json"
    summary.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    append_log(context | {"outcome": "completed", "panel_rows": len(rows), "panel_sha256": audit["panel_sha256"],
                          "audit": summary.relative_to(ROOT).as_posix()})
    print(json.dumps({k: v for k, v in audit.items() if k != "unit_rule"}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

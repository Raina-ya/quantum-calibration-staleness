"""F3 tables: backend-timestamp understatement of benchmark age, with block-bootstrap intervals.

Reads the value-free projection through the fail-closed reader (development only unless a
verified freeze record grants more). Output: data/summaries/f3_tables_<splits>.json

    python scripts/build_safe_timestamp_projection.py
    python scripts/run_f3_tables.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401
from quantum_calibration_staleness import SAFE_FIELDS, read_panel_rows
from quantum_calibration_staleness.f3_tables import THRESHOLDS_H, collect, tables

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", action="append")
    parser.add_argument("--freeze-record", default=None)
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    splits = sorted(set(args.split or ["development"]))
    tag = "_".join(splits)
    projection = ROOT / "data" / "interim" / f"timestamp_projection_{tag}.csv"
    freeze = Path(args.freeze_record) if args.freeze_record else None
    rows = read_panel_rows(projection, allowed=splits, freeze_record=freeze, repo=ROOT)
    result = tables(collect(rows), replicates=args.replicates)
    report = {
        "status": "metadata_derived_F3_tables" + ("_exploratory_development" if splits == ["development"] else ""),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_scope": {
            "splits": splits,
            "projection": projection.relative_to(ROOT).as_posix(),
            "projection_sha256": hashlib.sha256(projection.read_bytes()).hexdigest(),
        },
        "safe_fields_used": list(SAFE_FIELDS),
        "definition": "u = last_update_date - measured_at (hours); canonical available appearances without cutoff violation",
        "thresholds_h": list(THRESHOLDS_H),
        "uncertainty": {"method": "circular block bootstrap over weekly snapshots per backend", "block_weeks": 4,
                         "replicates": args.replicates, "seed": 20261130, "interval": "95% percentile"},
        "interpretation_boundary": (
            "Describes vendor timestamp bookkeeping only: how much older the per-property benchmark evidence is "
            "than the backend-level timestamp suggests. Not a measure of device health or performance. "
            "Development results are exploratory; confirmatory estimates come from blind windows after freeze."
        ),
        "rows": result,
    }
    output = Path(args.output) if args.output else ROOT / "data" / "summaries" / f"f3_tables_{tag}.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"rows={len(result)} output={output}")


if __name__ == "__main__":
    main()

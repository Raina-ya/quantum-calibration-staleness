"""Build the minimal value-free projection consumed by the timestamp audit.

This is the ONLY step of the audit pipeline that touches a metric ``value``,
and only to derive one explicit boolean:

* ``gate_error``: ``available = value < 1.0``. A reported gate error of 1.0 or
  more is IBM's convention for an unavailable component (protocol fixed data
  handling #4). Source label: ``gate_error_unavailable_sentinel_ge_1``.
* every other metric: no unavailable sentinel is defined, so ``available = true``
  with source ``no_sentinel_defined_for_metric``.

The value itself is never written, printed, sorted, aggregated, or hashed. Rows
are read through the fail-closed split reader: development only unless a
verified freeze record grants more.

Output (git-ignored): data/interim/timestamp_projection_<splits>.csv plus a
small manifest (row count, SHA-256 of the value-free projection file).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Mapping

try:
    from scripts import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401
from quantum_calibration_staleness import SAFE_FIELDS, read_panel_rows

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "property_event_panel.csv"
INTERIM = ROOT / "data" / "interim"
PASSTHROUGH = tuple(f for f in SAFE_FIELDS if f not in {"available", "availability_source"})
SENTINEL_SOURCE = "gate_error_unavailable_sentinel_ge_1"
NO_SENTINEL_SOURCE = "no_sentinel_defined_for_metric"


def project_row(row: Mapping) -> dict:
    """Value-free projection of one panel row (reads `value` only for gate_error)."""
    out = {field: row[field] for field in PASSTHROUGH}
    if row["metric"] == "gate_error":
        out["available"] = "true" if float(row["value"]) < 1.0 else "false"
        out["availability_source"] = SENTINEL_SOURCE
    else:
        out["available"] = "true"
        out["availability_source"] = NO_SENTINEL_SOURCE
    return out


def write_projection(rows: Iterable[Mapping], output: Path) -> int:
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(SAFE_FIELDS))
        writer.writeheader()
        for row in rows:
            writer.writerow(project_row(row))
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", action="append", help="partition to include (default: development only)")
    parser.add_argument("--freeze-record", default=None, help="required for any non-development split")
    parser.add_argument("--panel", default=str(PANEL))
    args = parser.parse_args()
    splits = sorted(set(args.split or ["development"]))
    freeze = Path(args.freeze_record) if args.freeze_record else None
    rows = read_panel_rows(Path(args.panel), allowed=splits, freeze_record=freeze, repo=ROOT)
    tag = "_".join(splits)
    output = INTERIM / f"timestamp_projection_{tag}.csv"
    count = write_projection(rows, output)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    manifest = {
        "status": "value_free_projection",
        "built_at": datetime.now(timezone.utc).isoformat(),
        "splits": splits,
        "rows": count,
        "columns": list(SAFE_FIELDS),
        "projection_sha256": digest,
        "availability_rule": {
            "gate_error": f"available = value < 1.0 ({SENTINEL_SOURCE})",
            "other_metrics": f"available = true ({NO_SENTINEL_SOURCE})",
        },
        "note": "The projection file contains no metric values; its hash is therefore not a hash of outcome values.",
    }
    (INTERIM / f"timestamp_projection_{tag}.manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"rows={count} splits={splits} output={output.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()

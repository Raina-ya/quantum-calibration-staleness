"""Timestamp integrity audit and snapshot-level staleness diagnostic (main program).

Input: the value-free projection from scripts/build_safe_timestamp_projection.py.
Reads only SAFE_FIELDS through the fail-closed split reader (development only
unless a verified freeze record grants more). Never reads metric values.

Output: data/summaries/timestamp_integrity_audit_<splits>.json

    python scripts/build_safe_timestamp_projection.py
    python scripts/run_timestamp_integrity_audit.py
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
from quantum_calibration_staleness import FORBIDDEN_FIELDS, SAFE_FIELDS, read_panel_rows, run_audit
from quantum_calibration_staleness.timestamp_audit import (
    CORE_ANALYSIS_FIELDS,
    REGIME_DEFINITIONS,
    AGING_MAX_H,
    FRESH_MAX_H,
    STRAGGLER_MARGIN_H,
    WEEK_H,
)

ROOT = Path(__file__).resolve().parents[1]
INTERIM = ROOT / "data" / "interim"
SUMMARIES = ROOT / "data" / "summaries"

INTERPRETATION_BOUNDARY = (
    "Metadata-derived diagnostic of vendor timestamp bookkeeping (request time, backend control-calibration "
    "time, per-property benchmark measurement time). It is NOT a measurement of latent hardware health, of "
    "benchmark accuracy, or of application performance, and it supports no causal claim. Ages describe how "
    "old the reported evidence is, not whether the device changed. Labels (fresh/aging/stale, >168 h flag) "
    "are descriptive reporting categories, not validated risk thresholds or decision rules. Development "
    "results are exploratory and are not paper claims."
)


def build_report(rows, splits, projection: Path | None) -> dict:
    audit = run_audit(rows)
    return {
        "status": "metadata_derived_diagnostic_not_latent_hardware_health",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_scope": {
            "splits": splits,
            "projection": projection.relative_to(ROOT).as_posix() if projection else None,
            "projection_sha256": hashlib.sha256(projection.read_bytes()).hexdigest() if projection else None,
            "access": "fail-closed split reader; non-development splits require a verified freeze record",
        },
        "safe_fields_used": list(SAFE_FIELDS),
        "forbidden_fields": list(FORBIDDEN_FIELDS),
        "definitions": {
            "component_age_h": "decision_time (API request cutoff) - measured_at",
            "backend_age_h": "decision_time - backend_calibration_time (last_update_date)",
            "backend_understatement_h": "backend_calibration_time - measured_at = component_age - backend_age; >0 means the backend timestamp makes the component look fresher than its benchmark",
            "canonicalization": "two-qubit gate entities collapsed to undirected pairs per snapshot; older measured_at kept",
            "unavailable": "explicit boolean from projection; unavailable components excluded from age statistics and counted",
            "cutoff_order_violation": "component_age < 0 (excluded, counted) or backend_age < 0 (snapshot counted)",
            "event_reuse_count": "number of retrieved snapshots in which one measurement event (canonical entity, metric, measured_at) appears",
            "snapshot_median_age_label": f"fresh <= {FRESH_MAX_H:g} h; aging ({FRESH_MAX_H:g}, {AGING_MAX_H:g}] h; stale > {AGING_MAX_H:g} h",
            "contains_over_168h": f"snapshot max component age > {WEEK_H:g} h (separate flag)",
            "straggler": f"component age > snapshot median + {STRAGGLER_MARGIN_H:g} h",
            "age_iqr": "within-snapshot interquartile range of component ages; exact-zero share is reported as specified but is fragile because batch measurements differ by seconds, so <=1 min and <=1 h shares are reported alongside",
            "grouping": "backend | entity_type | gate ('-' for qubit properties) | metric",
            "quantiles": "linear interpolation (type 7)",
            "schema_regime_definitions": REGIME_DEFINITIONS,
            "analysis_eligibility_core_fields": ["|".join(core) for core in CORE_ANALYSIS_FIELDS],
            "regime_usage": "main text: analysis_eligibility_regime (comparability); audit/appendix: full_telemetry_schema_regime; metric_vocabulary_regime: coarse historical comparison only",
        },
        "interpretation_boundary": INTERPRETATION_BOUNDARY,
        **audit,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", action="append", help="partition (default: development only)")
    parser.add_argument("--freeze-record", default=None)
    parser.add_argument("--output", default=None, help="write here instead of data/summaries (e.g. for a reproduction check)")
    args = parser.parse_args()
    splits = sorted(set(args.split or ["development"]))
    tag = "_".join(splits)
    projection = INTERIM / f"timestamp_projection_{tag}.csv"
    if not projection.is_file():
        raise SystemExit(f"missing {projection}; run scripts/build_safe_timestamp_projection.py first")
    freeze = Path(args.freeze_record) if args.freeze_record else None
    rows = read_panel_rows(projection, allowed=splits, freeze_record=freeze, repo=ROOT)
    report = build_report(rows, splits, projection)
    output = Path(args.output) if args.output else SUMMARIES / f"timestamp_integrity_audit_{tag}.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"groups={len(report['groups'])} snapshots={len(report['snapshots'])} output={output}")


if __name__ == "__main__":
    main()

"""Case study (F4): published backend-level calibration age vs component benchmark age.

Inputs:
  data/external/vishwakarma2026_selection_layouts.json  (git-ignored; rebuilt by scripts/fetch_vishwakarma_layouts.py; CC BY 4.0)
  data/interim/timestamp_projection_development.csv      (value-free; fail-closed reader, development only)
Output:
  data/summaries/case_study_published_age_definition.json

    python scripts/fetch_vishwakarma_layouts.py        # third-party extract (linked, not republished)
    python scripts/build_safe_timestamp_projection.py
    python scripts/run_published_age_definition_case_study.py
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
from quantum_calibration_staleness.age_definition_case_study import analyze, build_history

ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = ROOT / "data" / "external" / "vishwakarma2026_selection_layouts.json"
PROJECTION = ROOT / "data" / "interim" / "timestamp_projection_development.csv"
OUTPUT = ROOT / "data" / "summaries" / "case_study_published_age_definition.json"

BOUNDARY = (
    "Metadata-derived comparison of two age definitions for the components a published study selected: "
    "backend-level age (selection time minus last_update_date, as in the study's released code) versus "
    "per-property benchmark age reconstructed from our weekly development snapshots. It does not evaluate, "
    "reproduce, or dispute the study's hardware results, which concern refresh benefit, and it makes no claim "
    "about device health. Ages are exact only when the bracketing weekly retrieval pins the latest measurement; "
    "otherwise only bounds are reported. Refresh-campaign selection times are approximate (manifest creation time)."
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(OUTPUT))
    args = parser.parse_args()
    layouts = json.loads(LAYOUTS.read_text(encoding="utf-8"))
    history = build_history(read_panel_rows(PROJECTION))  # development only, fail-closed
    report = {
        "status": "metadata_derived_case_study_not_a_hardware_claim",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_scope": {
            "layouts": LAYOUTS.relative_to(ROOT).as_posix(),
            "layouts_sha256": hashlib.sha256(LAYOUTS.read_bytes()).hexdigest(),
            "layouts_source": layouts["source"],
            "projection": PROJECTION.relative_to(ROOT).as_posix(),
            "projection_sha256": hashlib.sha256(PROJECTION.read_bytes()).hexdigest(),
            "splits": ["development"],
        },
        "safe_fields_used": list(SAFE_FIELDS),
        "components": "T1, T2, readout_error of selected qubits; cz gate_error of hardware couplers with both endpoints selected (approximation to couplers used after routing)",
        "identification_rule": "exact if the next weekly retrieval's latest measured_at <= selection time; else bounded [0, selection - previous retrieval's measured_at]",
        "interpretation_boundary": BOUNDARY,
        **analyze(layouts, history),
    }
    Path(args.output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"rows={len(report['by_campaign_backend'])} output={args.output}")


if __name__ == "__main__":
    main()

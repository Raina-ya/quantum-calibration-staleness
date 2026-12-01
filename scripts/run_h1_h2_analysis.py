"""H1 (secondary, predictive) and H2 (exploratory) analyses.

OUTCOME analysis: reads vendor-reported gate_error values through the fail-closed reader
(development only unless a verified freeze record grants more). On development this is a
pipeline dry run, not a result. Outputs aggregates only (no per-decision values).

    python scripts/run_h1_h2_analysis.py                       # development dry run
    python scripts/run_h1_h2_analysis.py --split backcast_blind --freeze-record docs/freeze_record.json
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

try:
    from scripts import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401
from quantum_calibration_staleness import read_panel_rows
from quantum_calibration_staleness.h1_h2 import build_decisions, h1, h2, load_groups

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "property_event_panel.csv"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", action="append")
    parser.add_argument("--freeze-record", default=None)
    parser.add_argument("--panel", default=str(PANEL))
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    splits = sorted(set(args.split or ["development"]))
    freeze = Path(args.freeze_record) if args.freeze_record else None
    rows = read_panel_rows(Path(args.panel), allowed=splits, freeze_record=freeze, repo=ROOT)
    decisions = build_decisions(load_groups(rows))
    dry_run = splits == ["development"]
    report = {
        "status": "development_pipeline_dry_run_NOT_A_RESULT" if dry_run else "frozen_analysis_output",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_scope": {"splits": splits, "panel": Path(args.panel).name},
        "decision_unit": "latest-value coupler selection per backend x gate (cz, rzz) x weekly cutoff",
        "decisions": len(decisions),
        "decisions_with_next_new_measurement": sum(d["raw_change"] is not None for d in decisions),
        "decisions_with_next_snapshot_regret": sum(d["regret_latest"] is not None for d in decisions),
        "bootstrap": {"method": "backend-week circular block bootstrap", "block_weeks": 4, "replicates": args.replicates},
        "h1": h1(decisions, replicates=args.replicates),
        "h1_definition": (
            "Stratum (backend x gate) Spearman / partial Spearman, combined by stratum size. Incremental predictive value = "
            "partial association of benchmark age given backend age with 95% interval excluding zero. No causal claim."
        ),
        "h2": h2(decisions, replicates=args.replicates),
        "h2_definition": "R1 straggler exclusion; R2 rolling-4 when snapshot median age > 72 h; R3 defer when > 72 h. Exploratory; no success criterion.",
        "interpretation_boundary": (
            "Outcomes are vendor-reported gate errors at the next snapshot, not latent error or application fidelity. "
            + ("Development dry run: validates the pipeline only; must not be cited as evidence." if dry_run else "")
        ),
    }
    output = Path(args.output) if args.output else ROOT / "data" / "summaries" / f"h1_h2_{'_'.join(splits)}.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"decisions={len(decisions)} output={output}")


if __name__ == "__main__":
    main()

"""CLI. Owner runs after fetch_hf_dataset.py. Exit 5 = refused (guard), 2 = input problem.

  python results/hf_sensitivity/run_hf_sensitivity.py --part f4   # allowed now: reads rows with calibrated_time <= latest selection time
  python results/hf_sensitivity/run_hf_sensitivity.py --part f3   # refused until forward analyses exist
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_sensitivity as hs  # noqa: E402

ROOT = hs.ROOT
MANIFEST = ROOT / "data" / "manifests" / "hf_calibration_drift_manifest.json"
LAYOUTS = ROOT / "data" / "external" / "vishwakarma2026_selection_layouts.json"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=("f3", "f4"), required=True)
    ap.add_argument("--replicates", type=int, default=2000)
    a = ap.parse_args()
    if not MANIFEST.exists():
        print("REFUSED: run results/hf_sensitivity/fetch_hf_dataset.py first", file=sys.stderr)
        return 2
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = []
    for f in man["files"]:
        p = ROOT / f["local_path"]
        if not p.exists() or sha(p) != f["sha256"]:
            print(f"REFUSED: missing or hash mismatch {f['local_path']}", file=sys.stderr)
            return 2
        files.append(p)
    ctx = {"generated_at": datetime.now(timezone.utc).isoformat(), "label": hs.LABEL,
           "source": man["repo"], "revision": man["revision"], "files_sha256": {f["local_path"]: f["sha256"] for f in man["files"]},
           "read_columns": list(hs.READ_COLUMNS), "tool_sha256": sha(Path(hs.__file__)),
           "git_head": subprocess.run(["git", "--no-optional-locks", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()}
    if a.part == "f3":
        try:
            hs.require_forward_done()
        except hs.GuardError as e:
            print(f"REFUSED: {e}", file=sys.stderr)
            return 5
        ev = hs.events(hs.read_rows(files))
        out = {**ctx, "part": "F3-HF", **{k: v for k, v in ev.items() if k != "events"},
               "excluded": {f"{b}|{f}": v for (b, f), v in ev["excluded"].items()},
               "tables": hs.f3_tables(ev["events"], replicates=a.replicates)}
        target = ROOT / "data" / "summaries" / "hf_f3_event_weighted_sensitivity.json"
    else:
        layouts = json.loads(LAYOUTS.read_text(encoding="utf-8"))
        t_max = max(hs._ts(s["selection_time"]) for c in layouts["campaigns"] for s in c["snapshots"].values())
        ev = hs.events(hs.read_rows(files, max_calibrated_time=t_max))
        out = {**ctx, "part": "F4-HF", "row_filter": f"calibrated_time <= {t_max.isoformat()}",
               "layouts_sha256": sha(LAYOUTS), "unmapped": ev["unmapped"],
               "by_campaign_backend": hs.f4_ages(ev["events"], layouts)}
        target = ROOT / "data" / "summaries" / "hf_f4_component_age.json"
    target.write_text(json.dumps(out, indent=2, default=str) + "\n", encoding="utf-8")
    print(f"wrote {target.relative_to(ROOT)}")
    for fam in (hs.FAMILY_MAP.values() if a.part == "f3" else ("qubit|T1", "qubit|T2", "qubit|readout_error", "cz|gate_error")):
        if not any(fam in str(x) for x in (out.get("tables") or out.get("by_campaign_backend"))):
            print(f"WARNING: no events for family {fam}; check FAMILY_MAP against the dataset's property names", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

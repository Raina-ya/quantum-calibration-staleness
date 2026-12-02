"""Download the HF archive at a pinned revision into git-ignored data/raw/; write a hash manifest.

  python results/hf_sensitivity/fetch_hf_dataset.py            # resolves 'main' to a commit and pins it
  python results/hf_sensitivity/fetch_hf_dataset.py --revision <sha>

Raw parquet stays local (data/raw/ is git-ignored; third-party data is not redistributed).
This script reads no row content; it only lists and downloads files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "phanerozoic/qiskit-calibration-drift"
UA = {"User-Agent": "quantum-calibration-staleness/hf-sensitivity"}


def get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--revision", default="main")
    a = ap.parse_args()
    info = json.loads(get(f"https://huggingface.co/api/datasets/{REPO}/revision/{a.revision}"))
    sha = info["sha"]
    tree = json.loads(get(f"https://huggingface.co/api/datasets/{REPO}/tree/{sha}/data?recursive=true"))
    paths = sorted(t["path"] for t in tree if t.get("type") == "file" and t["path"].endswith(".parquet"))
    if not paths:
        print("REFUSED: no parquet files found", file=sys.stderr)
        return 2
    out_dir = ROOT / "data" / "raw" / "hf_calibration_drift" / sha
    files = []
    for p in paths:
        dest = out_dir / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.write_bytes(get(f"https://huggingface.co/datasets/{REPO}/resolve/{sha}/{p}"))
        files.append({"remote_path": p, "local_path": dest.relative_to(ROOT).as_posix(),
                      "bytes": dest.stat().st_size, "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()})
    manifest = {"repo": REPO, "requested_revision": a.revision, "revision": sha,
                "fetched_at": datetime.now(timezone.utc).isoformat(), "files": files}
    target = ROOT / "data" / "manifests" / "hf_calibration_drift_manifest.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"pinned {REPO}@{sha}; {len(files)} files; manifest {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

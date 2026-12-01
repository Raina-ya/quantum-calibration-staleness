"""Re-extract selection timestamps and layouts from Vishwakarma (2026) at a pinned commit.

Third-party data are linked, not republished. This script clones (or reads an existing
clone of) github.com/vishwaka-2419/calibration-aware-compilation-transfer, checks out
commit PINNED_COMMIT, verifies the SHA-256 of each source file, and writes
data/external/vishwakarma2026_selection_layouts.json (git-ignored).

Extracted: per-backend snapshot actual_update_datetime and selection time
(primary: retrieved_at, exact; refresh: manifest created_at, approximate), and
per-circuit backend, instance_id, depth, selector, physical_qubits.
Not extracted: scores, counts, or any metric value. Source data license: CC BY 4.0.

    python scripts/fetch_vishwakarma_layouts.py                 # clones into a temp dir
    python scripts/fetch_vishwakarma_layouts.py --source-dir PATH
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "external" / "vishwakarma2026_selection_layouts.json"
REPO_URL = "https://github.com/vishwaka-2419/calibration-aware-compilation-transfer.git"
PINNED_COMMIT = "30d6ac6"
SOURCE_SHA256 = {
    "manifests/primary_manifest_public.json": "22f435921b30759d6b2afa7278c27e75b534fd71e830364a80e63c6d1d2edbcc",
    "manifests/refresh_manifest_public.json": "724b564c66b57132510920a7e7b32815a6694f6ecab428cf8d322fa42c43bc4e",
    "published_data/refresh_diagnostics.csv": "0c10ad18a56a8a878d9e10c436b0b70fc0b04321052db5e5926b86f19327ccaa",
}
SOURCE_META = {
    "work": "Vishwakarma 2026, Quantum Sci. Technol. 11 0450a5 (doi:10.1088/2058-9565/aeb8eb)",
    "repository": "github.com/vishwaka-2419/calibration-aware-compilation-transfer",
    "commit": PINNED_COMMIT,
    "license": "CC BY 4.0 (data, per DATA_LICENSE.md); attribution required",
    "extracted_fields": (
        "per-backend snapshot actual_update_datetime and retrieval/creation time; per-circuit backend, "
        "instance_id, depth, selector, physical_qubits. No scores, counts, or metric values were copied."
    ),
}


def extract(source: Path) -> dict:
    out = {"source": dict(SOURCE_META, files={}), "campaigns": []}
    raw = (source / "manifests/primary_manifest_public.json").read_bytes()
    out["source"]["files"]["manifests/primary_manifest_public.json"] = hashlib.sha256(raw).hexdigest()
    manifest = json.loads(raw)
    circuits, seen = [], set()
    for job in manifest["jobs"]:
        for circuit in job["circuits"]:
            for alias in circuit["aliases"]:
                key = (circuit["backend"], alias["instance_id"], alias["depth"], alias["selector"], tuple(circuit["physical_qubits"]))
                if key in seen:
                    continue
                seen.add(key)
                circuits.append(
                    dict(backend=circuit["backend"], instance_id=alias["instance_id"], depth=alias["depth"],
                         selector=alias["selector"], physical_qubits=circuit["physical_qubits"])
                )
    out["campaigns"].append(
        {
            "campaign": "primary",
            "selection_time_field": "snapshots.<backend>.retrieved_at (exact)",
            "snapshots": {
                backend: {"actual_update_datetime": snap["actual_update_datetime"], "selection_time": snap["retrieved_at"]}
                for backend, snap in manifest["snapshots"].items()
            },
            "circuits": circuits,
        }
    )
    raw = (source / "manifests/refresh_manifest_public.json").read_bytes()
    out["source"]["files"]["manifests/refresh_manifest_public.json"] = hashlib.sha256(raw).hexdigest()
    manifest = json.loads(raw)
    raw_csv = (source / "published_data/refresh_diagnostics.csv").read_bytes()
    out["source"]["files"]["published_data/refresh_diagnostics.csv"] = hashlib.sha256(raw_csv).hexdigest()
    rows = csv.DictReader(raw_csv.decode("utf-8").splitlines())
    circuits = [
        dict(backend=row["backend"], instance_id=row["instance_id"], depth=int(row["depth"]),
             selector="current_full (refresh)", physical_qubits=json.loads(row["current_full_physical_qubits"]))
        for row in rows
    ]
    out["campaigns"].append(
        {
            "campaign": "refresh",
            "selection_time_field": "manifest created_at (APPROXIMATE upper bound; retrieved_at not published)",
            "snapshots": {
                backend: {"actual_update_datetime": snap["actual_update_datetime"], "selection_time": manifest["created_at"]}
                for backend, snap in manifest["snapshots"].items()
            },
            "circuits": circuits,
        }
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", default=None, help="existing clone of the study repository")
    parser.add_argument("--output", default=str(OUTPUT))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(args.source_dir) if args.source_dir else Path(tmp) / "src"
        if not args.source_dir:
            subprocess.run(["git", "clone", "--quiet", REPO_URL, str(source)], check=True)
        head = subprocess.run(["git", "-C", str(source), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        if not head.startswith(PINNED_COMMIT):
            subprocess.run(["git", "-C", str(source), "checkout", "--quiet", PINNED_COMMIT], check=True)
        data = extract(source)
    mismatched = {path: digest for path, digest in data["source"]["files"].items() if SOURCE_SHA256.get(path) != digest}
    if mismatched:
        raise SystemExit(f"source files differ from the pinned hashes: {sorted(mismatched)}")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(json.dumps(data, indent=2).encode("utf-8"))  # LF on every platform; hash-stable
    print(f"wrote {output} from commit {PINNED_COMMIT}; source hashes: {data['source']['files']}")


if __name__ == "__main__":
    main()

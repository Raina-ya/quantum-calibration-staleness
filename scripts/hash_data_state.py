"""Write a timestamped SHA-256 inventory of processed and summary artifacts."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT_DIR = DATA / "manifests"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    generated_at = datetime.now(timezone.utc)
    files = []
    for folder in (DATA / "processed", DATA / "summaries"):
        for path in sorted(item for item in folder.rglob("*") if item.is_file()):
            files.append(
                {
                    "path": path.relative_to(ROOT).as_posix(),
                    "bytes": path.stat().st_size,
                    "sha256": sha256(path),
                }
            )
    report = {
        "generated_at": generated_at.isoformat(),
        "scope": ["data/processed", "data/summaries"],
        "files": files,
        "confirmatory_status": (
            "The original validation/holdout partitions are contaminated for prospective claims after a "
            "documented one-coupler display incident; this manifest records state, not blindness."
        ),
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = generated_at.strftime("%Y%m%dT%H%M%SZ")
    output = OUTPUT_DIR / f"data_state_{timestamp}.json"
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"files={len(files)} output={output}")


if __name__ == "__main__":
    main()

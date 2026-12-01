"""Read-only feasibility probe for historical IBM backend properties.

The script prints no credentials and submits no QPU jobs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from qiskit_ibm_runtime import QiskitRuntimeService


ROOT = Path(__file__).resolve().parents[1]


def compact_snapshot(properties) -> dict:
    payload = properties.to_dict()
    return {
        "backend_name": payload.get("backend_name"),
        "backend_version": payload.get("backend_version"),
        "last_update_date": properties.last_update_date.isoformat(),
        "qubits": payload.get("qubits", []),
        "gates": payload.get("gates", []),
        "general": payload.get("general", []),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--account", default="acctA")
    parser.add_argument("--instance", default="open-instance")
    parser.add_argument("--backend", default="ibm_marrakesh")
    parser.add_argument("--weeks", type=int, default=35)
    args = parser.parse_args()

    service = QiskitRuntimeService(name=args.account, instance=args.instance)
    backend = service.backend(args.backend)
    now = datetime.now(timezone.utc)
    output = ROOT / "data" / "raw" / "feasibility" / args.backend
    output.mkdir(parents=True, exist_ok=True)
    manifest = []

    for week in range(args.weeks):
        requested = now - timedelta(days=7 * week)
        properties = backend.properties(datetime=requested)
        if properties is None:
            manifest.append({"requested_at": requested.isoformat(), "status": "missing"})
            continue
        snapshot = compact_snapshot(properties)
        encoded = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, default=str).encode()
        digest = hashlib.sha256(encoded).hexdigest()
        path = output / f"{requested.date().isoformat()}_{digest[:12]}.json"
        path.write_bytes(encoded)
        manifest.append(
            {
                "requested_at": requested.isoformat(),
                "returned_last_update": snapshot["last_update_date"],
                "sha256": digest,
                "file": path.relative_to(ROOT).as_posix(),
                "status": "ok",
            }
        )

    manifest_path = output / "manifest.json"
    if manifest_path.exists():
        # Raw snapshots are append-only; keep the previous run's manifest instead of overwriting it.
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        manifest_path.rename(output / f"manifest_superseded_{stamp}.json")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    distinct = len({item.get("sha256") for item in manifest if item["status"] == "ok"})
    print(f"requests={len(manifest)} distinct_snapshots={distinct} manifest={manifest_path}")


if __name__ == "__main__":
    main()

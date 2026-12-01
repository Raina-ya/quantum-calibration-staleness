"""Acquire a blind window at its pre-specified cutoffs (run by the owner, after freeze).

Fail-closed: verifies the freeze record before any API request. Prints and returns no
metric values. Stores compact snapshots (same format as scripts/probe_historical_properties.py)
under data/raw/<window>/<backend>/ (git-ignored) and a manifest with:
  requested_at, returned_last_update, sha256 (compact snapshot bytes), and
  full_payload_sha256 = sha256(json.dumps(properties.to_dict(), ensure_ascii=False,
  sort_keys=True, default=str)) — identical to scripts/probe_backcast_schema.py.
For backcast_blind, the manifest is compared against the value-blind probe hashes
(data/manifests/backcast_schema_<backend>.json); the protocol requires them to match.
Cutoffs in the future are skipped (forward weeks can be fetched after they pass).

    python results/blind_tooling/acquire_blind_window.py --window backcast_blind --backend ibm_fez
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from common import FREEZE_RECORD, ROOT, require_access, schedule


def compact(properties, payload: dict) -> dict:
    return {
        "backend_name": payload.get("backend_name"),
        "backend_version": payload.get("backend_version"),
        "last_update_date": properties.last_update_date.isoformat(),
        "qubits": payload.get("qubits", []),
        "gates": payload.get("gates", []),
        "general": payload.get("general", []),
    }


def compare_with_probe(manifest: list[dict], backend: str) -> dict:
    probe_path = ROOT / "data" / "manifests" / f"backcast_schema_{backend}.json"
    if not probe_path.is_file():
        return {"status": "probe_missing", "matched": 0, "mismatched": [], "missing_in_probe": []}
    probe = {r["requested_at"]: r.get("snapshot_sha256") for r in json.loads(probe_path.read_text(encoding="utf-8"))["records"] if r["status"] == "ok"}
    matched, mismatched, missing = 0, [], []
    for item in manifest:
        if item["status"] != "ok":
            continue
        expected = probe.get(item["requested_at"])
        if expected is None:
            missing.append(item["requested_at"])
        elif expected == item["full_payload_sha256"]:
            matched += 1
        else:
            mismatched.append(item["requested_at"])
    return {"status": "compared", "matched": matched, "mismatched": mismatched, "missing_in_probe": missing}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True, choices=["backcast_blind", "forward_blind"])
    parser.add_argument("--backend", required=True)
    parser.add_argument("--account", default="acctA")
    parser.add_argument("--instance", default="open-instance")
    parser.add_argument("--freeze-record", default=str(FREEZE_RECORD))
    args = parser.parse_args()

    require_access(args.window, Path(args.freeze_record))  # before any network request

    from qiskit_ibm_runtime import QiskitRuntimeService

    service = QiskitRuntimeService(name=args.account, instance=args.instance)
    backend = service.backend(args.backend)
    output = ROOT / "data" / "raw" / args.window / args.backend
    output.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    manifest = []
    for requested in schedule(args.window):
        if requested > now:
            manifest.append({"requested_at": requested.isoformat(), "status": "future_skipped"})
            continue
        properties = backend.properties(datetime=requested)
        if properties is None:
            manifest.append({"requested_at": requested.isoformat(), "status": "missing"})
            continue
        payload = properties.to_dict()
        full_hash = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
        snapshot = compact(properties, payload)
        encoded = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, default=str).encode()
        digest = hashlib.sha256(encoded).hexdigest()
        path = output / f"{requested.date().isoformat()}_{digest[:12]}.json"
        path.write_bytes(encoded)
        manifest.append(
            {
                "requested_at": requested.isoformat(),
                "returned_last_update": snapshot["last_update_date"],
                "sha256": digest,
                "full_payload_sha256": full_hash,
                "file": path.relative_to(ROOT).as_posix(),
                "status": "ok",
            }
        )
        del payload, snapshot, encoded
    manifest_path = output / "manifest.json"
    if manifest_path.exists():
        manifest_path.rename(output / f"manifest_superseded_{now.strftime('%Y%m%dT%H%M%SZ')}.json")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    report = {"window": args.window, "backend": args.backend, "acquired_at": now.isoformat(),
              "requests": len(manifest), "ok": sum(m["status"] == "ok" for m in manifest),
              "future_skipped": sum(m["status"] == "future_skipped" for m in manifest),
              "missing": sum(m["status"] == "missing" for m in manifest)}
    if args.window == "backcast_blind":
        report["probe_hash_check"] = compare_with_probe(manifest, args.backend)
    log = ROOT / "results" / "acquisition_log.jsonl"
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(report) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

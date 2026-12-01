"""Acquire a blind window at its pre-specified cutoffs (run by the owner, after freeze).

Order of operations (fail-closed):
  1. verify the freeze record for the window (before any network request);
  2. backcast_blind only: require the frozen value-blind probe output
     data/manifests/backcast_schema_<backend>.json (protocol: probe first);
  3. for each scheduled cutoff (past only): reuse a verified cached snapshot (resume / --offline),
     otherwise request it with retries; compute full_payload_sha256 exactly as the frozen probe;
  4. backcast_blind: compare with the probe hash immediately; on the first mismatch or a
     probe/download status disagreement, stop, write the manifest, log, exit 3.
No metric value is printed or logged. Snapshots (compact format, git-ignored) go to
data/raw/<window>/<backend>/; manifest.json beside them; runs logged to results/blind_run_log.jsonl.

    python results/blind_tooling/acquire_blind_window.py --window backcast_blind --backend ibm_fez
    python results/blind_tooling/acquire_blind_window.py --window forward_blind --backend ibm_fez --offline
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from common import (EXIT_HASH_MISMATCH, EXIT_PRECONDITION, FREEZE_RECORD, ROOT, append_log, require_access,
                    run_context, schedule, sha256_file)


def full_payload_sha256(payload: dict) -> str:
    """Identical to scripts/probe_backcast_schema.py (frozen)."""
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def compact(properties, payload: dict) -> dict:
    """Identical layout to scripts/probe_historical_properties.py compact_snapshot (frozen commit)."""
    return {
        "backend_name": payload.get("backend_name"),
        "backend_version": payload.get("backend_version"),
        "last_update_date": properties.last_update_date.isoformat(),
        "qubits": payload.get("qubits", []),
        "gates": payload.get("gates", []),
        "general": payload.get("general", []),
    }


def load_probe(backend: str, manifests_dir: Path) -> dict:
    path = manifests_dir / f"backcast_schema_{backend}.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    records = json.loads(path.read_text(encoding="utf-8"))["records"]
    return {r["requested_at"]: (r["status"], r.get("snapshot_sha256")) for r in records}


def load_cache(output: Path) -> dict:
    """Previously acquired, integrity-verified entries keyed by requested_at."""
    manifest = output / "manifest.json"
    if not manifest.is_file():
        return {}
    cache = {}
    for item in json.loads(manifest.read_text(encoding="utf-8")):
        if item.get("status") != "ok":
            continue
        path = ROOT / item["file"]
        if path.is_file() and sha256_file(path) == item["sha256"]:
            cache[item["requested_at"]] = item
    return cache


def fetch_with_retry(backend, requested: datetime, retries: int, sleep, backoff: float = 2.0):
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            return backend.properties(datetime=requested), attempt, None
        except Exception as error:  # network/API errors; class name only is recorded
            last_error = type(error).__name__
            if attempt < retries:
                sleep(backoff ** (attempt - 1))
    return None, retries, last_error


def acquire(window, backend_name, backend, output: Path, probe: dict | None, now: datetime,
            retries: int = 3, sleep=time.sleep, offline: bool = False) -> tuple[list[dict], dict]:
    output.mkdir(parents=True, exist_ok=True)
    cache = load_cache(output)
    manifest, summary = [], {"ok": 0, "cached": 0, "missing": 0, "error": 0, "future_skipped": 0,
                             "offline_unavailable": 0, "probe_matched": 0, "aborted": None}
    for requested in schedule(window):
        key = requested.isoformat()
        if requested > now:
            manifest.append({"requested_at": key, "status": "future_skipped"})
            summary["future_skipped"] += 1
            continue
        if key in cache:
            item = dict(cache[key], source="cache")
            summary["cached"] += 1
        elif offline:
            manifest.append({"requested_at": key, "status": "offline_unavailable"})
            summary["offline_unavailable"] += 1
            continue
        else:
            properties, attempts, error = fetch_with_retry(backend, requested, retries, sleep)
            if error is not None:
                item = {"requested_at": key, "status": "error", "error_class": error, "attempts": attempts}
                summary["error"] += 1
            elif properties is None:
                item = {"requested_at": key, "status": "missing", "attempts": attempts}
                summary["missing"] += 1
            else:
                payload = properties.to_dict()
                snapshot = compact(properties, payload)
                encoded = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, default=str).encode()
                digest = hashlib.sha256(encoded).hexdigest()
                path = output / f"{requested.date().isoformat()}_{digest[:12]}.json"
                path.write_bytes(encoded)
                item = {"requested_at": key, "returned_last_update": snapshot["last_update_date"], "sha256": digest,
                        "full_payload_sha256": full_payload_sha256(payload),
                        "file": path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path),
                        "status": "ok", "attempts": attempts, "source": "api"}
                del payload, snapshot, encoded
                summary["ok"] += 1
        if probe is not None:
            probe_status, probe_hash = probe.get(key, ("absent", None))
            if item["status"] == "ok":
                item["probe_match"] = probe_status == "ok" and probe_hash == item["full_payload_sha256"]
            else:
                item["probe_match"] = probe_status != "ok"  # both unavailable is consistent
            if not item["probe_match"]:
                manifest.append(item)
                summary["aborted"] = {"requested_at": key, "reason": "probe_hash_or_status_mismatch",
                                      "probe_status": probe_status, "download_status": item["status"]}
                return manifest, summary
            summary["probe_matched"] += 1
        manifest.append(item)
    return manifest, summary


def write_manifest(output: Path, manifest: list[dict], now: datetime) -> Path:
    path = output / "manifest.json"
    if path.exists():
        path.rename(output / f"manifest_superseded_{now.strftime('%Y%m%dT%H%M%S%fZ')}.json")
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", required=True, choices=["backcast_blind", "forward_blind"])
    parser.add_argument("--backend", required=True)
    parser.add_argument("--account", default="acctA")
    parser.add_argument("--instance", default="open-instance")
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--offline", action="store_true", help="use verified cache only; no API calls")
    parser.add_argument("--freeze-record", default=str(FREEZE_RECORD))
    args = parser.parse_args()

    try:
        require_access(args.window, Path(args.freeze_record))  # fail closed before anything else
    except Exception as error:  # SplitAccessError or unreadable record
        print(f"REFUSED (freeze verification): {error}", file=sys.stderr)
        return EXIT_PRECONDITION
    context = run_context("acquire_blind_window.py", args.window, Path(args.freeze_record))
    context["backend"] = args.backend
    probe = None
    if args.window == "backcast_blind":  # 2. probe must exist first
        try:
            probe = load_probe(args.backend, ROOT / "data" / "manifests")
        except FileNotFoundError as missing:
            append_log(context | {"outcome": "refused_probe_missing", "probe": str(missing)})
            print(f"REFUSED: run the frozen value-blind probe first ({missing})", file=sys.stderr)
            return EXIT_PRECONDITION
    backend = None
    if not args.offline:
        from qiskit_ibm_runtime import QiskitRuntimeService

        backend = QiskitRuntimeService(name=args.account, instance=args.instance).backend(args.backend)
    now = datetime.now(timezone.utc)
    output = ROOT / "data" / "raw" / args.window / args.backend
    manifest, summary = acquire(args.window, args.backend, backend, output, probe, now,
                                retries=args.retries, offline=args.offline)
    manifest_path = write_manifest(output, manifest, now)
    context.update(outcome="aborted_hash_mismatch" if summary["aborted"] else "completed", summary=summary,
                   manifest=manifest_path.relative_to(ROOT).as_posix(), manifest_sha256=sha256_file(manifest_path),
                   finished_at=datetime.now(timezone.utc).isoformat())
    append_log(context)
    print(json.dumps({k: context[k] for k in ("run_id", "window", "backend", "outcome", "summary", "manifest_sha256")}, indent=2))
    return EXIT_HASH_MISMATCH if summary["aborted"] else 0


if __name__ == "__main__":
    sys.exit(main())

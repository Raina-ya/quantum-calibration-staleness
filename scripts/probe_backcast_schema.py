"""Value-blind schema probe of the backcast window (run only AFTER external freeze).

What it does: requests each weekly backcast snapshot from the API. The API
returns the FULL payload, including metric values; this script keeps it only
in memory and persists a value-free summary: returned backend update time, a
SHA-256 of the full serialized payload (so a later analysis download can be
verified identical), metric names per entity type, entity counts, and min/max
per-property measurement times. It never writes or prints a metric value.

This is "value-blind", not "unaccessed": running it means the backcast
payloads have been retrieved. Therefore it refuses to run unless a verified
freeze record grants ``backcast_blind`` (see ``docs/freeze_record.template.json``).
Before freeze, backcast schema compatibility is judged only from IBM's
documented schema and the existing development snapshots.

Submits no QPU jobs and prints no credentials.
Output: data/manifests/backcast_schema_<backend>.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Same weekday and clock time as the existing panel's decision cutoffs.
DEFAULT_FIRST = "2025-11-03T07:33:42.099369+00:00"
DEFAULT_LAST = "2026-03-30T07:33:42.099369+00:00"


def schema_summary(payload: dict) -> dict:
    """Value-free description of one backend-properties payload."""
    qubit_metrics: set[str] = set()
    gate_metrics: set[str] = set()
    gate_names: set[str] = set()
    times: list[str] = []
    for qubit in payload.get("qubits", []):
        for item in qubit:
            qubit_metrics.add(str(item.get("name")))
            if item.get("date"):
                times.append(str(item["date"]))
    for gate in payload.get("gates", []):
        gate_names.add(str(gate.get("gate")))
        for item in gate.get("parameters", []):
            gate_metrics.add(str(item.get("name")))
            if item.get("date"):
                times.append(str(item["date"]))
    return {
        "n_qubits": len(payload.get("qubits", [])),
        "n_gate_entries": len(payload.get("gates", [])),
        "qubit_metric_names": sorted(qubit_metrics),
        "gate_names": sorted(gate_names),
        "gate_parameter_names": sorted(gate_metrics),
        "property_time_min": min(times) if times else None,
        "property_time_max": max(times) if times else None,
    }


def weekly_requests(first: datetime, last: datetime) -> list[datetime]:
    out, current = [], first
    while current <= last:
        out.append(current)
        current += timedelta(days=7)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--account", default="acctA")
    parser.add_argument("--instance", default="open-instance")
    parser.add_argument("--backend", required=True)
    parser.add_argument("--first", default=DEFAULT_FIRST)
    parser.add_argument("--last", default=DEFAULT_LAST)
    parser.add_argument("--freeze-record", default=str(ROOT / "docs" / "freeze_record.json"))
    args = parser.parse_args()

    try:
        from scripts import _bootstrap  # noqa: F401
    except ImportError:
        import _bootstrap  # noqa: F401
    from quantum_calibration_staleness import resolve_allowed

    # Fails closed: no verified freeze record granting backcast_blind -> no API request.
    resolve_allowed(["backcast_blind"], Path(args.freeze_record), ROOT)

    from qiskit_ibm_runtime import QiskitRuntimeService  # imported lazily so tests need no qiskit

    service = QiskitRuntimeService(name=args.account, instance=args.instance)
    backend = service.backend(args.backend)
    records = []
    for requested in weekly_requests(datetime.fromisoformat(args.first), datetime.fromisoformat(args.last)):
        properties = backend.properties(datetime=requested)
        if properties is None:
            records.append({"requested_at": requested.isoformat(), "status": "missing"})
            continue
        payload = properties.to_dict()
        encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode()
        records.append(
            {
                "requested_at": requested.isoformat(),
                "status": "ok",
                "returned_last_update": properties.last_update_date.isoformat(),
                "snapshot_sha256": hashlib.sha256(encoded).hexdigest(),
                "schema": schema_summary(payload),
            }
        )
        del payload, encoded  # values are discarded, never persisted
    output = ROOT / "data" / "manifests" / f"backcast_schema_{args.backend}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "status": "value_blind_schema_probe_post_freeze_no_metric_values_persisted",
        "split": "backcast_blind",
        "probed_at": datetime.now(timezone.utc).isoformat(),
        "backend": args.backend,
        "records": records,
    }
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    ok = [r for r in records if r["status"] == "ok"]
    regimes = {json.dumps(r["schema"]["qubit_metric_names"]) + json.dumps(r["schema"]["gate_parameter_names"]) for r in ok}
    print(f"requests={len(records)} ok={len(ok)} distinct_hashes={len({r['snapshot_sha256'] for r in ok})} schema_regimes={len(regimes)} output={output}")


if __name__ == "__main__":
    main()

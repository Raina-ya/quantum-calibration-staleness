"""Shared helpers for post-freeze blind-window tooling (results/blind_tooling).

This tooling was written AFTER the external freeze (frozen commit c5e9c7d) and BEFORE any
blind-window access, because the frozen package contained the schema probe and the analysis
scripts but no acquisition or blind-panel builder. It implements the frozen protocol
(docs/protocol_freeze_candidate.md at c5e9c7d) and changes no analysis definition.
It lives under results/, an allowed-dirty prefix of the freeze record, so the frozen
verifier (HEAD == frozen commit, clean tree elsewhere) still passes. See results/deviations.md.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "src", ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from quantum_calibration_staleness import git_head, resolve_allowed  # noqa: E402

import hashlib  # noqa: E402
import json  # noqa: E402
import uuid  # noqa: E402

TOOLING_FILES = ("common.py", "acquire_blind_window.py", "build_blind_panel.py")
EXIT_HASH_MISMATCH = 3
EXIT_INTEGRITY = 4
EXIT_PRECONDITION = 5

BACKENDS = ("ibm_fez", "ibm_kingston", "ibm_marrakesh")
WINDOWS = ("backcast_blind", "forward_blind")
PANEL_CLOCK = (7, 33, 42, 99369)  # Monday 07:33:42.099369 UTC, as in the development panel
BACKCAST_FIRST = datetime(2025, 11, 3, *PANEL_CLOCK, tzinfo=timezone.utc)
BACKCAST_LAST = datetime(2026, 3, 30, *PANEL_CLOCK, tzinfo=timezone.utc)
FREEZE_DATE = datetime(2026, 12, 1, tzinfo=timezone.utc)
FORWARD_WEEKS = 8
FREEZE_RECORD = ROOT / "docs" / "freeze_record.json"
# Unit-eligibility rule (protocol fixed data handling #7): family -> required development unit.
UNIT_RULE = {
    ("qubit", "T1"): "us",
    ("qubit", "T2"): "us",
    ("qubit", "readout_error"): "",
    ("gate:cz", "gate_error"): "",
    ("gate:rzz", "gate_error"): "",
}


def schedule(window: str) -> list[datetime]:
    """Pre-specified request cutoffs for a blind window."""
    if window == "backcast_blind":
        out, t = [], BACKCAST_FIRST
        while t <= BACKCAST_LAST:
            out.append(t)
            t += timedelta(days=7)
        return out
    if window == "forward_blind":
        days_to_monday = (7 - FREEZE_DATE.weekday()) % 7 or 7
        first = (FREEZE_DATE + timedelta(days=days_to_monday)).replace(
            hour=PANEL_CLOCK[0], minute=PANEL_CLOCK[1], second=PANEL_CLOCK[2], microsecond=PANEL_CLOCK[3]
        )
        return [first + timedelta(days=7 * i) for i in range(FORWARD_WEEKS)]
    raise ValueError(f"unknown window {window}")


def require_access(window: str, freeze_record: Path = FREEZE_RECORD) -> None:
    """Fail closed unless the frozen verifier grants this window."""
    resolve_allowed([window], Path(freeze_record), ROOT)


def family_key(entity_type: str, entity: str, metric: str) -> tuple:
    if entity_type == "gate":
        return (f"gate:{entity.split(':', 1)[0]}", metric)
    return ("qubit", metric)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_context(script: str, window: str, freeze_record: Path = FREEZE_RECORD) -> dict:
    """Provenance for logs: no metric values."""
    here = Path(__file__).resolve().parent
    return {
        "run_id": uuid.uuid4().hex,
        "script": script,
        "window": window,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "git_head": git_head(ROOT),
        "freeze_record_sha256": sha256_file(freeze_record),
        "tooling_sha256": {name: sha256_file(here / name) for name in TOOLING_FILES},
    }


def append_log(record: dict, log: Path | None = None) -> None:
    log = log or ROOT / "results" / "blind_run_log.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")

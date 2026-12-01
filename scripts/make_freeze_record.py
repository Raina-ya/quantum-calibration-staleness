"""Generate docs/freeze_record.json from the current HEAD using git-blob SHA-256.

Run only after the freeze commit exists and the working tree is clean. Hashes
come from ``git show HEAD:<path>`` (the same bytes the verifier checks), so
CRLF checkouts on Windows cannot produce a mismatching hash.

Attestation fields (external record, verifier, owner approval) are taken from
arguments. If any is omitted it is written empty, and verify_freeze_record()
will refuse the record until the owner fills it. The script then runs the
verifier and reports the result; it never grants access by itself.

Example:
    python scripts/make_freeze_record.py --grant backcast_blind \
        --external https://osf.io/xxxx --verified-by "<owner>" \
        --verified-at 2026-12-05 --owner-approval "<owner> 2026-12-05"
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from scripts import _bootstrap  # noqa: F401
except ImportError:
    import _bootstrap  # noqa: F401
from quantum_calibration_staleness import SplitAccessError, blob_sha256, git_head, verify_freeze_record

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROTOCOL = "docs/protocol_freeze_candidate.md"
DEFAULT_CONFIG = "config/analysis_candidate.json"
DEFAULT_FROZEN = (
    DEFAULT_PROTOCOL,
    DEFAULT_CONFIG,
    "src/quantum_calibration_staleness/splits.py",
    "src/quantum_calibration_staleness/robust_selection.py",
    "scripts/run_development_baselines.py",
    "scripts/run_development_sensitivity.py",
    "scripts/probe_backcast_schema.py",
    "scripts/run_f3_tables.py",
    "scripts/run_h1_h2_analysis.py",
    "scripts/fetch_vishwakarma_layouts.py",
    "src/quantum_calibration_staleness/f3_tables.py",
    "src/quantum_calibration_staleness/h1_h2.py",
    "src/quantum_calibration_staleness/timestamp_audit.py",
)
DEFAULT_ALLOWED_DIRTY = ["data/summaries/", "data/manifests/", "results/", "figures/"]


def build_freeze_record(
    repo: Path,
    *,
    granted_splits: list[str],
    protocol_path: str = DEFAULT_PROTOCOL,
    config_path: str = DEFAULT_CONFIG,
    frozen_paths: tuple[str, ...] | list[str] = DEFAULT_FROZEN,
    external: str = "",
    verified_by: str = "",
    verified_at: str = "",
    owner_approval: str = "",
) -> dict:
    commit = git_head(repo)
    paths = list(dict.fromkeys([protocol_path, config_path, *frozen_paths]))
    return {
        "commit": commit,
        "protocol_path": protocol_path,
        "config_path": config_path,
        "frozen_files": {path: blob_sha256(repo, commit, path) for path in paths},
        "hash_basis": "sha256 of `git show <commit>:<path>` bytes",
        "allowed_dirty_prefixes": DEFAULT_ALLOWED_DIRTY,
        "external_timestamp_record": external,
        "external_record_commit": commit,
        "external_record_verified_by": verified_by,
        "external_record_verified_at": verified_at,
        "owner_approval": owner_approval,
        "granted_splits": granted_splits,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--grant", action="append", required=True, help="split to grant; repeatable")
    parser.add_argument("--external", default="")
    parser.add_argument("--verified-by", default="")
    parser.add_argument("--verified-at", default="")
    parser.add_argument("--owner-approval", default="")
    parser.add_argument("--output", default=str(ROOT / "docs" / "freeze_record.json"))
    args = parser.parse_args()
    record = build_freeze_record(
        ROOT,
        granted_splits=args.grant,
        external=args.external,
        verified_by=args.verified_by,
        verified_at=args.verified_at,
        owner_approval=args.owner_approval,
    )
    output = Path(args.output)
    output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    try:
        verify_freeze_record(output, ROOT)
        print(f"freeze record written and verified: {output} commit={record['commit']}")
        return 0
    except SplitAccessError as error:
        print(f"freeze record written but NOT valid yet: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

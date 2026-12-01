"""Fail-closed access to chronological partitions of the property event panel.

Outcome readers must go through :func:`read_panel_rows`. By default only the
``development`` partition is returned. Any other partition requires a freeze
record (``docs/freeze_record.json``) that passes :func:`verify_freeze_record`:

* every required field is present and non-empty;
* ``commit`` equals the repository's current ``HEAD``;
* every file in ``frozen_files`` (which must include the protocol and the
  analysis configuration) has, at that commit, the recorded SHA-256 of its
  git blob bytes (``git show <commit>:<path>``), never of working-tree bytes,
  which differ under CRLF checkout; use ``scripts/make_freeze_record.py``;
* the working tree has no modified, staged, or untracked files, except under
  the output prefixes listed in ``allowed_dirty_prefixes``; frozen files are
  never allowed to be dirty;
* ``external_record_commit`` equals ``commit``, and the record names who
  verified the external timestamp and when.

What is NOT automated: whether the external timestamp service (e.g. OSF)
really holds that commit. This module cannot reach that service; the owner
attests it through ``external_record_verified_by`` / ``_at``. Treat this as
enforcement of internal consistency plus an explicit human attestation, not
as cryptographic proof of an external timestamp.
"""

from __future__ import annotations

import csv
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Iterable, Iterator

DEFAULT_ALLOWED = frozenset({"development"})
KNOWN_SPLITS = frozenset({"development", "validation", "holdout", "backcast_blind", "forward_blind"})
REQUIRED_FIELDS = (
    "commit",
    "frozen_files",
    "protocol_path",
    "config_path",
    "external_timestamp_record",
    "external_record_commit",
    "external_record_verified_by",
    "external_record_verified_at",
    "owner_approval",
    "granted_splits",
)
DEFAULT_ALLOWED_DIRTY = ("data/summaries/", "data/manifests/", "results/", "figures/")


class SplitAccessError(PermissionError):
    """Raised when a caller requests a partition it is not allowed to read."""


def _git(repo: Path, *args: str) -> str:
    # --no-optional-locks: never leave index.lock behind on read-only checks.
    completed = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise SplitAccessError(f"git {' '.join(args)} failed: {completed.stderr.decode(errors='replace').strip()}")
    return completed.stdout.decode("utf-8", errors="replace")


def blob_sha256(repo: Path, commit: str, relative: str) -> str:
    """SHA-256 of the file as stored in the commit (git-normalized bytes, not working-tree bytes).

    Working-tree bytes can differ from the blob (e.g. CRLF on Windows checkouts),
    so freeze hashes are always computed from ``git show <commit>:<path>``.
    """
    completed = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), "show", f"{commit}:{relative}"],
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise SplitAccessError(f"frozen file {relative} is not present at commit {commit}")
    return hashlib.sha256(completed.stdout).hexdigest()


def git_head(repo: Path) -> str:
    return _git(repo, "rev-parse", "HEAD").strip()


def verify_freeze_record(path: Path, repo: Path | None = None) -> dict:
    """Validate a freeze record against the repository; return it or raise."""
    path = Path(path)
    if not path.is_file():
        raise SplitAccessError(f"freeze record {path} does not exist")
    record = json.loads(path.read_text(encoding="utf-8"))
    missing = [field for field in REQUIRED_FIELDS if not record.get(field)]
    if missing:
        raise SplitAccessError(f"freeze record {path} is missing required fields: {missing}")
    repo = Path(repo) if repo is not None else Path(_git(path.parent, "rev-parse", "--show-toplevel").strip())

    commit = str(record["commit"]).strip()
    head = _git(repo, "rev-parse", "HEAD").strip()
    if not head.startswith(commit) or len(commit) < 12:
        raise SplitAccessError(f"freeze commit {commit} is not the current HEAD {head} (need >=12 hex chars)")
    if str(record["external_record_commit"]).strip() != commit:
        raise SplitAccessError("external_record_commit does not match the freeze commit")

    frozen = record["frozen_files"]
    for key in ("protocol_path", "config_path"):
        if record[key] not in frozen:
            raise SplitAccessError(f"{key} {record[key]} must be listed in frozen_files")
    for relative, expected in frozen.items():
        actual = blob_sha256(repo, head, relative)
        if actual != str(expected).lower():
            raise SplitAccessError(f"SHA-256 mismatch for frozen file {relative}")

    allowed_dirty = tuple(record.get("allowed_dirty_prefixes", DEFAULT_ALLOWED_DIRTY))
    dirty = []
    for line in _git(repo, "status", "--porcelain", "--untracked-files=all").splitlines():
        if not line.strip():
            continue
        relative = line[3:].split(" -> ")[-1].strip().strip('"')
        if relative in frozen or not relative.startswith(allowed_dirty):
            dirty.append(relative)
    if dirty:
        raise SplitAccessError(f"working tree is not clean outside allowed output prefixes: {dirty[:10]}")
    return record


def _check_freeze_record(path: Path | None, requested: frozenset[str], repo: Path | None) -> None:
    if path is None:
        raise SplitAccessError(
            f"partitions {sorted(requested)} require a verified freeze record; none was supplied"
        )
    record = verify_freeze_record(path, repo)
    granted = set(record.get("granted_splits", []))
    if not requested <= granted:
        raise SplitAccessError(f"freeze record grants {sorted(granted)}, not {sorted(requested - granted)}")


def resolve_allowed(
    allowed: Iterable[str] | None,
    freeze_record: Path | None = None,
    repo: Path | None = None,
) -> frozenset[str]:
    """Validate a split request and return the permitted set, failing closed."""
    requested = DEFAULT_ALLOWED if allowed is None else frozenset(allowed)
    unknown = requested - KNOWN_SPLITS
    if unknown:
        raise SplitAccessError(f"unknown partitions requested: {sorted(unknown)}")
    if not requested:
        raise SplitAccessError("empty partition request")
    later = requested - DEFAULT_ALLOWED
    if later:
        _check_freeze_record(freeze_record, later, repo)
    return requested


def read_panel_rows(
    path: Path,
    allowed: Iterable[str] | None = None,
    freeze_record: Path | None = None,
    repo: Path | None = None,
) -> Iterator[dict]:
    """Yield panel rows whose ``split`` is permitted. Validation happens before opening the file."""
    permitted = resolve_allowed(allowed, freeze_record, repo)
    with Path(path).open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or "split" not in reader.fieldnames:
            raise SplitAccessError(f"{path} has no 'split' column; refusing to read outcomes")
        for row in reader:
            if row["split"] in permitted:
                yield row

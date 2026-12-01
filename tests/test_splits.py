from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from quantum_calibration_staleness import (
    SplitAccessError,
    read_panel_rows,
    resolve_allowed,
    verify_freeze_record,
)

GIT = shutil.which("git")


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _write_panel(path: Path) -> Path:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["split", "value"])
        writer.writeheader()
        for split, value in [("development", "1"), ("validation", "2"), ("holdout", "3")]:
            writer.writerow({"split": split, "value": value})
    return path


class DefaultAccessTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.panel = _write_panel(Path(self._tmp.name) / "panel.csv")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_default_returns_development_only(self) -> None:
        self.assertEqual([r["split"] for r in read_panel_rows(self.panel)], ["development"])

    def test_later_split_without_freeze_record_fails_before_reading(self) -> None:
        with self.assertRaises(SplitAccessError):
            next(read_panel_rows(self.panel, allowed=["development", "holdout"]))

    def test_unknown_split_rejected(self) -> None:
        with self.assertRaises(SplitAccessError):
            resolve_allowed(["everything"])


@unittest.skipIf(GIT is None, "git not available")
class FreezeEnforcementTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        _git(self.repo, "init", "-q")
        # Reproduce a Windows checkout on every platform: CRLF working-tree bytes,
        # LF blobs. Working-tree hashes then differ from blob hashes.
        _git(self.repo, "config", "core.autocrlf", "true")
        (self.repo / "docs").mkdir()
        (self.repo / "config").mkdir()
        (self.repo / "docs" / "protocol.md").write_bytes(b"protocol v1\r\nline two\r\n")
        (self.repo / "config" / "analysis.json").write_bytes(b"{\r\n}\r\n")
        (self.repo / ".gitignore").write_bytes(b"docs/freeze_record.json\r\n")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-q", "-m", "freeze")
        self.commit = _git(self.repo, "rev-parse", "HEAD")
        self.record_path = self.repo / "docs" / "freeze_record.json"
        self.record = {
            "commit": self.commit,
            "protocol_path": "docs/protocol.md",
            "config_path": "config/analysis.json",
            "frozen_files": {
                "docs/protocol.md": self._sha("docs/protocol.md"),
                "config/analysis.json": self._sha("config/analysis.json"),
            },
            "external_timestamp_record": "https://osf.io/example",
            "external_record_commit": self.commit,
            "external_record_verified_by": "owner",
            "external_record_verified_at": "2026-12-01",
            "owner_approval": "owner",
            "granted_splits": ["validation"],
        }

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _sha(self, relative: str) -> str:
        """Blob-bytes hash, the same basis the verifier and generator use."""
        blob = subprocess.run(
            ["git", "-C", str(self.repo), "show", f"HEAD:{relative}"], check=True, capture_output=True
        ).stdout
        return hashlib.sha256(blob).hexdigest()

    def _write(self, **overrides) -> Path:
        record = {**self.record, **overrides}
        self.record_path.write_text(json.dumps(record), encoding="utf-8")
        return self.record_path

    def test_valid_record_grants_only_listed_split(self) -> None:
        path = self._write()
        self.assertEqual(resolve_allowed(["validation"], path, self.repo), frozenset({"validation"}))
        with self.assertRaises(SplitAccessError):
            resolve_allowed(["holdout"], path, self.repo)

    def test_working_tree_hash_differs_from_blob_hash_under_crlf(self) -> None:
        working = hashlib.sha256((self.repo / "docs" / "protocol.md").read_bytes()).hexdigest()
        self.assertNotEqual(working, self._sha("docs/protocol.md"))
        bad = dict(self.record["frozen_files"], **{"docs/protocol.md": working})
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(self._write(frozen_files=bad), self.repo)

    def test_generator_produces_verifiable_record(self) -> None:
        from scripts.make_freeze_record import build_freeze_record

        record = build_freeze_record(
            self.repo,
            granted_splits=["backcast_blind"],
            protocol_path="docs/protocol.md",
            config_path="config/analysis.json",
            frozen_paths=["docs/protocol.md", "config/analysis.json"],
            external="https://osf.io/example",
            verified_by="owner",
            verified_at="2026-12-01",
            owner_approval="owner",
        )
        self.assertEqual(record["frozen_files"], self.record["frozen_files"])
        self.record_path.write_text(json.dumps(record), encoding="utf-8")
        self.assertEqual(
            resolve_allowed(["backcast_blind"], self.record_path, self.repo), frozenset({"backcast_blind"})
        )

    def test_generator_without_attestation_is_refused(self) -> None:
        from scripts.make_freeze_record import build_freeze_record

        record = build_freeze_record(
            self.repo,
            granted_splits=["backcast_blind"],
            protocol_path="docs/protocol.md",
            config_path="config/analysis.json",
            frozen_paths=[],
        )
        self.record_path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(self.record_path, self.repo)

    def test_missing_fields_rejected(self) -> None:
        path = self._write(external_record_verified_by="")
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(path, self.repo)

    def test_commit_must_equal_head(self) -> None:
        (self.repo / "notes.txt").write_text("x", encoding="utf-8")
        _git(self.repo, "add", "notes.txt")
        _git(self.repo, "commit", "-q", "-m", "later")
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(self._write(), self.repo)

    def test_sha_mismatch_rejected(self) -> None:
        bad = dict(self.record["frozen_files"], **{"docs/protocol.md": "0" * 64})
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(self._write(frozen_files=bad), self.repo)

    def test_dirty_frozen_file_rejected(self) -> None:
        path = self._write()
        (self.repo / "docs" / "protocol.md").write_bytes(b"edited after freeze\r\n")
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(path, self.repo)

    def test_untracked_file_outside_outputs_rejected(self) -> None:
        path = self._write()
        (self.repo / "sneaky_analysis.py").write_text("print(1)\n", encoding="utf-8")
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(path, self.repo)

    def test_output_prefix_may_be_dirty(self) -> None:
        path = self._write()
        (self.repo / "data" / "summaries").mkdir(parents=True)
        (self.repo / "data" / "summaries" / "out.json").write_text("{}", encoding="utf-8")
        self.assertEqual(verify_freeze_record(path, self.repo)["commit"], self.commit)

    def test_external_commit_mismatch_rejected(self) -> None:
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(self._write(external_record_commit="deadbeef" * 5), self.repo)

    def test_protocol_must_be_frozen(self) -> None:
        files = {"config/analysis.json": self.record["frozen_files"]["config/analysis.json"]}
        with self.assertRaises(SplitAccessError):
            verify_freeze_record(self._write(frozen_files=files), self.repo)


if __name__ == "__main__":
    unittest.main()

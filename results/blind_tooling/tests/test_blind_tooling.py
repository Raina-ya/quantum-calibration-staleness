"""Run with: python results/blind_tooling/tests/test_blind_tooling.py -v
Synthetic only: uses temporary directories and a fake backend; never touches data/raw or the network."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import common  # noqa: E402
from acquire_blind_window import acquire, full_payload_sha256  # noqa: E402
from build_blind_panel import PanelError, apply_unit_rule, build  # noqa: E402
from quantum_calibration_staleness import SplitAccessError  # noqa: E402

AFTER_ALL = datetime(2027, 6, 1, tzinfo=timezone.utc)


class FakeProperties:
    def __init__(self, t: datetime, t1_unit: str = "us"):
        self.last_update_date = t - timedelta(hours=2)
        stamp = (t - timedelta(hours=5)).isoformat()
        self._payload = {
            "backend_name": "fake", "backend_version": "1",
            "qubits": [[{"name": "T1", "date": stamp, "unit": t1_unit, "value": 100.0},
                        {"name": "readout_error", "date": stamp, "unit": "", "value": 0.01}]],
            "gates": [{"gate": "cz", "qubits": [0, 1], "parameters": [{"name": "gate_error", "date": stamp, "unit": "", "value": 0.002}]}],
            "general": [],
        }

    def to_dict(self):
        return json.loads(json.dumps(self._payload))


class FakeBackend:
    def __init__(self, fail_first: int = 0, always_fail: bool = False, none_for=(), t1_unit="us"):
        self.calls = 0
        self.fail_first, self.always_fail, self.none_for, self.t1_unit = fail_first, always_fail, set(none_for), t1_unit

    def properties(self, datetime):  # noqa: A002 (mirrors qiskit signature)
        self.calls += 1
        if self.always_fail or self.calls <= self.fail_first:
            raise ConnectionError("simulated")
        if datetime.isoformat() in self.none_for:
            return None
        return FakeProperties(datetime, self.t1_unit)


def probe_for(window, backend=None, mismatch_at=None, absent_at=None):
    out = {}
    for i, t in enumerate(common.schedule(window)):
        key = t.isoformat()
        if absent_at is not None and i == absent_at:
            out[key] = ("missing", None)
            continue
        digest = full_payload_sha256(FakeProperties(t).to_dict())
        out[key] = ("ok", "0" * 64 if i == mismatch_at else digest)
    return out


def no_sleep(_):
    return None


class ScheduleAndAccessTests(unittest.TestCase):
    def test_backcast_schedule_matches_frozen_probe(self) -> None:
        weeks = common.schedule("backcast_blind")
        self.assertEqual(len(weeks), 22)
        self.assertEqual(weeks[0].isoformat(), "2025-11-03T07:33:42.099369+00:00")
        self.assertEqual(weeks[-1].isoformat(), "2026-03-30T07:33:42.099369+00:00")
        self.assertTrue(all(w.weekday() == 0 for w in weeks))

    def test_forward_schedule_eight_mondays_after_freeze(self) -> None:
        weeks = common.schedule("forward_blind")
        self.assertEqual([w.isoformat() for w in (weeks[0], weeks[-1])],
                         ["2026-12-07T07:33:42.099369+00:00", "2027-01-25T07:33:42.099369+00:00"])
        self.assertEqual(len(weeks), 8)
        self.assertTrue(all(w.weekday() == 0 for w in weeks))

    def test_access_refused_without_valid_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bogus = Path(tmp) / "freeze_record.json"
            bogus.write_text(json.dumps({"commit": "x"}), encoding="utf-8")
            for record in (bogus, Path(tmp) / "missing.json"):
                with self.assertRaises(SplitAccessError):
                    common.require_access("backcast_blind", record)


class UnitRuleTests(unittest.TestCase):
    @staticmethod
    def r(entity_type, entity, metric, unit):
        return {"entity_type": entity_type, "entity": entity, "metric": metric, "unit": unit}

    def test_family_excluded_at_snapshot_level_when_any_unit_differs(self) -> None:
        rows = [self.r("qubit", "0", "T1", "us"), self.r("qubit", "1", "T1", "s"),
                self.r("qubit", "0", "readout_error", ""), self.r("gate", "sx:0", "gate_error", "weird")]
        kept, verdict = apply_unit_rule(rows)
        self.assertEqual(verdict[("qubit", "T1")], "ineligible_unit")
        self.assertEqual(verdict[("qubit", "readout_error")], "eligible")
        self.assertEqual(verdict[("gate:cz", "gate_error")], "absent")
        self.assertEqual([(k["metric"], k["entity"]) for k in kept], [("readout_error", "0"), ("gate_error", "sx:0")])


class AcquireTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name) / "raw"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_forward_future_cutoffs_skipped(self) -> None:
        now = datetime(2026, 12, 20, tzinfo=timezone.utc)
        manifest, summary = acquire("forward_blind", "fake", FakeBackend(), self.out, None, now, sleep=no_sleep)
        self.assertEqual(summary["ok"], 2)
        self.assertEqual(summary["future_skipped"], 6)
        self.assertEqual(len(manifest), 8)

    def test_retry_then_success_and_persistent_error(self) -> None:
        manifest, summary = acquire("forward_blind", "fake", FakeBackend(fail_first=2), self.out, None, AFTER_ALL,
                                    retries=3, sleep=no_sleep)
        self.assertEqual(manifest[0]["attempts"], 3)
        self.assertEqual(summary["ok"], 8)
        manifest, summary = acquire("forward_blind", "fake", FakeBackend(always_fail=True), Path(self._tmp.name) / "r2",
                                    None, AFTER_ALL, retries=2, sleep=no_sleep)
        self.assertEqual(summary["error"], 8)
        self.assertEqual(manifest[0]["error_class"], "ConnectionError")

    def test_missing_snapshot_recorded(self) -> None:
        first = common.schedule("forward_blind")[0].isoformat()
        manifest, summary = acquire("forward_blind", "fake", FakeBackend(none_for=[first]), self.out, None, AFTER_ALL, sleep=no_sleep)
        self.assertEqual(summary["missing"], 1)
        self.assertEqual(manifest[0]["status"], "missing")

    def test_backcast_probe_match_and_abort_on_mismatch(self) -> None:
        manifest, summary = acquire("backcast_blind", "fake", FakeBackend(), self.out, probe_for("backcast_blind"), AFTER_ALL, sleep=no_sleep)
        self.assertEqual(summary["probe_matched"], 22)
        self.assertIsNone(summary["aborted"])
        manifest, summary = acquire("backcast_blind", "fake", FakeBackend(), Path(self._tmp.name) / "r2",
                                    probe_for("backcast_blind", mismatch_at=2), AFTER_ALL, sleep=no_sleep)
        self.assertEqual(len(manifest), 3)
        self.assertEqual(summary["aborted"]["reason"], "probe_hash_or_status_mismatch")
        self.assertFalse(manifest[-1]["probe_match"])

    def test_backcast_abort_when_probe_status_disagrees(self) -> None:
        _, summary = acquire("backcast_blind", "fake", FakeBackend(), self.out, probe_for("backcast_blind", absent_at=0), AFTER_ALL, sleep=no_sleep)
        self.assertEqual(summary["aborted"]["probe_status"], "missing")

    def test_resume_from_verified_cache_without_api_calls_and_offline(self) -> None:
        from acquire_blind_window import write_manifest
        manifest, _ = acquire("forward_blind", "fake", FakeBackend(), self.out, None, AFTER_ALL, sleep=no_sleep)
        write_manifest(self.out, manifest, AFTER_ALL)
        backend = FakeBackend(always_fail=True)
        _, summary = acquire("forward_blind", "fake", backend, self.out, None, AFTER_ALL, sleep=no_sleep)
        self.assertEqual((summary["cached"], backend.calls), (8, 0))
        _, summary = acquire("forward_blind", "fake", None, Path(self._tmp.name) / "empty", None, AFTER_ALL, offline=True)
        self.assertEqual(summary["offline_unavailable"], 8)


class BuildPanelTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.raw = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _acquire(self, window, probe=None, t1_unit="us"):
        from acquire_blind_window import write_manifest
        out = self.raw / window / "ibm_fez"
        manifest, _ = acquire(window, "ibm_fez", FakeBackend(t1_unit=t1_unit), out, probe, AFTER_ALL, sleep=no_sleep)
        write_manifest(out, manifest, AFTER_ALL)
        return out

    def test_forward_panel_labels_and_unit_rule(self) -> None:
        self._acquire("forward_blind", t1_unit="s")
        rows, audit = build("forward_blind", self.raw, backends=("ibm_fez",))
        self.assertTrue(rows and all(r["split"] == "forward_blind" for r in rows))
        self.assertNotIn("T1", {r["metric"] for r in rows})
        self.assertEqual(audit["backends"]["ibm_fez"]["family_snapshot_eligibility"]["qubit|T1"], {"ineligible_unit": 8})

    def test_integrity_failure_aborts(self) -> None:
        out = self._acquire("forward_blind")
        victim = next(out.glob("2026-12-07_*.json"))
        victim.write_bytes(victim.read_bytes() + b" ")
        with self.assertRaises(PanelError) as ctx:
            build("forward_blind", self.raw, backends=("ibm_fez",))
        self.assertEqual(ctx.exception.code, common.EXIT_INTEGRITY)

    def test_backcast_requires_probe_match(self) -> None:
        self._acquire("backcast_blind", probe=None)
        with self.assertRaises(PanelError) as ctx:
            build("backcast_blind", self.raw, backends=("ibm_fez",))
        self.assertEqual(ctx.exception.code, common.EXIT_HASH_MISMATCH)
        self._acquire("backcast_blind", probe=probe_for("backcast_blind"))
        rows, _ = build("backcast_blind", self.raw, backends=("ibm_fez",))
        self.assertTrue(all(r["split"] == "backcast_blind" for r in rows))

    def test_no_manifest_refused(self) -> None:
        with self.assertRaises(PanelError) as ctx:
            build("forward_blind", self.raw, backends=("ibm_fez",))
        self.assertEqual(ctx.exception.code, common.EXIT_PRECONDITION)

    def test_unscheduled_cutoff_rejected(self) -> None:
        out = self._acquire("forward_blind")
        manifest = json.loads((out / "manifest.json").read_text())
        manifest[0]["requested_at"] = "2026-12-08T07:33:42.099369+00:00"
        (out / "manifest.json").write_text(json.dumps(manifest))
        with self.assertRaises(PanelError) as ctx:
            build("forward_blind", self.raw, backends=("ibm_fez",))
        self.assertEqual(ctx.exception.code, common.EXIT_INTEGRITY)


if __name__ == "__main__":
    unittest.main()

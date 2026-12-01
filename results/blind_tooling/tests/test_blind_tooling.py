"""Run with: python results/blind_tooling/tests/test_blind_tooling.py"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import common  # noqa: E402
from build_blind_panel import eligible  # noqa: E402
from quantum_calibration_staleness import SplitAccessError  # noqa: E402


class ScheduleTests(unittest.TestCase):
    def test_backcast_schedule_matches_probe(self) -> None:
        weeks = common.schedule("backcast_blind")
        self.assertEqual(len(weeks), 22)
        self.assertEqual(weeks[0].isoformat(), "2025-11-03T07:33:42.099369+00:00")  # probe DEFAULT_FIRST
        self.assertEqual(weeks[-1].isoformat(), "2026-03-30T07:33:42.099369+00:00")  # probe DEFAULT_LAST
        self.assertTrue(all(w.weekday() == 0 for w in weeks))

    def test_forward_schedule_eight_mondays_after_freeze(self) -> None:
        weeks = common.schedule("forward_blind")
        self.assertEqual(len(weeks), 8)
        self.assertEqual(weeks[0].isoformat(), "2026-12-07T07:33:42.099369+00:00")
        self.assertEqual(weeks[-1].isoformat(), "2027-01-25T07:33:42.099369+00:00")
        self.assertTrue(all(w.tzinfo == timezone.utc and w.weekday() == 0 for w in weeks))


class AccessTests(unittest.TestCase):
    def test_access_refused_without_valid_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bogus = Path(tmp) / "freeze_record.json"
            bogus.write_text(json.dumps({"commit": "x"}), encoding="utf-8")
            with self.assertRaises(SplitAccessError):
                common.require_access("backcast_blind", bogus)
            with self.assertRaises(SplitAccessError):
                common.require_access("backcast_blind", Path(tmp) / "missing.json")


class UnitRuleTests(unittest.TestCase):
    def test_core_families_require_development_units(self) -> None:
        self.assertTrue(eligible({"entity_type": "qubit", "entity": "0", "metric": "T1", "unit": "us"}))
        self.assertFalse(eligible({"entity_type": "qubit", "entity": "0", "metric": "T1", "unit": "s"}))
        self.assertTrue(eligible({"entity_type": "gate", "entity": "cz:1,2", "metric": "gate_error", "unit": ""}))
        self.assertFalse(eligible({"entity_type": "gate", "entity": "rzz:1,2", "metric": "gate_error", "unit": "%"}))
        self.assertIsNone(eligible({"entity_type": "gate", "entity": "sx:1", "metric": "gate_error", "unit": "x"}))
        self.assertIsNone(eligible({"entity_type": "qubit", "entity": "0", "metric": "frequency", "unit": "GHz"}))


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from quantum_calibration_staleness.f3_tables import collect, statistics_of, tables
from tests.test_timestamp_audit import ValueTrap


def r(entity, metric, week, u_hours, entity_type="gate", available="true", backend="b"):
    decision = datetime(2026, 1, 5, 12, tzinfo=timezone.utc) + timedelta(weeks=week)
    calibration = decision - timedelta(hours=1)
    measured = calibration - timedelta(hours=u_hours)
    return {
        "backend": backend, "decision_time": decision.isoformat(), "backend_calibration_time": calibration.isoformat(),
        "entity_type": entity_type, "entity": entity, "metric": metric, "measured_at": measured.isoformat(),
        "split": "development", "available": available, "availability_source": "t", "value": "0.0123456789",
    }


class F3Tests(unittest.TestCase):
    def test_statistics_thresholds_are_strict(self) -> None:
        stats = statistics_of([10.0, 24.0, 30.0, 200.0])
        self.assertEqual(stats["share_u_gt_24h"], 0.5)
        self.assertEqual(stats["share_u_gt_168h"], 0.25)
        self.assertEqual(stats["median_u_h"], 27.0)

    def test_collect_never_reads_value_and_canonicalizes(self) -> None:
        rows = [ValueTrap(r("cz:1,2", "gate_error", 0, 30)), ValueTrap(r("cz:2,1", "gate_error", 0, 30))]
        data = collect(rows)["data"]
        self.assertEqual(sum(len(v) for v in data[("b", "cz|gate_error")].values()), 1)

    def test_unavailable_and_non_family_excluded(self) -> None:
        rows = [
            r("cz:1,2", "gate_error", 0, 30, available="false"),
            r("cz:3,4", "gate_error", 0, 5),
            r("sx:1", "gate_error", 0, 5),
            r("0", "T1", 0, 50, entity_type="qubit"),
        ]
        collected = collect(rows)
        self.assertEqual(collected["excluded"][("b", "cz|gate_error")]["unavailable"], 1)
        self.assertEqual(set(f for _, f in collected["data"]), {"cz|gate_error", "qubit|T1"})

    def test_bootstrap_interval_contains_point_and_is_deterministic(self) -> None:
        rows = [r(f"cz:{i},{i + 1}", "gate_error", w, 10 + 20 * (w % 3)) for w in range(8) for i in range(0, 6, 2)]
        first = tables(collect(rows), replicates=200)
        second = tables(collect(rows), replicates=200)
        self.assertEqual(first, second)
        row = next(x for x in first if x["backend"] == "b")
        lo, hi = row["interval_95"]["median_u_h"]
        self.assertLessEqual(lo, row["median_u_h"])
        self.assertGreaterEqual(hi, row["median_u_h"])
        self.assertEqual(row["snapshots"], 8)


if __name__ == "__main__":
    unittest.main()

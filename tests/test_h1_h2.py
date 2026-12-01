from __future__ import annotations

import random
import unittest
from datetime import datetime, timedelta, timezone

from quantum_calibration_staleness.h1_h2 import build_decisions, h2, load_groups, partial_spearman, ranks, spearman

T0 = datetime(2026, 4, 6, 7, 33, tzinfo=timezone.utc)


def row(coupler, week, value, age_h, backend="b"):
    decision = T0 + timedelta(weeks=week)
    return {
        "backend": backend, "decision_time": decision.isoformat(),
        "backend_calibration_time": (decision - timedelta(hours=1)).isoformat(),
        "entity_type": "gate", "entity": coupler, "metric": "gate_error", "value": str(value),
        "measured_at": (decision - timedelta(hours=age_h)).isoformat(), "split": "development",
    }


class RankStatisticTests(unittest.TestCase):
    def test_ranks_with_ties(self) -> None:
        self.assertEqual(ranks([3.0, 1.0, 3.0, 2.0]), [3.5, 1.0, 3.5, 2.0])

    def test_spearman_monotone(self) -> None:
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [10, 20, 35, 80]), 1.0)

    def test_partial_spearman_removes_shared_driver(self) -> None:
        rng = random.Random(1)
        z = [rng.random() for _ in range(400)]
        x = [a + 0.05 * rng.random() for a in z]
        y = [a + 0.05 * rng.random() for a in z]
        self.assertGreater(spearman(x, y), 0.9)
        self.assertLess(abs(partial_spearman(x, y, [z])), 0.2)


class DecisionTests(unittest.TestCase):
    def rows(self):
        return [
            # week 0: cz:1,2 best (value 0.001) but a straggler (age 100 h vs median 5 h)
            row("cz:1,2", 0, 0.001, 100), row("cz:2,1", 0, 0.001, 100),
            row("cz:3,4", 0, 0.002, 5), row("cz:5,6", 0, 0.003, 5),
            # week 1: new measurement for cz:1,2; cz:3,4 best
            row("cz:1,2", 1, 0.004, 2), row("cz:3,4", 1, 0.0015, 2), row("cz:5,6", 1, 0.003, 2),
            # week 2: everything stale (median > 72 h)
            row("cz:1,2", 2, 0.004, 80), row("cz:3,4", 2, 0.0015, 80), row("cz:5,6", 2, 0.003, 80),
            row("cz:1,2", 3, 0.004, 1), row("cz:3,4", 3, 0.0015, 1), row("cz:5,6", 3, 0.003, 1),
        ]

    def test_decisions_and_rules(self) -> None:
        decisions = build_decisions(load_groups(self.rows()))
        first = decisions[0]
        self.assertEqual(len(decisions), 3)
        self.assertAlmostEqual(first["benchmark_age_h"], 100)
        self.assertAlmostEqual(first["backend_age_h"], 1)
        self.assertAlmostEqual(first["raw_change"], 0.003)
        self.assertAlmostEqual(first["regret_latest"], 0.004 - 0.0015)
        self.assertTrue(first["r1_selected_differs"])  # straggler excluded
        self.assertAlmostEqual(first["regret_r1"], 0.0)  # cz:3,4 chosen
        self.assertFalse(first["r3_defers"])
        self.assertTrue(decisions[2]["r3_defers"])
        result = h2(decisions, replicates=50)
        self.assertEqual(result["interventions"]["r1"]["count"], 1)
        self.assertEqual(result["interventions"]["r3"]["count"], 1)

    def test_unavailable_and_directional_mismatch(self) -> None:
        rows = self.rows() + [row("cz:7,8", 0, 1.0, 5)]
        groups = load_groups(rows)
        self.assertNotIn("cz:7,8", groups[("b", "cz")][0][2])
        with self.assertRaises(ValueError):
            load_groups(self.rows() + [row("cz:4,3", 1, 0.9, 2)])


if __name__ == "__main__":
    unittest.main()

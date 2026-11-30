from __future__ import annotations

import unittest

from quantum_calibration_staleness import (
    ComponentEvidence,
    aggregate_interval,
    candidate_set,
    evidence_interval,
    unique_robust_winner,
)


class RobustSelectionTests(unittest.TestCase):
    def test_component_age_expands_interval(self) -> None:
        fresh = ComponentEvidence(0.1, 0.01, 0.002, 0)
        stale = ComponentEvidence(0.1, 0.01, 0.002, 10)
        fresh_lower, fresh_upper = evidence_interval(fresh)
        stale_lower, stale_upper = evidence_interval(stale)
        self.assertAlmostEqual(fresh_lower, 0.09)
        self.assertAlmostEqual(fresh_upper, 0.11)
        self.assertAlmostEqual(stale_lower, 0.07)
        self.assertAlmostEqual(stale_upper, 0.13)

    def test_nonnegative_weighted_composition(self) -> None:
        components = [
            ComponentEvidence(0.1, 0.01, 0, 0, weight=2),
            ComponentEvidence(0.2, 0.02, 0, 0, weight=1),
        ]
        lower, upper = aggregate_interval(components)
        self.assertAlmostEqual(lower, 0.36)
        self.assertAlmostEqual(upper, 0.44)
        possible = [
            2 * first + second
            for first in (0.09, 0.11)
            for second in (0.18, 0.22)
        ]
        self.assertAlmostEqual(lower, min(possible))
        self.assertAlmostEqual(upper, max(possible))

    def test_winner_and_candidate_set(self) -> None:
        separated = {"a": (0.0, 0.2), "b": (0.3, 0.4), "c": (0.5, 0.7)}
        self.assertEqual(unique_robust_winner(separated), "a")
        self.assertEqual(candidate_set(separated), {"a"})
        overlapping = {"a": (0.0, 0.4), "b": (0.2, 0.5), "c": (0.6, 0.7)}
        self.assertIsNone(unique_robust_winner(overlapping))
        self.assertEqual(candidate_set(overlapping), {"a", "b"})

    def test_negative_age_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ComponentEvidence(0.1, 0.01, 0.002, -1)


if __name__ == "__main__":
    unittest.main()

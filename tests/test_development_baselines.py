from __future__ import annotations

import unittest

from scripts.run_development_baselines import build_events, summarize


class DevelopmentBaselineTests(unittest.TestCase):
    def test_selection_does_not_use_future_availability(self) -> None:
        sequences = {
            ("backend", "cz"): [
                ("t0", {"cz:0,1": (0.01, "m0"), "cz:1,2": (0.02, "m0")}),
                ("t1", {"cz:1,2": (0.03, "m1")}),
            ]
        }
        events = build_events(sequences)
        self.assertEqual(events["latest"][0]["selected"], "cz:0,1")
        self.assertIsNone(events["latest"][0]["regret"])
        summary = summarize(events["latest"])
        self.assertEqual(summary["selected_missing_or_unavailable_next_rate"], 1.0)
        self.assertEqual(summary["mean_regret_identification_interval"][0], 0.0)
        self.assertAlmostEqual(summary["mean_regret_identification_interval"][1], 0.97)


if __name__ == "__main__":
    unittest.main()

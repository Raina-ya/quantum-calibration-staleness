from __future__ import annotations

import json
import unittest
from datetime import datetime, timedelta, timezone

from quantum_calibration_staleness.age_definition_case_study import age_at, analyze, build_history, layout_components
from tests.test_timestamp_audit import ValueTrap

W1 = datetime(2026, 7, 20, 7, 33, tzinfo=timezone.utc)
W2 = datetime(2026, 7, 27, 7, 33, tzinfo=timezone.utc)
T_SEL = datetime(2026, 7, 26, 18, 0, tzinfo=timezone.utc)


def r(entity, metric, decision, measured, entity_type="gate", available="true"):
    return {
        "backend": "b", "decision_time": decision.isoformat(), "backend_calibration_time": decision.isoformat(),
        "entity_type": entity_type, "entity": entity, "metric": metric, "measured_at": measured.isoformat(),
        "split": "development", "available": available, "availability_source": "t", "value": "0.0123456789",
    }


class AgeIdentificationTests(unittest.TestCase):
    def test_exact_when_next_measurement_precedes_selection(self) -> None:
        m = T_SEL - timedelta(hours=30)
        series = [(W1, W1 - timedelta(hours=5), True), (W2, m, True)]
        out = age_at(series, T_SEL)
        self.assertEqual(out["status"], "exact")
        self.assertAlmostEqual(out["lower_h"], 30.0)

    def test_bounded_when_next_measurement_after_selection(self) -> None:
        m_prev = W1 - timedelta(hours=5)
        series = [(W1, m_prev, True), (W2, T_SEL + timedelta(hours=3), True)]
        out = age_at(series, T_SEL)
        self.assertEqual(out["status"], "bounded")
        self.assertEqual(out["lower_h"], 0.0)
        self.assertAlmostEqual(out["upper_h"], (T_SEL - m_prev).total_seconds() / 3600)

    def test_unidentified_without_previous_retrieval(self) -> None:
        series = [(W2, T_SEL + timedelta(hours=3), True)]
        self.assertEqual(age_at(series, T_SEL)["status"], "unidentified")


class CaseStudyTests(unittest.TestCase):
    def rows(self):
        return [
            r("cz:1,2", "gate_error", W1, W1 - timedelta(hours=2)),
            r("cz:2,1", "gate_error", W1, W1 - timedelta(hours=2)),
            r("cz:1,2", "gate_error", W2, T_SEL - timedelta(hours=100)),  # exact, 100 h old at selection
            r("cz:2,1", "gate_error", W2, T_SEL - timedelta(hours=100)),
            r("cz:2,3", "gate_error", W2, T_SEL - timedelta(hours=1)),
            r("1", "T1", W2, T_SEL - timedelta(hours=10), entity_type="qubit"),
            r("1", "prob_meas0_prep1", W2, T_SEL, entity_type="qubit"),  # ignored metric
        ]

    def test_value_never_read(self) -> None:
        build_history([ValueTrap(x) for x in self.rows()])

    def test_couplers_within_layout_only_and_canonical(self) -> None:
        history = build_history(self.rows())
        comps = layout_components("b", [1, 2], history)
        gate_keys = [c for c in comps if c[1] == "gate"]
        self.assertEqual(gate_keys, [("b", "gate", "cz:1,2", "gate_error")])
        self.assertEqual(len([c for c in comps if c[1] == "qubit"]), 6)  # 2 qubits x 3 metrics

    def test_certain_understatement_share(self) -> None:
        layouts = {"campaigns": [{
            "campaign": "c", "selection_time_field": "exact",
            "snapshots": {"b": {"actual_update_datetime": (T_SEL - timedelta(hours=1)).isoformat(), "selection_time": T_SEL.isoformat()}},
            "circuits": [{"backend": "b", "physical_qubits": [1, 2]}],
        }]}
        out = analyze(layouts, build_history(self.rows()))["by_campaign_backend"][0]
        self.assertAlmostEqual(out["published_backend_age_h"], 1.0)
        # identified: cz:1,2 exact 100 h; qubit 1 T1 exact 10 h -> both exceed backend age 1 h
        self.assertEqual(out["share_benchmark_age_certainly_gt_backend_age"], 1.0)
        self.assertEqual(out["share_benchmark_age_certainly_gt_backend_age_plus_24h"], 0.5)
        self.assertNotIn("0.0123456789", json.dumps(out, default=str))


if __name__ == "__main__":
    unittest.main()

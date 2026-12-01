from __future__ import annotations

import unittest
from pathlib import Path

from scripts.normalize_property_timestamps import rows
from scripts.summarize_property_timestamps import describe


class TimestampToolTests(unittest.TestCase):
    def test_normalizes_qubit_and_gate_property_times(self) -> None:
        snapshot = {
            "backend_name": "test_backend",
            "last_update_date": "2026-01-02T00:00:00+00:00",
            "qubits": [[{"name": "T1", "date": "2026-01-01T18:00:00+00:00", "value": 1, "unit": "us"}]],
            "gates": [{"gate": "cz", "qubits": [0, 1], "parameters": [{"name": "gate_error", "date": "2026-01-02T01:00:00+00:00", "value": 0.01, "unit": ""}]}],
        }
        result = list(rows(snapshot, Path("snapshot.json"), "2026-01-02T02:00:00+00:00"))
        self.assertEqual(result[0]["age_hours"], 8)
        self.assertEqual(result[1]["age_hours"], 1)
        self.assertEqual(result[0]["decision_time"], "2026-01-02T02:00:00+00:00")
        self.assertEqual(result[0]["backend_calibration_time"], "2026-01-02T00:00:00+00:00")
        self.assertEqual(result[1]["entity"], "cz:0,1")

    def test_summary_keeps_negative_values(self) -> None:
        result = describe([-2.0, 0.0, 10.0])
        self.assertEqual(result["min"], -2.0)
        self.assertEqual(result["median"], 0.0)
        self.assertEqual(result["max"], 10.0)


if __name__ == "__main__":
    unittest.main()

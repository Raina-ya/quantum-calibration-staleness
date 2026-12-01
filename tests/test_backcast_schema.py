from __future__ import annotations

import json
import unittest
from datetime import datetime

from scripts.probe_backcast_schema import schema_summary, weekly_requests


class BackcastSchemaTests(unittest.TestCase):
    def test_summary_contains_no_metric_values(self) -> None:
        payload = {
            "qubits": [[{"name": "T1", "value": 123.456, "date": "2026-01-01T00:00:00Z"}]],
            "gates": [
                {"gate": "cz", "parameters": [{"name": "gate_error", "value": 0.00987, "date": "2026-01-02T00:00:00Z"}]}
            ],
        }
        text = json.dumps(schema_summary(payload))
        self.assertNotIn("123.456", text)
        self.assertNotIn("0.00987", text)
        self.assertNotIn("value", text)
        self.assertIn("gate_error", text)

    def test_weekly_requests_inclusive(self) -> None:
        first = datetime.fromisoformat("2025-11-03T07:33:42+00:00")
        last = datetime.fromisoformat("2026-03-30T07:33:42+00:00")
        requests = weekly_requests(first, last)
        self.assertEqual(len(requests), 22)
        self.assertEqual(requests[-1], last)


if __name__ == "__main__":
    unittest.main()

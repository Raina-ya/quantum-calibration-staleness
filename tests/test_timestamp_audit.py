from __future__ import annotations

import csv
import json
import tempfile
import unittest
from collections.abc import Mapping
from pathlib import Path

from quantum_calibration_staleness import SplitAccessError, read_panel_rows, run_audit, snapshot_label
from quantum_calibration_staleness.timestamp_audit import AuditDataError, canonicalize
from scripts.build_safe_timestamp_projection import project_row, write_projection
from scripts.run_timestamp_integrity_audit import build_report

DECISION_1 = "2026-01-05T12:00:00+00:00"
DECISION_2 = "2026-01-12T12:00:00+00:00"
CALIBRATION_1 = "2026-01-05T10:00:00+00:00"
CALIBRATION_2 = "2026-01-12T10:00:00+00:00"
# Distinctive outcome values that must never appear in any audit output.
SECRET_VALUES = ("0.0123456789", "0.0987654321", "7.7777777", "1.0")


class ValueTrap(Mapping):
    """A row whose `value` raises if read; iteration exposes it so copying also raises."""

    def __init__(self, data: dict):
        self._data = dict(data)

    def __getitem__(self, key):
        if key == "value":
            raise AssertionError("audit accessed the forbidden 'value' field")
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def get(self, key, default=None):
        if key == "value":
            raise AssertionError("audit accessed the forbidden 'value' field via get()")
        return self._data.get(key, default)


def row(entity, measured_at, *, metric="gate_error", entity_type="gate", decision=DECISION_1,
        calibration=CALIBRATION_1, available="true", split="development", value="0.0123456789"):
    return {
        "backend": "b",
        "decision_time": decision,
        "backend_calibration_time": calibration,
        "entity_type": entity_type,
        "entity": entity,
        "metric": metric,
        "measured_at": measured_at,
        "split": split,
        "available": available,
        "availability_source": "test",
        "value": value,
        "unit": "",
        "age_hours": "999",
        "event_id": "x",
        "source_file": "x",
    }


def hours_before(decision: str, hours: float) -> str:
    from datetime import datetime, timedelta

    return (datetime.fromisoformat(decision) - timedelta(hours=hours)).isoformat()


class AuditTests(unittest.TestCase):
    def test_audit_never_reads_value(self) -> None:
        rows = [ValueTrap(row("cz:1,2", hours_before(DECISION_1, 5))), ValueTrap(row("cz:2,1", hours_before(DECISION_1, 5)))]
        run_audit(rows)  # raises AssertionError if `value` is read or the row is copied wholesale

    def test_undirected_coupler_counted_once(self) -> None:
        rows = [row("cz:1,2", hours_before(DECISION_1, 5)), row("cz:2,1", hours_before(DECISION_1, 6))]
        components, stats = canonicalize(rows)
        self.assertEqual(len(components), 1)
        self.assertEqual(stats["directional_duplicates_merged"], 1)
        self.assertEqual(stats["directional_time_disagreements"], 1)
        self.assertEqual(components[0]["measured_at"], hours_before(DECISION_1, 6))  # older kept
        group = run_audit(rows)["groups"]["b|gate|cz|gate_error"]
        self.assertEqual(group["component_appearances"], 1)
        self.assertEqual(group["component_age_h"]["count"], 1)

    def test_directional_availability_disagreement_is_error(self) -> None:
        rows = [row("cz:1,2", hours_before(DECISION_1, 5)), row("cz:2,1", hours_before(DECISION_1, 5), available="false")]
        with self.assertRaises(AuditDataError):
            canonicalize(rows)

    def test_label_boundaries(self) -> None:
        self.assertEqual(snapshot_label(24.0), "fresh")
        self.assertEqual(snapshot_label(24.0 + 1e-9), "aging")
        self.assertEqual(snapshot_label(72.0), "aging")
        self.assertEqual(snapshot_label(72.0 + 1e-9), "stale")

    def test_snapshot_labels_and_week_flag_end_to_end(self) -> None:
        rows = [
            row("cz:1,2", hours_before(DECISION_1, 24)),
            row("cz:3,4", hours_before(DECISION_1, 24)),
            row("cz:5,6", hours_before(DECISION_1, 200)),
            row("cz:1,2", hours_before(DECISION_2, 80), decision=DECISION_2, calibration=CALIBRATION_2),
        ]
        report = run_audit(rows)
        by_time = {s["decision_time"]: s for s in report["snapshots"]}
        self.assertEqual(by_time[DECISION_1]["label"], "fresh")
        self.assertTrue(by_time[DECISION_1]["contains_over_168h"])
        self.assertEqual(by_time[DECISION_2]["label"], "stale")
        self.assertFalse(by_time[DECISION_2]["contains_over_168h"])

    def test_reuse_and_straggler_counts(self) -> None:
        shared = hours_before(DECISION_1, 2)  # same measurement event visible in both snapshots
        rows = [
            row("cz:1,2", shared),
            row("cz:3,4", hours_before(DECISION_1, 2)),
            row("cz:5,6", hours_before(DECISION_1, 2)),
            row("cz:7,8", hours_before(DECISION_1, 40)),  # straggler: > median(2) + 24
            row("cz:1,2", shared, decision=DECISION_2, calibration=CALIBRATION_2),
        ]
        report = run_audit(rows)
        group = report["groups"]["b|gate|cz|gate_error"]
        self.assertEqual(group["event_reuse_count"]["max"], 2)
        self.assertEqual(group["measurement_events"], 4)
        first = next(s for s in report["snapshots"] if s["decision_time"] == DECISION_1)
        self.assertEqual(first["straggler_count"], 1)
        self.assertEqual(first["components"], 4)
        self.assertAlmostEqual(group["straggler_share"], 1 / 5)

    def test_iqr_zero_and_understatement(self) -> None:
        rows = [row(f"cz:{i},{i + 1}", hours_before(DECISION_1, 30)) for i in range(0, 8, 2)]
        report = run_audit(rows)
        group = report["groups"]["b|gate|cz|gate_error"]
        self.assertEqual(group["share_snapshots_age_iqr_zero"], 1.0)
        self.assertEqual(group["share_snapshots_age_iqr_le_1min"], 1.0)
        # backend age 2 h, component age 30 h -> understatement 28 h
        self.assertAlmostEqual(group["backend_understatement_h"]["median"], 28.0)
        self.assertEqual(group["share_understatement_gt"]["24h"], 1.0)
        self.assertEqual(group["share_component_age_gt"]["72h"], 0.0)

    def test_iqr_seconds_apart_is_not_exact_zero_but_within_one_minute(self) -> None:
        rows = [row(f"cz:{i},{i + 1}", hours_before(DECISION_1, 30 + i / 3600)) for i in range(0, 8, 2)]
        group = run_audit(rows)["groups"]["b|gate|cz|gate_error"]
        self.assertEqual(group["share_snapshots_age_iqr_zero"], 0.0)
        self.assertEqual(group["share_snapshots_age_iqr_le_1min"], 1.0)

    def test_cutoff_violation_and_unavailable_excluded(self) -> None:
        rows = [
            row("cz:1,2", "2026-01-05T12:30:00+00:00"),  # measured after cutoff
            row("cz:3,4", hours_before(DECISION_1, 3), available="false"),
            row("cz:5,6", hours_before(DECISION_1, 3)),
        ]
        group = run_audit(rows)["groups"]["b|gate|cz|gate_error"]
        self.assertEqual(group["component_cutoff_order_violations"], 1)
        self.assertEqual(group["unavailable_appearances"], 1)
        self.assertEqual(group["component_age_h"]["count"], 1)

    def test_three_schema_regime_definitions(self) -> None:
        def snapshot(decision, calibration, extra=(), drop=()):
            fields = [("cz:1,2", "gate_error", "gate"), ("rzz:1,2", "gate_error", "gate"), ("0", "T1", "qubit"),
                      ("0", "T2", "qubit"), ("0", "readout_error", "qubit")] + list(extra)
            return [
                row(entity, hours_before(decision, 3), metric=metric, entity_type=etype, decision=decision, calibration=calibration)
                for entity, metric, etype in fields
                if (entity, metric) not in drop
            ]

        d3 = "2026-01-19T12:00:00+00:00"
        rows = (
            snapshot(DECISION_1, CALIBRATION_1)
            + snapshot(DECISION_2, CALIBRATION_2, extra=[("xslow:0", "gate_error", "gate"), ("measure:0", "threshold", "gate")])
            + snapshot(d3, "2026-01-19T10:00:00+00:00", extra=[("xslow:0", "gate_error", "gate")], drop=[("0", "T1")])
        )
        regimes = run_audit(rows)["schema_regimes"]
        full = regimes["full_telemetry_schema_regime"]["per_backend"]["b"]
        vocab = regimes["metric_vocabulary_regime"]["per_backend"]["b"]
        eligible = regimes["analysis_eligibility_regime"]["per_backend"]["b"]
        self.assertEqual(full["regime_count"], 3)
        self.assertEqual(vocab["regime_count"], 3)  # threshold appears then disappears; T1 dropped
        self.assertEqual(eligible["regime_count"], 2)  # xslow/threshold ignored; only the T1 drop matters
        self.assertEqual(eligible["change_points"], [d3])
        self.assertNotIn("gate|xslow|gate_error", eligible["regimes"][0]["signature"])

    def test_eligibility_regime_ignores_unrelated_fields(self) -> None:
        base = [row("cz:1,2", hours_before(DECISION_1, 3)), row("0", hours_before(DECISION_1, 3), metric="T1", entity_type="qubit")]
        later = [
            row("cz:1,2", hours_before(DECISION_2, 3), decision=DECISION_2, calibration=CALIBRATION_2),
            row("0", hours_before(DECISION_2, 3), metric="T1", entity_type="qubit", decision=DECISION_2, calibration=CALIBRATION_2),
            row("measure_2:0", hours_before(DECISION_2, 3), decision=DECISION_2, calibration=CALIBRATION_2),
        ]
        regimes = run_audit(base + later)["schema_regimes"]
        self.assertEqual(regimes["analysis_eligibility_regime"]["per_backend"]["b"]["regime_count"], 1)
        self.assertEqual(regimes["full_telemetry_schema_regime"]["per_backend"]["b"]["regime_count"], 2)

    def test_qubit_properties_grouped_by_metric(self) -> None:
        rows = [row("0", hours_before(DECISION_1, 3), metric="T1", entity_type="qubit")]
        self.assertIn("b|qubit|-|T1", run_audit(rows)["groups"])


class CompareOutputsTests(unittest.TestCase):
    def test_compare_ignores_generated_at_only(self) -> None:
        from scripts.compare_audit_outputs import diff

        a = {"generated_at": "t1", "x": [1.0, {"y": 2}], "input_scope": {"projection_sha256": "abc"}}
        b = {"generated_at": "t2", "x": [1.0, {"y": 2}], "input_scope": {"projection_sha256": "abc"}}
        self.assertEqual(diff(a, b), [])
        b["input_scope"]["projection_sha256"] = "def"
        b["x"][1]["y"] = 3
        self.assertEqual(len(diff(a, b)), 2)


class ProjectionAndScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.panel = self.dir / "panel.csv"
        rows = [
            row("cz:1,2", hours_before(DECISION_1, 5), value="0.0123456789"),
            row("cz:2,1", hours_before(DECISION_1, 5), value="0.0123456789"),
            row("cz:3,4", hours_before(DECISION_1, 5), value="1.0"),
            row("0", hours_before(DECISION_1, 5), metric="T1", entity_type="qubit", value="7.7777777"),
            row("cz:1,2", hours_before(DECISION_2, 5), decision=DECISION_2, calibration=CALIBRATION_2,
                split="holdout", value="0.0987654321"),
        ]
        for r in rows:
            r.pop("available"), r.pop("availability_source")
        with self.panel.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_projection_availability_and_no_values(self) -> None:
        projected = project_row(row("cz:3,4", hours_before(DECISION_1, 5), value="1.0"))
        self.assertEqual(projected["available"], "false")
        self.assertEqual(project_row(row("cz:1,2", "x", value="0.5"))["available"], "true")
        self.assertEqual(project_row(row("0", "x", metric="T1", value="1.5"))["available"], "true")
        self.assertNotIn("value", projected)

    def test_development_only_by_default_and_fail_closed(self) -> None:
        projection = self.dir / "projection.csv"
        count = write_projection(read_panel_rows(self.panel), projection)
        self.assertEqual(count, 4)  # holdout row never projected
        text = projection.read_text(encoding="utf-8")
        for secret in SECRET_VALUES:
            self.assertNotIn(secret, text)
        self.assertNotIn("value", next(csv.reader(text.splitlines())))
        with self.assertRaises(SplitAccessError):
            next(read_panel_rows(self.panel, allowed=["holdout"]))
        with self.assertRaises(SplitAccessError):
            next(read_panel_rows(projection, allowed=["development", "holdout"]))

    def test_report_json_contains_no_outcome_values(self) -> None:
        projection = self.dir / "projection.csv"
        write_projection(read_panel_rows(self.panel), projection)
        report = build_report(read_panel_rows(projection), ["development"], None)
        text = json.dumps(report)
        for secret in SECRET_VALUES[:3]:
            self.assertNotIn(secret, text)

        def keys(obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    yield key
                    yield from keys(value)
            elif isinstance(obj, list):
                for item in obj:
                    yield from keys(item)

        self.assertNotIn("value", set(keys(report)))
        self.assertEqual(report["status"], "metadata_derived_diagnostic_not_latent_hardware_health")
        self.assertIn("value", report["forbidden_fields"])
        group = report["groups"]["b|gate|cz|gate_error"]
        self.assertEqual(group["component_appearances"], 2)  # cz:1,2 once (undirected) + cz:3,4
        self.assertEqual(group["unavailable_appearances"], 1)


if __name__ == "__main__":
    unittest.main()

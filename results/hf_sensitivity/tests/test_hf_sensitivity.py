"""Synthetic tests for the HF sensitivity tooling. Run: python results/hf_sensitivity/tests/test_hf_sensitivity.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hf_sensitivity as hs  # noqa: E402


def row(backend="ibm_fez", fam="cz_error", prop="cz_gate_error", qa=1, qb=2.0,
        obs="2026-03-02T08:00:00Z", cal="2026-03-01T08:00:00Z", upd="2026-03-02T06:00:00Z"):
    return {"backend": backend, "property_family": fam, "property": prop, "qubit_a": qa, "qubit_b": qb,
            "observed_time": obs, "calibrated_time": cal, "snapshot_update_time": upd}


class Events(unittest.TestCase):
    def test_u_hours_and_event_weighting(self):
        rows = [row(), row(obs="2026-03-02T08:30:00Z", upd="2026-03-02T07:00:00Z")]  # same event seen twice
        ev = hs.events(rows)
        self.assertEqual(len(ev["events"]), 1)
        self.assertAlmostEqual(ev["events"][0]["u_h"], 22.0)  # earliest observation kept

    def test_undirected_pair(self):
        ev = hs.events([row(qa=1, qb=2.0), row(qa=2, qb=1.0)])
        self.assertEqual(len(ev["events"]), 1)

    def test_single_qubit_nan_partner(self):
        ev = hs.events([row(fam="T1", prop="T1", qb=float("nan"))])
        self.assertEqual(ev["events"][0]["pair"], (1, None))
        self.assertEqual(ev["events"][0]["family"], "qubit|T1")

    def test_unmapped_counted_not_guessed(self):
        ev = hs.events([row(fam="readout_error", prop="prob_meas0_prep1")])
        self.assertEqual(ev["events"], [])
        self.assertEqual(ev["unmapped"], {"readout_error|prob_meas0_prep1": 1})

    def test_other_backend_and_missing_update(self):
        ev = hs.events([row(backend="ibm_torino"), row(upd=None)])
        self.assertEqual(ev["counts"]["other_backend"], 1)
        self.assertEqual(ev["excluded"][("ibm_fez", "cz|gate_error")]["missing_snapshot_update_time"], 1)

    def test_order_violation_excluded(self):
        ev = hs.events([row(obs="2026-02-28T00:00:00Z")])
        self.assertEqual(ev["excluded"][("ibm_fez", "cz|gate_error")]["order_violation"], 1)

    def test_value_columns_rejected(self):
        bad = row()
        bad["value"] = 0.01
        with self.assertRaises(hs.GuardError):
            hs.events([bad])


class Tables(unittest.TestCase):
    def test_f3_stats_and_bootstrap_determinism(self):
        rows = [row(qa=i, qb=float(i + 1), cal=f"2026-03-{d:02d}T00:00:00Z", obs=f"2026-03-{d+2:02d}T00:00:00Z",
                    upd=f"2026-03-{d+1:02d}T{(i * 7) % 24:02d}:00:00Z") for i in range(5) for d in range(1, 25, 3)]
        ev = hs.events(rows)["events"]
        a = hs.f3_tables(ev, replicates=50)
        b = hs.f3_tables(ev, replicates=50)
        self.assertEqual(a, b)
        self.assertEqual(a[0]["events"], 40)
        lo, hi = a[0]["interval_95"]["median_u_h"]
        self.assertLessEqual(lo, a[0]["median_u_h"])
        self.assertGreaterEqual(hi, a[0]["median_u_h"])

    def test_f4_exact_age(self):
        rows = [row(fam="T1", prop="T1", qa=3, qb=None, cal="2026-07-20T00:00:00Z", obs="2026-07-20T01:00:00Z", upd="2026-07-20T00:30:00Z"),
                row(fam="T1", prop="T1", qa=3, qb=None, cal="2026-07-26T10:00:00Z", obs="2026-07-26T10:30:00Z", upd="2026-07-26T10:10:00Z"),
                row(fam="T1", prop="T1", qa=3, qb=None, cal="2026-07-27T00:00:00Z", obs="2026-07-27T00:30:00Z", upd="2026-07-27T00:10:00Z"),
                row(qa=3, qb=4.0, cal="2026-07-25T12:00:00Z", obs="2026-07-25T13:00:00Z", upd="2026-07-25T12:30:00Z")]
        layouts = {"campaigns": [{"campaign": "p", "circuits": [{"backend": "ibm_fez", "physical_qubits": [3, 4]}],
                                  "snapshots": {"ibm_fez": {"selection_time": "2026-07-26T12:00:00+00:00",
                                                            "actual_update_datetime": "2026-07-26T11:00:00+00:00"}}}]}
        res = hs.f4_ages(hs.events(rows)["events"], layouts)[0]
        self.assertAlmostEqual(res["published_backend_age_h"], 1.0)
        fam = res["identification_by_family"]
        self.assertEqual(fam["qubit|T1"]["exact_hf"], 1)      # qubit 3 T1, age 2 h (07-27 event ignored)
        self.assertEqual(fam["qubit|T1"]["unidentified_hf"], 1)  # qubit 4 T1 has no events
        self.assertEqual(fam["cz|gate_error"]["exact_hf"], 1)  # coupler 3-4, age 24 h
        self.assertAlmostEqual(res["exact_component_age_h"]["max"], 24.0)
        self.assertAlmostEqual(res["share_component_age_gt_backend_age"], 1.0)


class Guards(unittest.TestCase):
    def test_forward_guard_refuses(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(hs.GuardError):
                hs.require_forward_done(Path(d) / "missing.json")

    def test_reader_requests_only_safe_columns(self):
        self.assertFalse(set(hs.READ_COLUMNS) & set(hs.FORBIDDEN_COLUMNS))
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            self.skipTest("pyarrow not installed")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.parquet"
            data = {c: [str(v) if v is not None else None for v in row().values()][i:i + 1] for i, c in enumerate(row())}
            data["value"] = [float("nan")]  # trap: must never be read
            data["is_new_measurement"] = [True]
            pq.write_table(pa.table(data), p)
            got = hs.read_rows([p])
            self.assertEqual(set(got[0]), set(hs.READ_COLUMNS))


if __name__ == "__main__":
    unittest.main(verbosity=1)

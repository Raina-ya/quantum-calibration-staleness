# HF external sensitivity analysis — owner runbook (DEV-013, DEV-014)

Not a replication of F3. Requires internet access to huggingface.co and `pip install pyarrow`.

1. Tests: `python results/hf_sensitivity/tests/test_hf_sensitivity.py` (11 tests, all must pass).
2. Fetch and pin: `python results/hf_sensitivity/fetch_hf_dataset.py`
   → raw parquet in git-ignored `data/raw/hf_calibration_drift/<sha>/`, manifest in `data/manifests/`.
3. F4-HF (may run now; reads only rows with calibrated_time up to the 2026-07/08 selection times):
   `python results/hf_sensitivity/run_hf_sensitivity.py --part f4` → `data/summaries/hf_f4_component_age.json`
4. F3-HF (full date range; refused until `data/summaries/f3_tables_forward_blind.json` exists):
   `python results/hf_sensitivity/run_hf_sensitivity.py --part f3` → `data/summaries/hf_f3_event_weighted_sensitivity.json`
5. If the run prints "WARNING: no events for family …" or lists unmapped property names, stop and
   record a DEV entry fixing FAMILY_MAP before using any result.

Exit codes: 0 ok, 2 input missing or hash mismatch, 5 refused by the forward guard.

# Blind-window runbook (post-freeze; run on the owner's Windows checkout at c5e9c7d)

Preconditions:

- `git rev-parse HEAD` = `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`.
- `docs/freeze_record.json` present.
- `main` pushed to GitHub (DEV-003).
- No other edits outside `results/`, `data/summaries/`, `data/manifests/`.

Every script below refuses to run if the frozen verifier fails.

## 0. Push the frozen commit (once)

    git push origin main

Then append a DEV entry with the push time to `results/deviations.md`.

## 1. Backcast — value-blind schema probe (frozen script), per backend

    python scripts/probe_backcast_schema.py --backend ibm_fez
    python scripts/probe_backcast_schema.py --backend ibm_kingston
    python scripts/probe_backcast_schema.py --backend ibm_marrakesh

Output: `data/manifests/backcast_schema_<backend>.json`. It holds schema, timestamps, and hashes only.

## 2. Backcast — analysis download (hashes must match the probe)

    python results/blind_tooling/acquire_blind_window.py --window backcast_blind --backend ibm_fez
    (repeat for ibm_kingston, ibm_marrakesh)

Check `probe_hash_check` in the printed report and in `results/acquisition_log.jsonl`. A mismatch is a protocol deviation: stop and record it.

## 3. Backcast — panel, projection, analyses (frozen analysis scripts)

    python results/blind_tooling/build_blind_panel.py --window backcast_blind
    python scripts/build_safe_timestamp_projection.py --split backcast_blind --panel data/processed/property_event_panel_backcast_blind.csv --freeze-record docs/freeze_record.json
    python scripts/run_timestamp_integrity_audit.py --split backcast_blind --freeze-record docs/freeze_record.json
    python scripts/run_f3_tables.py --split backcast_blind --freeze-record docs/freeze_record.json
    python scripts/run_h1_h2_analysis.py --split backcast_blind --panel data/processed/property_event_panel_backcast_blind.csv --freeze-record docs/freeze_record.json

## 4. Forward — after 2027-01-25 07:33:42 UTC (or weekly; past cutoffs only)

Same as steps 2–3 with `--window/--split forward_blind`. No probe is required: forward data did not exist at freeze.

## 5. Reporting rules (frozen)

- Report backcast and forward separately; never pool them with development.
- No new thresholds, rules, metrics, or success criteria.
- Every departure goes into `results/deviations.md` as a new entry.
- After both windows: commit `results/` and the summaries; then run the post-freeze HF timestamp replication (tooling still to be written; append a DEV entry when it is).

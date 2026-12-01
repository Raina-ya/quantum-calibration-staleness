# Blind-window runbook (post-freeze; run on the owner's Windows checkout at c5e9c7d)

Preconditions:

- `git rev-parse HEAD` = `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`.
- `docs/freeze_record.json` present.
- `main` pushed to GitHub (DEV-003).
- No other edits outside `results/`, `data/summaries/`, `data/manifests/`.

Every script below refuses to run if the frozen verifier fails (exit code 5, message `REFUSED (freeze verification)`).

Exit codes:

- `0`: ok.
- `3`: backcast hash or status mismatch against the probe. Stop and record a DEV entry.
- `4`: raw-file integrity failure or a cutoff outside the frozen schedule.
- `5`: precondition failure (freeze verification, missing probe, nothing acquired).

Logs: every run appends one JSON line to `results/blind_run_log.jsonl`. Each line holds the run id, git HEAD, freeze-record SHA-256, tooling SHA-256 values, outcome, and counts. No metric value is logged.

## 0. Push status

Done at 2026-12-01T10:45:29+08:00 (local reflog: `origin/main` and `origin/blind-tooling`, "update by push"); see DEV-006 in `results/deviations.md`.

## 0b. Tests (Windows, before any blind access)

    python -m unittest discover
    python -m pytest
    python results/blind_tooling/tests/test_blind_tooling.py -v

Expected: 59 + 59 repository tests and 15 tooling tests pass.

## 1. Backcast — value-blind schema probe (frozen script), per backend

    python scripts/probe_backcast_schema.py --backend ibm_fez
    python scripts/probe_backcast_schema.py --backend ibm_kingston
    python scripts/probe_backcast_schema.py --backend ibm_marrakesh

Output: `data/manifests/backcast_schema_<backend>.json`. It holds schema, timestamps, and hashes only.

## 2. Backcast — analysis download (hashes must match the probe)

    python results/blind_tooling/acquire_blind_window.py --window backcast_blind --backend ibm_fez
    (repeat for ibm_kingston, ibm_marrakesh)

The downloader refuses (exit 5) if the probe output for that backend is missing. It compares every snapshot with the probe as soon as the snapshot is downloaded, and stops at the first mismatch (exit 3).

- Retries: `--retries N` (default 3, exponential backoff). Persistent failures are recorded as `status: error` with the exception class only.
- Resume: re-running reuses snapshots already on disk whose SHA-256 matches the manifest; only missing cutoffs are requested.
- `--offline` uses the verified cache only and never contacts the API.

## 3. Backcast — panel, projection, analyses (frozen analysis scripts)

    python results/blind_tooling/build_blind_panel.py --window backcast_blind
    # refuses: exit 4 if a raw file's SHA-256 differs from its manifest or a cutoff is off-schedule; exit 3 if any backcast entry lacks probe_match=true
    # unit rule (protocol #7) at snapshot x family level; counts in data/summaries/blind_panel_audit_backcast_blind.json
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

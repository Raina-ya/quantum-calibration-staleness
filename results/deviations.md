# Post-freeze deviations and errata (append-only)

Frozen commit: `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`; external record: https://osf.io/u8e4d/. Entries are appended, never edited. This file lives under `results/` (an allowed-dirty prefix of the freeze record) and is committed only after blind analysis is complete.

## DEV-001 (2026-12-01T02:43:33Z) — acquisition and blind-panel tooling added after freeze, before any blind access

**What:** the frozen package contained the value-blind schema probe and the analysis scripts (`run_f3_tables.py`, `run_h1_h2_analysis.py`, projection builder), but no script to download the analysis snapshots at the pre-specified cutoffs. It also had no builder for a split-labeled blind panel and no implementation of the unit-eligibility rule (protocol fixed data handling #7). `scripts/build_event_panel.py` hard-codes 35 snapshots and the development/validation/holdout labels.

**Resolution:** `results/blind_tooling/` adds:

- `acquire_blind_window.py`: fail-closed; requests the protocol schedule (backcast weekly 2025-11-03 to 2026-03-30; forward eight Mondays from 2026-12-07, all at 07:33:42.099369 UTC). It records full-payload hashes computed exactly as the frozen probe does and compares them with the probe.
- `build_blind_panel.py`: fail-closed; reuses the frozen `normalize_property_timestamps.rows`, applies the unit rule exactly as written, and labels `split=<window>`.

No threshold, rule, metric, estimand, or analysis script is changed. The tooling was written by an external reviewer (Claude) before any blind payload was requested.

**Tooling SHA-256 at creation:**
```
    d33e4b4023a0c31f50ff7a93fbf68b851687bfbf33ced7fe022cfe14f4bb558c  common.py
    b20f4c3faa036933b6c2182fd5dc57c9aa6d1293d01073143e5b3947571f30f6  acquire_blind_window.py
    6ebc7623c01ae3e84b4af7e065ddac928682186a84d05ffb95e5cf06c6e21f46  build_blind_panel.py
    d3325a52ba3c81a2dccc7bc03386c00f4b9b3fe8f54c1d9fd89a5f0680ceba2d  tests/test_blind_tooling.py
```

## DEV-002 (2026-12-01T02:43:33Z) — OSF license metadata

The immutable OSF registration displays CC0 1.0 for the registration, although the form selection was CC BY 4.0 and the registration text states CC BY 4.0 (documentation) and MIT (code). The registration was not altered. The repository's license files govern the repository contents.

## DEV-003 (2026-12-01T02:43:33Z) — frozen commit not yet public at registration time

At 2026-12-01T02:43:33Z, GitHub `main` was at `6829056`, two commits behind the frozen commit `c5e9c7d` cited by the registration. Required action before any blind acquisition: push `main`, then record the push time here as a new entry.

## DEV-004 (2026-12-01T02:43:33Z) — verifier depends on the platform's line-ending setting

On a checkout without `core.autocrlf=true`, CRLF-only differences in tracked files make `verify_freeze_record` report a dirty tree. On the owner's Windows checkout it passes, and on Linux it passes with `core.autocrlf=true` injected. The frozen verifier (`splits.py`) cannot be changed without breaking the freeze. Blind-window runs must use the Windows checkout, or set `core.autocrlf=true` for the run.

## DEV-005 (2026-12-01T02:43:33Z) — independent verification by a delegated agent

The pre-freeze F3/F4 verification and the external-record attestation were performed by Codex as a delegated verifier, not by the owner by hand. This is recorded in the freeze record and the registration.

# External review and edits — 2026-11-30

Reviewer: Claude (external to the Codex sessions), editing on the owner's instruction while Codex was idle. No commit, no push, no validation/holdout/backcast value was read. Processed panels were not regenerated (hashes match `data/manifests/data_state_20261130T080558Z.json`); a new inventory is `data_state_20261130T082707Z.json`.

## What changed

| Area | Change | Files |
|---|---|---|
| Research question | Repository contradicted itself (README/prior-art: original framing rejected; decision log/protocol/config: original MVP retained). Set provisional direction A (freshness diagnostic) with pre-specified H1/H2; owner may override. | `decision_log.md`, `README.md`, `protocol.md`, `protocol_freeze_candidate.md`, `prior_art_synthesis_v0.md`, `development_findings.md`, `config/analysis_candidate.json` |
| Split access | Added fail-closed reader; all development outcome scripts now use it. Later splits need `docs/freeze_record.json` with hashes, commit, external timestamp, owner approval, granted splits. | `src/.../splits.py`, `tests/test_splits.py`, three `scripts/run_*`/`summarize_*` |
| Sensitivity | e = 0 grid replaced by e × d grid. Unique-winner rate falls from 33.3% to 0% once e is at the median anchor; the 33.3% figure is withdrawn. Added outcome-reuse audit (0/120 reused). | `scripts/run_development_sensitivity.py`, `data/summaries/development_selection_sensitivity.json` |
| H2 threshold | 72.0 h = development p90 of coupler evidence ages (ages only, no outcomes). | `config/analysis_candidate.json` |
| Blind windows | Backcast (2025-11-03 to 2026-03-30, not retrieved as of 2026-11-30) + forward window replace the 14-week forward-only plan. Value-blind schema probe added; superseded later the same day to run only after freeze (see second review round). | `scripts/probe_backcast_schema.py`, `tests/test_backcast_schema.py` |
| Provenance | Kingston orphan raw file explained; historical probe no longer overwrites its manifest. | `data_feasibility_log.md`, `scripts/probe_historical_properties.py` |
| Tests | `test_development_baselines.py` was pytest-style and never ran under unittest; converted. Suite: 14 tests. | `tests/` |
| Schedule | Restored owner time budget and weekly rhythm; fixed checkbox inconsistencies; Phase 3 rewritten for H1/H2 and blind windows. | `docs/schedule.md` |
| Caveat | Weekly retrieval makes observed gate-error intervals ≈ 169 h, so per-hour change anchors may understate drift. | `analysis_plan_v0.md`, `development_findings.md` |

## Owner actions (cannot be done by an agent)

1. Confirm or override direction A (vs B/C) in `docs/decision_log.md`.
2. Run `python scripts/probe_backcast_schema.py --backend <name>` for `ibm_fez`, `ibm_kingston`, `ibm_marrakesh` on the Windows machine with the saved IBM account (needs network + credentials). It stores no metric values.
3. Whiteboard-reproduce `docs/theory_sketch.md`.
4. Decide on redistribution terms (Gate A blocker).
5. Commit when ready; then write `docs/freeze_record.json` and register externally before any blind read.

## Open scientific weaknesses (not fixed by edits)

- No theorem specific to asynchronous evidence age yet; current results are elementary.
- The mixed-age effect on point selection is small in development (≤3.2% selector changes), so H2 may fail; the plan reports that outcome as a bounded null.
- H1 was motivated by a single development event (selected coupler age 126.8 h before the `cz:82,83` jump).

## Second round — owner review blockers (same day)

Owner status: direction A **provisional approved, not freeze-ready**.

| Blocker | Resolution | Files |
|---|---|---|
| 1. Tests need PYTHONPATH | `tests/__init__.py`, pytest `pythonpath`, `scripts/_bootstrap.py`; unittest and pytest both pass with 21 tests and no PYTHONPATH | `tests/`, `pyproject.toml`, `scripts/` |
| 2. Freeze is only a guardrail | `verify_freeze_record`: HEAD, frozen-file SHA-256 at commit, clean tree outside output prefixes, external_record_commit; template provided; record git-ignored. External service still attested by the owner, not verified in code | `src/.../splits.py`, `tests/test_splits.py`, `docs/freeze_record.template.json`, `.gitignore` |
| 3. H1 causal risk | Predictive association; raw change + interval + per-hour + regret; backend × gate strata; partial correlation on interval | `protocol_freeze_candidate.md`, `config/analysis_candidate.json` |
| 4. H2 margin, intervention rate | Margin withdrawn; intervention 0/126 → rule withdrawn; alternatives at most 12/126; testability convention (≥ 20 changed decisions) | same, `development_findings.md` |
| 5. Backcast wording | "value-blind schema probe"; refuses without verified freeze record; pre-freeze compatibility from docs and development data only | `scripts/probe_backcast_schema.py`, docs |

Open owner decision before freeze: the H2 path (justified rule / exploratory H2 / kill rule). See `decision_log.md`.

## Third round — route (b) and blob-hash fix (same day)

- **Owner decision:** route (b), narrowed to a timestamp integrity audit plus a snapshot-level staleness diagnostic. H1 is secondary and predictive (incremental signal of benchmark age over backend age). H2 is exploratory (R1–R3, intervention rate and paired intervals, no thresholds). The 20-intervention rule is removed. New kill gate added.
- **Test failure on Windows** (owner report: unittest 2 errors; pytest 19 passed, 2 failed) was caused by hashing working-tree bytes instead of commit blobs. Tests and the new `scripts/make_freeze_record.py` now hash `git show <commit>:<path>`. Tests force `core.autocrlf=true` with CRLF files to reproduce the Windows condition on any platform. Linux: 24/24 under both runners. A Windows re-run by the owner is still required.
- Files: `src/.../splits.py` (`blob_sha256`, `git_head`), `scripts/make_freeze_record.py`, `tests/test_splits.py`, `docs/protocol_freeze_candidate.md` (rewritten), `config/analysis_candidate.json`, `README.md`, `docs/protocol.md`, `docs/schedule.md`, `docs/decision_log.md`, `docs/development_findings.md`, `docs/prior_art_synthesis_v0.md`, `docs/analysis_plan_v0.md`, `docs/freeze_record.template.json`.

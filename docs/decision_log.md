# Decision log

## 2026-11-30 — development-informed pivot idea not adopted

**Trigger:** exploratory development comparisons found that simple age penalties did not visibly separate from latest-value selection on mean next-snapshot reported regret, while sensitivity intervals often produced multiple non-dominated candidates.

**Idea considered:** make non-identifiability, candidate sets, and abstention the main empirical contribution.

**Decision:** not adopted. The comparison had no dependence-aware uncertainty intervals, a single extreme event had not been audited, and missing-next-snapshot handling had not been fixed. More importantly, a negative or abstention-only story would violate the project's requirement to retain a constructive contribution.

**Research line retained:** the MVP remains ranking persistence, top-k retention, future reported regret, and selection optimism under mixed-age calibration evidence. Candidate sets and abstention are secondary outputs. A constructive route must remain in scope, such as an empirically validated freshness diagnostic, a better-calibrated top-k policy, or a data-quality/telemetry tool that demonstrably improves a decision-relevant outcome.

**Evidence status:** data-informed exploratory discussion only. It was formulated after inspecting development results and is not a preregistered hypothesis. Validation and holdout outcomes remain unread.

**Owner review:** pending.

## 2026-11-30 — local confirmatory-window contamination incident

**Incident:** while diagnosing the development extreme-regret event for `ibm_kingston` coupler `cz:82,83`, an ad hoc read-only command omitted the `split == development` filter and printed that coupler's full time series, including its seven validation and seven holdout values.

**Exposure boundary:** one named coupler's `gate_error`, measurement time, evidence age, and decision time were displayed. No aggregate validation/holdout selector comparison was run, and no other pair was intentionally inspected. Nevertheless, the original validation and holdout are no longer fully blind.

**Consequence:** do not describe the existing validation/holdout partitions as untouched confirmatory evidence. Do not run further outcome queries on them. Treat them as contaminated for prospective claims. A later protocol must designate a new forward-collected confirmatory window after external freeze, or restrict the current 35-snapshot panel to exploratory analysis.

**Cause and prevention:** the event-inspection snippet selected by backend/entity but not split. Future outcome readers must require an explicit allowed split in a frozen configuration, reject validation/holdout by default, and have tests for that fail-closed behavior.

## 2026-11-30 (later) — working direction set provisionally; supersedes "MVP retained" wording above

**Context:** the earlier entry today said the original MVP (ranking persistence, top-k retention, future reported regret, selection optimism) is retained. That instruction was written by an external reviewer (Claude) without knowing that Vishwakarma (2026) already covers calibration-aware ranking, selection regret, refresh, top alternatives, and abstention on IBM Heron hardware. The project's own kill rule (owner schedule, §3) says to stop the original framing when prior art covers temporal ranking plus future regret. README and `prior_art_synthesis_v0.md` already recorded that collision, so the repository contradicted itself.

**Options considered:**

- **A — asynchronous evidence age / freshness diagnostic.** Primary question: does the evidence age of the specific components that drive a selection predict next-measurement surprises, and does a freshness-aware rule reduce tail regret relative to latest-value selection? Risk: the mixed-age effect may be small; the gap ("each property already carries a timestamp") may look narrow to reviewers.
- **B — retrospective extension of Vishwakarma (2026).** Keep the original estimands as a 35-week, three-backend public-metadata replication. Risk: weak novelty.
- **C — stop under the kill rule.** Move effort to the four-project synthesis paper or to certificate expiry. Most data tooling is reusable.

**Working decision (provisional, owner may override):** A. Ranking persistence and top-k retention remain as descriptive context, explicitly not claimed as novel. Selection optimism is secondary. Non-identifiability, candidate sets, and abstention are supporting analysis, not the contribution.

**Why A:** it is the only option that keeps both a constructive deliverable (a freshness diagnostic or freshness-aware rule with a testable benefit) and a distinguishable gap relative to the inspected prior art, which uses a single backend-level timestamp per snapshot. The decision was set by the external reviewer on the owner's instruction to proceed without pausing; it was informed by development descriptives (median evidence age, one extreme event whose selected coupler had 126.8 h evidence age) and is therefore data-informed. Its hypotheses must be tested only on a blind window (see below).

**Pre-specified hypotheses for the blind window (fixed before any blind data are read):**

- **H1 (association):** among selected couplers, larger evidence age at the decision cutoff is associated with larger next-measurement absolute change and larger next-snapshot reported regret. Test: rank correlation with backend-week block bootstrap; direction positive.
- **H2 (constructive):** a freshness-aware latest-value rule that skips candidates whose evidence age exceeds a threshold fixed from the development *age distribution only* (not from outcomes) reduces CVaR95 next-snapshot reported regret relative to latest-value selection, without raising mean regret by more than a pre-stated margin.
- If H1 fails, H2 is reported but not interpreted as a freshness mechanism; if both fail, the paper reports a bounded null for the freshness hypothesis plus the timestamp-audit data contribution.

**Owner review:** pending. Reverting to B or C requires editing this entry, README, `protocol_freeze_candidate.md`, and `config/analysis_candidate.json` together.

## 2026-11-30 (later) — sensitivity model corrected; earlier unique-winner rates were an artifact of e = 0

The earlier sensitivity grid fixed the benchmark-error half-width at zero and scaled uncertainty only by `d × age`, with `d` taken from week-to-week change divided by elapsed hours. When week-to-week change is dominated by benchmark error, this makes recently measured components look nearly certain. The grid is now `e × d` with `e` anchored at half the development absolute-change quantiles. Result on development: at `e = 0, d = median` the unique-robust-winner rate is 33.3%, but with `e` at the median anchor (2.1 × 10⁻⁴) it is 0% for every `d`. The earlier 33.3% figure must not be cited as evidence that singleton selection is often certifiable.

## 2026-11-30 (later) — blind window plan revised

The contaminated validation/holdout cannot support prospective claims. Instead of waiting 14 weeks for forward collection alone, two blind sources are designated:

1. **Backcast blind window:** weekly snapshots requested before 2026-04-05 (target 2025-11-03 to 2026-03-30), which have never been downloaded. A schema-only probe (`scripts/probe_backcast_schema.py`) records field names, regimes, and timestamps but writes no metric values. Values are read only after external freeze, through the fail-closed reader with split `backcast_blind`. Limitation: blind but not prospective, and an earlier schema regime may be incompatible.
2. **Forward blind window:** weekly collection starting after external freeze, split `forward_blind`, as a second confirmation.

## 2026-11-30 (owner review) — direction A: provisional approved, not freeze-ready

**Owner decision:** direction A is approved as the provisional working direction. It is more novel than B and worth testing before C. If H1/H2 fail, the project stops under the kill rule. Status: **provisional approved, not freeze-ready.** No backcast probe or freeze record until the five blockers below are closed.

**Owner verification:** the (e, d) correction and withdrawal of the 33.3% singleton figure are accepted. The 72 h threshold reproduces (p90 = 72.00498 h for directional rows and for canonical undirected couplers). 14 tests passed with `PYTHONPATH=src`. No commit or push.

**Blockers raised by owner and how they were addressed (external reviewer, same day):**

1. *Test environment not self-contained* → `tests/__init__.py`, `[tool.pytest.ini_options]`, `scripts/_bootstrap.py`. `python -m unittest discover` and `python -m pytest` both pass from the repository root without `PYTHONPATH`.
2. *Fail-closed was only a guardrail* → `verify_freeze_record()` now checks commit == HEAD, SHA-256 of each frozen file at that commit (protocol and config required), a clean working tree outside declared output prefixes, and external_record_commit == commit with a named verifier. It cannot query the external service; the owner attests that. The freeze record is git-ignored because it references its own commit. Tests use a throwaway git repository.
3. *H1 must be predictive only* → H1 reports raw change, measurement interval, change per hour, and regret jointly, stratified by backend × gate, with partial correlation controlling for interval, and makes no causal claim.
4. *Unjustified 1e-4 margin; intervention rate* → margin withdrawn. The pre-registered rule's development intervention rate is **0/126**, and the best alternatives change at most 12/126 decisions. H2 is marked "not freeze-ready, redesign required", with a convention that H2 is non-informative below 20 changed decisions per window. Root cause: couplers in a snapshot are measured almost simultaneously (within-snapshot age IQR 0 h), so freshness is mostly snapshot-level and a per-coupler freshness rule has little to change.
5. *Backcast is not "never accessed" under the probe* → renamed "value-blind schema probe". It now refuses to run without a verified freeze record. Before freeze, backcast schema compatibility is judged from IBM documentation and development snapshots only.

**Implication for the kill rule:** blocker 4 is substantive, not cosmetic. The constructive half of direction A (H2) may not be testable at useful power on about 130 blind decisions. Before freeze, the owner must choose: (a) a justified rule with a higher expected intervention rate, chosen from mechanism and development ages/values only, never from outcomes; (b) demote H2 to exploratory and make the timestamp audit plus a snapshot-level staleness diagnostic the constructive contribution; or (c) apply the kill rule now.

**Handoff note:** the earlier status summary `claude/status_2026-11-30.md` was saved to the claude.ai Project attached to the chat, not to this repository. The in-repository record is `docs/review_2026-11-30_external.md` and this log.

## 2026-11-30 — Windows audit reproduction verified

The timestamp-integrity audit was independently reproduced from the development partition on Windows at `D:\Codex\quantum-calibration-staleness`.

- `python -m unittest discover -s tests -v`: 40/40 passed.
- `python -m pytest -q`: 40/40 passed.
- The safe projection contained 293,993 development rows and no metric-value column.
- Projection SHA-256: `214f515b1d62328d5b2d4ac1f3c461c1586b98ed27d26f79618396204fe2c5c5`.
- Rebuilt audit: 88 groups and 1,563 group-by-snapshot records.
- `compare_audit_outputs.py` reported `IDENTICAL (ignoring generated_at)` against `data/summaries/timestamp_integrity_audit_development.json`.
- No Git lock file was present. No validation, holdout, backcast, or freeze-record data was accessed.

The three schema definitions are retained with distinct roles: `analysis_eligibility_regime` for main-text comparability, `full_telemetry_schema_regime` for the integrity audit/appendix, and `metric_vocabulary_regime` only for coarse historical comparison.

## 2026-11-30 (owner decision) — route (b), narrowed: timestamp integrity audit + snapshot-level staleness diagnostic

**Decision:** route (b). This is not a freshness-aware selector paper. Searching for a coupler rule with more interventions would mean tuning rules to rescue H2, which is data-informed overfitting.

**Structure:**

- **Primary contribution:** separate request time, control-calibration time, and property measurement time; quantify how far backend timestamps misrepresent benchmark freshness; ship a reproducible audit and a snapshot-level expiry diagnostic.
- **H1 (secondary, predictive):** does snapshot-level benchmark age add risk signal beyond the backend timestamp? No causal claim.
- **H2 (exploratory):** R1–R3, fixed from mechanism and development ages/values only, reported with intervention count/rate and paired block-bootstrap effect intervals. No success requirement and no confirmatory benefit claim.
- **Coupler-level mixed age:** reported as a small effect involving a few stragglers.
- **Kill gate:** stop if both backcast and forward windows show no incremental predictive value of benchmark age **and** the audit tool is not sufficiently distinct from existing work. No third selector.

**Removed:** the "fewer than 20 interventions = non-informative" rule. Intervals that include zero are written as "direction not determined (underpowered)", with no event-count threshold.

**Owner test report:** the previous round's "21 passed" did not reproduce on Windows (unittest: 2 errors; pytest: 19 passed, 2 failed). Cause: the tests hashed working-tree bytes while the verifier hashes commit blobs, and these differ after CRLF normalization. Fix: the tests and the new `scripts/make_freeze_record.py` both hash `git show <commit>:<path>` bytes. The test repository forces `core.autocrlf=true` with CRLF files, so the Windows condition reproduces on every platform. A regression test asserts that a working-tree hash is rejected. Linux: unittest 24 OK, pytest 24 passed. The owner must re-run both on Windows before freeze.

**Status:** no commit, no push, no blind outcome read.

## 2026-11-30 — timestamp integrity audit implemented (development only); IQR wording corrected

**Implemented:**

- `scripts/build_safe_timestamp_projection.py`: the only step that reads a metric value, and only to set an explicit `available` boolean (gate_error ≥ 1.0 sentinel; other metrics have no sentinel and are set to true). It writes no value.
- `scripts/run_timestamp_integrity_audit.py` and `src/quantum_calibration_staleness/timestamp_audit.py`: read only `SAFE_FIELDS` through the fail-closed reader.
- Output: `data/summaries/timestamp_integrity_audit_development.json`. Projection: `data/interim/` (git-ignored).
- Tests: 13 synthetic tests in `tests/test_timestamp_audit.py`, including a value-trap mapping that raises on any access to `value`. Suite: 37/37 under both unittest and pytest on Linux.

**Correction:** earlier text said the within-snapshot coupler age IQR is "0 h". That figure came from an ad hoc nearest-rank calculation in which the quartile ranks happened to share an identical timestamp. Under the audit's interpolated quantiles, IQR is exactly 0 in no cz/rzz/T1/T2 snapshot, but it is ≤ 1 h in every snapshot and ≤ 1 min in 86–100% of snapshots: batch timestamps differ by seconds. The substantive conclusion (batch measurement; freshness varies mainly between snapshots) is unchanged. Wording was corrected in `development_findings.md`, `protocol_freeze_candidate.md`, and the config. The audit reports exact-0, ≤ 1 min, and ≤ 1 h shares.

**Status:** development-only metadata results; not paper claims. No validation/holdout regeneration, no backcast probe, no freeze-record change, no commit or push. Next step: feature-matrix collision check against Xu and Szefer, Deng, and Vishwakarma.

## 2026-11-30 — three named schema-regime definitions; audit reproduction check

**Owner Windows verification:** unittest 37/37, pytest 37/37, no `.git` lock, `git diff --check` clean, no commit/push/blind access.

**Owner decision (schema regimes):** keep all three, explicitly named. Main text uses `analysis_eligibility_regime`; the audit/appendix uses `full_telemetry_schema_regime`; `metric_vocabulary_regime` is only a coarse historical comparison. Implemented in `timestamp_audit.py` (`CORE_ANALYSIS_FIELDS`, `REGIME_DEFINITIONS`). The JSON records the definitions and per-backend change points.

**Development results (metadata only):**

- `analysis_eligibility_regime`: one regime on every backend; all five core fields are present in all 21 development snapshots. Data are comparable for the core analysis.
- `full_telemetry_schema_regime`: 4/4/3 regimes (fez/kingston/marrakesh); sequences not identical across backends. Change points: fez 05-18, 06-01, 06-15, 08-10; kingston 05-25, 06-08, 06-15, 08-10; marrakesh 06-15, 08-10. The `xslow` regime appears and then disappears, so a signature can recur.
- `metric_vocabulary_regime`: three regimes, an identical sequence on all backends (06-15, 08-10), reproducing the earlier "three synchronized regimes".

**Provenance gap raised by owner:** on Windows the audit JSON existed but `data/interim/timestamp_projection_development.csv` did not. From the agent's Linux view of the same folder, the file existed (50.8 MB, written 08:47 UTC). This suggests the large git-ignored file did not sync to the Windows view, or a different path was checked; the cause is unconfirmed.

**Reproduction check (Linux):**

- Rebuilt projection SHA-256 equals the earlier one (`214f515b1d62328d5b2d4ac1f3c461c1586b98ed27d26f79618396204fe2c5c5`).
- `groups`, `snapshots`, `canonicalization`, and `input_scope` are identical to the earlier JSON; the only differences are the intended regime restructuring.
- Two consecutive runs of the new audit compare IDENTICAL via `scripts/compare_audit_outputs.py` (ignores only `generated_at`).
- `run_timestamp_integrity_audit.py` gained `--output` so a reproduction run does not overwrite the reference.

**Still required before the collision check:** the owner reproduces the audit on Windows with the three commands in `docs/schedule.md` and records IDENTICAL or the differences.

Tests: 40/40 (unittest and pytest, Linux). No blind split touched.

## 2026-11-30 (late) — collision check, backcast compatibility, data terms (external reviewer; owner decision pending)

**Collision check** (`docs/collision_check_route_b.md`):

- Sources: Xu & Szefer 2023, Deng 2025, Vishwakarma 2026 (released code inspected), Ravi et al., Dasgupta & Humble, the Hugging Face dataset `phanerozoic/qiskit-calibration-drift` with its collector, informal XuanJi-ISA drafts, and IBM docs with Qiskit/documentation #5713 and PR #5749.
- Covered by existing work: the three-time separation and per-property age (IBM docs; HF dataset on the same three backends at 30-min cadence, CC-BY-4.0), and reuse flags (HF).
- Not found anywhere checked:
  - **F3**, quantified understatement of benchmark age by `last_update_date`;
  - **F4**, the link to published age definitions (Vishwakarma's released code defines calibration age as job start minus `last_update_date`; per-property dates are used only for a placeholder field).
- Partial: H1-type incremental predictive analysis.
- Reviewer assessment: kill-gate condition 2 is borderline. If route (b) continues, the primary contribution should be reframed from "timestamp integrity audit" to "backend calibration timestamps understate benchmark freshness: quantification and consequences for age definitions in the literature", with the audit as method. Otherwise, a short note.

**Backcast compatibility** (`docs/backcast_schema_compatibility.md`): provisionally compatible for core fields. Informal reports of sub-µs T1 before 2026-05-08 in the HF dataset are not reproduced in our development `properties(datetime=)` retrievals (units `us`, no T1/T2 < 1 µs before or after). This used development T1/T2 values only, outside the value-blind audit. Residual risks (coverage for fez/kingston, earlier regimes, unit anomalies) are left to the post-freeze value-blind probe and a pre-specified unit-eligibility rule.

**Data terms** (`docs/data_terms_memo.md`): no specific redistribution clause located in the reviewed IBM terms chain; not a legal opinion; Gate A remains open with three owner options.

**Blindness caution:** the HF dataset covers 2026-01-31 onward and overlaps the backcast window's last two months. Do not open its values for those dates before freeze.

**Owner decisions requested:**

1. Kill-gate condition 2 (continue as paper with the F3+F4 reframing / short note / stop).
2. Gate A option.
3. Whether the HF dataset may be used (timestamps only before freeze; values only after).

No commit, push, blind access, or freeze-record change.

## 2026-12-01 (delegated owner decision) — continue as a short technical/data note

**Kill-gate condition 2:** pass only at short-note scope. The project continues, but the current evidence does not justify a full-paper claim of a new timestamp model, freshness method, or selector. Existing work already exposes the three timestamps, per-property age, and reuse flags. The surviving contribution is narrower: (F3) quantify how much `last_update_date` understates the age of decision-relevant benchmark evidence, and (F4) show how that mismatch enters a published backend-level calibration-age definition. The audit is the reproducible method; the fresh/aging/stale labels are a reporting interface, not a novelty claim.

**Upgrade rule:** a full-paper scope may be reconsidered only if both blind windows show a reproducible incremental predictive signal for benchmark age beyond backend age under the frozen H1 analysis. Development results cannot trigger that upgrade.

**Gate A / release policy:** do not redistribute raw IBM backend-property payloads. Release code, schemas, manifests that contain no vendor values, and aggregate derived summaries. Third-party data remain under their own terms and are linked rather than republished.

**HF overlap policy:** do not inspect the Hugging Face dataset's overlapping backcast-period timestamps or values before the external freeze. Although timestamps are not metric values, they are outcomes for the primary metadata audit. After freeze, use its CC-BY-4.0 timestamp fields only as a pre-specified external replication; any value-based use requires a separate declared analysis.

**Status:** positioning and data policy decided; no commit, push, blind access, or new analysis.

## 2026-12-01 — pre-freeze verification and close-source access completed

**State reconciliation:** Gate A passes under the approved no-raw-redistribution policy. Gate B passes for the short-note gap after two unchanged citation rounds and a complete read of the official 16-page open-access Vishwakarma (2026) article. The article does not use `last_update_date` in its text; F4 is therefore labeled as a claim about the pinned released implementation, not the article's hardware conclusions.

**Reproduction:** F3 reproduced exactly. Two current H1/H2 runs were exactly identical; comparison with the tracked baseline found only three floating-point tail differences of at most `4.2e-17`, attributable to cross-runtime arithmetic. A strict-structure, tolerant-float JSON comparator and regression tests were added. The original result file was not rewritten.

**Manuscript boundary:** the conclusion now labels all current estimates as exploratory development evidence and makes blind-window replication a condition of the recommendation. Archived hardware transport analysis is excluded from the short-note MVP because it does not identify an age effect and would expand the estimand.

**History decision:** do not rewrite or force-push the repository to remove previously tracked non-secret vendor observations. Preserve the audit trail and keep the current public release boundary explicit.

**Remaining human gates:** independently reproduce the F3/F4 definitions on a whiteboard; externally register and attest the freeze record. No blind split was accessed.

## 2026-12-01 — delegated independent verification

The owner explicitly delegated all three remaining freeze tasks to Codex. Codex independently re-derived F3 and checked the F4 identification rule, including sign cases, a counterexample to false exact identification, and the article-versus-implementation claim boundary. The result is recorded in `docs/independent_verification_2026-12-01.md`. It is labeled as a Codex reviewer verification and is not represented as a handwritten owner exercise.

For the external record, truthful attestation text is fixed as follows: `verified_by` names Codex; `owner_approval` states that Raina-ya delegated approval to Codex on 2026-12-01. This records the actual authorization rather than impersonating an owner signature.

## 2026-11-30 (late) — "move on": F4 case study executed under the recommended reframing (provisional)

**Reading of the owner's "move on":** continue with the reviewer's recommended reframing (backend timestamps understate benchmark freshness; consequences for published age definitions) as a reversible working assumption. The kill-gate condition 2 decision, the Gate A option, and HF-dataset use remain owner decisions and were not taken.

**Done:**

- `data/external/vishwakarma2026_selection_layouts.json`: timestamps and layouts only, CC BY 4.0, attributed, with source hashes.
- `src/quantum_calibration_staleness/age_definition_case_study.py` and `scripts/run_published_age_definition_case_study.py`: value-free, development only.
- 6 new tests (46/46 unittest and pytest on Linux).
- Output `data/summaries/case_study_published_age_definition.json` (reproduction IDENTICAL); write-up in `docs/case_study_published_age_definition.md`.

**Finding (exploratory):** where weekly retrievals identify the age exactly (primary/fez, refresh/fez, refresh/marrakesh, and gate errors on primary/kingston), the selected components' benchmark evidence was older than the backend-level calibration age the study's code reports. Example: primary/fez backend age 0.75 h versus 10.8 h median component age; one component about 8 days old. Primary/marrakesh and refresh/kingston are mostly bounded and inconclusive. More than 24 h of excess is rare (0–4%) but present.

**Implication:** F4 now has concrete, reproducible support at the level of age definitions. It does not bear on the study's refresh conclusions.

No commit, push, blind access, or freeze-record change.

## 2026-12-01 — owner: "start, don't ask, keep going"; execution under the delegated 2026-12-01 decision

The owner instructed the reviewer to proceed without asking. The reviewer first wrote provisional readings of D1–D4, then found the earlier delegated owner decision of 2026-12-01 ("continue as a short technical/data note") already in the log. That decision governs. The readings were corrected to match it:

- **D1:** short technical/data note scope (F3 + F4). Full-paper scope only under the upgrade rule (reproducible incremental H1 signal in both blind windows under the frozen analysis). H1 analysis code is therefore implemented before freeze. H2 stays exploratory.
- **D2 / release policy:** no raw IBM payloads and no individual vendor-reported component values in public files. The three individual values of the `cz:82,83` event were removed from `development_baselines.json`, its generator, and `data_feasibility_log.md`. **They remain in git history (commit `e628e22`, already pushed).** Purging history needs a rewrite and force push and is left to the owner.
- **Third-party data are linked, not republished:** `data/external/vishwakarma2026_selection_layouts.json` (committed in `e628e22`) is removed from version control and replaced by `scripts/fetch_vishwakarma_layouts.py`, which re-extracts it from the study's repository at the pinned commit `30d6ac6`. The local file stays (git-ignored) so results reproduce.
- **D3 / HF dataset:** per the delegated decision, nothing from it is inspected before freeze; after freeze it is used only as a pre-specified timestamp replication. The planned pre-freeze HF densification of F4 was dropped.
- **D4:** forward window = 8 weekly snapshots after freeze (reviewer reading; owner may change before freeze).

Housekeeping: added `LICENSE` (MIT), `LICENSE-docs.md` (CC BY 4.0 with exceptions), and `CITATION.cff`. The README had promised these before public release, but the repository was already public.

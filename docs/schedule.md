# Research schedule and gates

Evidence gates decide progress; the owner's time budget decides pace. The original stale-ranking idea was narrowed after a direct prior-art collision (Vishwakarma 2026); the working direction is provisional (see `docs/decision_log.md`).

## Owner time budget and rhythm (from the owner schedule of 2026-11-30; not superseded)

- 5–8 hours per week; target MVP within 6–10 weeks, alongside graduate-exam preparation and a new job.
- Weekly split: 2–3 h literature/feature matrix; 2–3 h data/analysis/derivation; 1 h owner hand derivation or code review; 1 h writing and claim ledger; at most 1 h repo upkeep.
- One main milestone per week. Commits follow explainable research increments, never a commit-count target.
- Remote GitHub creation, push, OSF freeze, and submission are owner decisions.

Calendar note: on 2026-11-30 an agent session completed work spanning the owner plan's Weeks 0–2 plus parts of 4–5 in one day. Pace from here returns to the weekly rhythm; the owner hand-derivation and review items below are the binding constraint, not agent throughput.

## Phase 0 — literature and feasibility

- [x] Collect 100–200 deduplicated discovery records.
- [x] Abstract-screen all records with available abstracts.
- [x] Read nine close papers at relevant-section or full-text level.
- [x] Verify historical backend-property access without QPU use.
- [x] Detect direct collision with ranking, regret, refresh, and abstention.
- [x] Complete focused search rounds 2–3 on per-property timestamps, partial identification, and robust ranking.
- [x] Reach two consecutive citation-chase rounds that do not change the candidate-gap classification; repeat a lightweight check immediately before freeze.
- [x] Resolve historical API timestamp semantics (`requested_at` is the cutoff passed to the API; see `data_feasibility_log.md`).
- [x] Close redistribution risk operationally: raw historical backend-property JSON will not be published; release only code, value-free contracts/manifests, and aggregate summaries.
- [x] Direction confirmed: route (b) at short technical/data-note scope; no new selector.

**Exit:** a stable gap statement, not merely an interesting dataset.

## Phase 1 — timestamp data audit

- [x] Preserve and hash 35 weekly `ibm_marrakesh` snapshots locally.
- [x] Normalize per-property timestamps separately from backend update time.
- [x] Produce a compact anomaly audit without interpreting metadata as physical truth.
- [x] Repeat on at least two additional accessible backends.
- [x] Separate duplicate snapshots, reused measurements, schema regimes, and calibration-versus-benchmark time semantics.

**Exit:** comparable timestamp panels and a documented data-generating boundary.

## Phase 2 — estimand and theory

- [x] Draft the non-identifiability proof for measurement noise versus latent drift without replicates or structural bounds.
- [x] Define component-age uncertainty sets and robust winner/candidate-set rules.
- [x] Prove sharpness for rectangular scalar intervals and nonnegative weighted sums.
- [x] Write an owner-readable derivation independent of software.
- [x] Independent derivation completed under delegated authority (`docs/independent_verification_2026-12-01.md`): F3 algebra, sign cases, F4 exact/bounded identification, counterexample, and claim boundaries. Recorded as a Codex reviewer check, not a handwritten owner exercise.

**Exit:** one theorem that can be explained on a whiteboard and one falsifiable empirical prediction.

## Phase 3 — retrospective study

- [x] Implement fail-closed split access (development only by default) with tests.
- [x] Replace the e = 0 sensitivity grid with an (e, d) grid; record that singleton certification vanishes once e > 0.
- [x] Make tests self-contained (`python -m unittest discover`, `python -m pytest`, no PYTHONPATH).
- [x] Enforce freeze in code: HEAD, frozen-file SHA-256, clean tree, external-record commit (owner attests the external service).
- [x] Demote H1 to a stratified predictive association; withdraw the H2 rule (0/126 interventions) and the unjustified margin.
- [x] Owner chose route (b): timestamp integrity audit + snapshot-level staleness diagnostic; H1 secondary; H2 exploratory without thresholds.
- [x] Fix freeze hashing to git-blob bytes; add `scripts/make_freeze_record.py`; CRLF regression test.
- [x] Owner re-ran `python -m unittest discover` and `python -m pytest` on Windows; both passed (40/40 after the schema-regime additions).
- [x] Implement the audit tables and per-snapshot staleness diagnostic (`scripts/build_safe_timestamp_projection.py`, `scripts/run_timestamp_integrity_audit.py`); development run done; 37/37 tests on Linux.
- [x] Owner re-ran the audit tests on Windows (37/37 under both runners; git diff --check clean).
- [x] Owner reproduced the real-data audit on Windows: comparison IDENTICAL ignoring `generated_at`; projection SHA-256 `214f515b1d62328d5b2d4ac1f3c461c1586b98ed27d26f79618396204fe2c5c5`.
- [x] Schema regimes: keep three named definitions (owner decision). Main text: analysis_eligibility; appendix: full_telemetry; coarse: metric_vocabulary. Earlier note: Metric names only: three synchronized regimes (earlier audit). Entity type × gate × metric (this audit): 4/4/3 regimes for fez/kingston/marrakesh. The extra regimes come from a transient `xslow` gate (two May snapshots on fez and kingston) and from `measure_2` appearing earlier on kingston (2026-06-15) than on fez and marrakesh (2026-08-10).
- [x] Feature-matrix collision check (Xu & Szefer, Deng, Vishwakarma + Ravi, Dasgupta & Humble, HF calibration-drift dataset, informal drafts, IBM docs): `docs/collision_check_route_b.md`.
- [x] Backcast schema compatibility from docs and development data only: `docs/backcast_schema_compatibility.md`.
- [x] Data-terms search memo (not legal advice): `docs/data_terms_memo.md`.
- [x] F4 case study (published age definition vs component benchmark age; development metadata): `docs/case_study_published_age_definition.md`.
- [x] Kill-gate condition 2: continue at short technical/data-note scope on F3+F4; full-paper upgrade requires frozen H1 replication in both blind windows.
- [x] Gate A policy: do not redistribute raw IBM payloads; release code, value-free schemas/manifests, and aggregate summaries.
- [x] HF policy: do not inspect overlapping backcast timestamps or values before freeze; after freeze, timestamps may be used for a pre-specified external replication.
- [ ] Freeze protocol externally (`docs/freeze_record.json` from the template + OSF timestamp); designate `backcast_blind` and `forward_blind`.
- [ ] After freeze: value-blind schema probe, then the analysis download with matching payload hashes.
- [ ] On each blind window: audit + diagnostic (primary), H1 incremental-signal analysis (secondary), H2 R1–R3 with intervention rate and intervals (exploratory); apply the kill gate.
- [ ] Report sensitivity over (e, d); never tune on blind windows.

**Exit:** reproducible results that remain useful if the proposed method loses.

## Phase 4 — external check and writing

- [x] Archived hardware transport check excluded from the short-note MVP: it would introduce application-level outcomes outside the frozen metadata estimand and cannot identify an age effect.
- [x] Draft the short technical note with analytic and metadata-derived evidence labeled separately (`paper/main.tex`); no simulated or hardware-derived result is claimed.
- [x] Verify bibliography entries and source passages currently used in the three-page draft; implementation-level F4 wording is separated from article-level claims.
- [ ] Freeze protocol externally before any confirmatory holdout or new hardware run.

**Exit:** submission-ready manuscript and reproducibility package. No push or public release without explicit authorization.

## Progress 2026-12-01 (short-note scope; delegated decision)

- [x] Release cleanup: individual vendor values removed from public files (still in git history of `e628e22`; purge is an owner decision); third-party extract replaced by `scripts/fetch_vishwakarma_layouts.py`; LICENSE, LICENSE-docs, CITATION.cff added.
- [x] Protocol: F3/F4 estimands, unit-eligibility rule, 8-week forward window, post-freeze HF timestamp replication pre-specified.
- [x] F3 tables with block-bootstrap intervals (`scripts/run_f3_tables.py`; development, exploratory).
- [x] H1/H2 analysis code + development dry run (`scripts/run_h1_h2_analysis.py`; NOT a result).
- [x] Gate B: two citation-chase rounds without classification change (repeat check right before freeze).
- [x] Note draft `paper/main.tex` (3 pages; development numbers labeled exploratory).
- [x] Obtain and read the official 16-page open-access Vishwakarma (2026) PDF; record DOI, source boundary, relevant passages, and SHA-256 in the reading note.
- [x] F3/F4 definition check completed independently by Codex under explicit delegated authority; see `docs/independent_verification_2026-12-01.md`.
- [x] Preserve published history: the removed values are non-secret vendor observations, so the repository records the incident rather than rewriting history and force-pushing.
- [x] Windows verification: 58/58 under unittest and pytest; F3 reproduced exactly; H1/H2 reproduced within explicit cross-runtime floating-point tolerances.
- [ ] Commit and push the current pre-freeze verification increment.
- [ ] Freeze: commit → `make_freeze_record.py --grant backcast_blind --grant forward_blind ...` → OSF → attest.
- [x] Prepare the exact OSF title, description, release boundary, file list, and delegated-attestation wording (`docs/osf_registration_packet.md`).
- [ ] After freeze: value-blind backcast probe → analysis download → F3/H1/H2 on backcast; forward collection weekly for 8 weeks; HF timestamp replication.

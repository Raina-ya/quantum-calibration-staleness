# Research schedule and gates

This schedule replaces calendar promises with evidence gates. The original stale-ranking idea was narrowed after a direct prior-art collision.

## Phase 0 — literature and feasibility

- [x] Collect 100–200 deduplicated discovery records.
- [x] Abstract-screen all records with available abstracts.
- [x] Read nine close papers at relevant-section or full-text level.
- [x] Verify historical backend-property access without QPU use.
- [x] Detect direct collision with ranking, regret, refresh, and abstention.
- [x] Complete two stable focused search rounds on per-property timestamps, partial identification, and robust ranking.
- [ ] Resolve redistribution terms and historical API timestamp semantics.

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
- [x] Write an owner-readable derivation independent of software; owner review remains required before freeze.

**Exit:** one theorem that can be explained on a whiteboard and one falsifiable empirical prediction.

## Phase 3 — retrospective study

- [ ] Freeze chronological development, validation, and holdout periods.
- [ ] Compare backend-time, component-time, latest-value, historical-window, shrinkage, top-k, and robust-abstention baselines.
- [ ] Report rank changes, candidate-set size, abstention, and future-reported regret.
- [ ] Run sensitivity analyses over drift/error bounds; do not tune on holdout.

**Exit:** reproducible results that remain useful if the proposed method loses.

## Phase 4 — external check and writing

- [ ] Decide whether archived hardware data provide a valid exploratory transport check.
- [ ] Draft the paper with analytic, simulated, metadata-derived, and hardware-derived results labeled separately.
- [ ] Verify bibliography entries and source passages used for claims.
- [ ] Freeze protocol externally before any confirmatory holdout or new hardware run.

**Exit:** submission-ready manuscript and reproducibility package. No push or public release without explicit authorization.

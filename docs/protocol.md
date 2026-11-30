# Phase 0 protocol

## Primary question

When a vendor calibration snapshot mixes component measurements taken at different times, what can public history alone establish about the robustness of qubit, coupler, or layout selection?

## Directly identifiable estimands

1. Within-snapshot distribution of per-property evidence age.
2. Difference between backend-level age and component-level age for a selection.
3. Rank and winner sensitivity to age-aware uncertainty sets.
4. Size and coverage of robust candidate sets under stated drift/error bounds.
5. Abstention rate when no candidate is a robust winner.

## Non-claims

- Reported calibration metrics are not latent device truth.
- Future reported regret is not application-level regret.
- Regression to the mean is not automatically attributed to winner's curse.
- Public snapshots without replicates do not identify measurement noise separately from latent drift.
- A backend-level update timestamp is not assumed to be the measurement time of every component property.
- A bibliographic record is not evidence that a paper has been read.

## Literature evidence levels

- `metadata`: title and bibliographic fields only.
- `abstract`: abstract read and screened.
- `relevant_sections`: methods/results relevant to this project read.
- `full_text`: complete paper read.
- `verified_claim`: cited claim checked against the source passage.

## Literature gate

The gate passes only after:

1. 100–200 deduplicated candidates are collected across all search families.
2. Every candidate has at least title/abstract screening where an abstract is available.
3. The closest 8–12 works receive backward/forward citation chasing.
4. Close prior art is read at relevant-section or full-text level.
5. Two consecutive search rounds add no paper that changes the candidate-gap classification.

## Data gate

The gate passes only if at least one accessible backend provides sufficiently many distinct, comparable historical snapshots and the applicable data terms permit the planned analysis. Snapshot time, property measurement time, schema changes, duplicate snapshots, and missingness must be recorded separately.

## Pivot rules

- Insufficient historical data: use a documented public dataset or narrow the project to selection-bias theory/simulation.
- Incomparable metric regimes: analyze regimes separately.
- Prior art already covers temporal ranking, refresh, regret, and abstention: study asynchronous component timestamps and partially identified selection risk instead.
- No stable estimand by the analysis midpoint: release a data note rather than expanding the framework.

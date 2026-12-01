# Phase 0 protocol

## Primary question

Route (b), provisional (`docs/decision_log.md`): how far does the backend-level timestamp of an IBM backend-properties snapshot misrepresent the benchmark freshness of the components a user relies on? The contribution is a reproducible timestamp integrity audit and a snapshot-level staleness diagnostic. Full specification: `docs/protocol_freeze_candidate.md`.

## Directly identifiable estimands

1. Three-time decomposition: request, control-calibration, and per-property measurement times.
2. Benchmark age versus backend age, and the share of components where backend age understates benchmark age by more than 24 h or 7 days.
3. Measurement reuse across snapshots, within-snapshot age spread, and straggler share.
4. Snapshot-level staleness diagnostic and expiry status.
5. Secondary (H1): incremental predictive association of benchmark age beyond backend age; no causal claim.
6. Exploratory (H2): intervention rate and effect intervals of pre-specified freshness rules.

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

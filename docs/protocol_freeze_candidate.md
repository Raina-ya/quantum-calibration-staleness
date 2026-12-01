# Protocol freeze candidate

Status: **committed candidate only; not externally frozen or registered**. Direction: route (b), approved at short technical/data-note scope on 2026-12-01. This file remains editable until the external freeze record is created. One named coupler's later-partition values were accidentally displayed; the current validation and holdout are exploratory only.

## Research question and contribution

IBM backend-property snapshots carry three different times: the request (decision) time, the backend control-calibration time (`last_update_date`), and each property's benchmark measurement time. How far does the backend-level timestamp misrepresent the actual benchmark freshness of the components a user relies on, and can a reproducible audit with a snapshot-level staleness diagnostic expose that?

This is not a freshness-aware selector paper.

- **Primary short-note contribution (descriptive):** quantify how much backend-level timestamps understate the age of decision-relevant benchmark evidence, and trace the consequence for published calibration-age definitions. The timestamp audit is the method; the staleness / expiry diagnostic is a reporting interface, not a novelty claim.
- **Secondary (H1):** a predictive analysis of whether snapshot-level benchmark age carries risk signal beyond the backend timestamp. No causal claim.
- **Exploratory (H2):** pre-specified freshness rules reported with intervention rate and full effect intervals. No success criterion, no confirmatory benefit claim.
- **Coupler-level mixed age:** reported as a small effect involving a few stragglers, not as a main mechanism.
- Ranking persistence and top-k retention are descriptive context, not claimed as novel given Vishwakarma (2026).

## Primary: timestamp integrity audit (timestamps, schema, and availability only)

Computed per backend and per snapshot, for all partitions. The audit reads timestamps, schema fields, and availability states. It does not compare metric values across time, so it is not an outcome analysis.

1. **Three-time decomposition:** benchmark age (`requested_at − measured_at`) versus backend age (`requested_at − last_update_date`) per metric family; distribution of `last_update_date − measured_at`.
2. **Misrepresentation:** share of decision-relevant components (cz/rzz gate error, readout error) whose benchmark age exceeds the backend age by more than 24 h and by more than 7 days; quantiles of the excess.
3. **Reuse and stragglers:** number of retrieved snapshots in which each measurement event reappears; within-snapshot age IQR (share exactly 0, ≤ 1 min, ≤ 1 h); straggler share (age > snapshot median + 24 h); maximum component age.
4. **Integrity states:** cutoff-order violations, unavailable sentinels, directional-record consistency, duplicate or orphan snapshots.
5. **Schema regimes, three named definitions (all reported):**
   - `analysis_eligibility_regime`: presence pattern of the pre-specified core fields (cz/rzz gate_error, T1, T2, readout_error). The main text uses this to answer "are the data comparable across backends and time?". It is unaffected by unrelated fields (`xslow`, `measure_2`, `threshold`).
   - `full_telemetry_schema_regime`: full entity type × gate × metric signature. This is the primary data-integrity view, reported in the audit/appendix. A regime is a signature and can recur after a transient field disappears.
   - `metric_vocabulary_regime`: metric names only. This is a coarse historical comparison with the earlier audit and is never called a complete schema regime.

## Primary: snapshot-level staleness / expiry diagnostic

For each snapshot and metric family, the diagnostic reports:

- median benchmark age of decision-relevant components;
- straggler share;
- maximum age;
- an expiry status: `fresh` (median age ≤ 24 h), `aging` (24–72 h), `stale` (> 72 h), plus `contains_week_old_components` when any decision-relevant component is older than 7 days.

The 72 h boundary is the development p90 of coupler evidence ages (72.00498 h, identical for directional rows and canonical couplers; ages only). The 24 h and 7-day boundaries are conventional reporting labels. These are descriptive flags, not decision rules or validated risk thresholds.

## Primary estimands of the note: F3 and F4

### F3 — understatement of benchmark age by the backend timestamp

- **Unit:** one canonical component appearance per retrieved snapshot (two-qubit couplers undirected), available and without a cutoff-order violation.
- **Families:** `cz` gate_error, `rzz` gate_error, readout_error, T1, T2; reported per backend.
- **Quantity:** understatement `u = last_update_date − measured_at` (equivalently benchmark age − backend age).
- **Estimands:** median `u`; shares of appearances with `u > 24 h`, `u > 72 h`, `u > 168 h`.
- **Uncertainty:** 95% percentile intervals from a circular block bootstrap over each backend's weekly snapshots (4-week blocks, 2000 replicates, seed 20261130). Snapshots are resampled whole, keeping within-snapshot dependence.
- **Evidence:**
  - development is exploratory;
  - `backcast_blind` and `forward_blind` are the confirmatory windows, each reported separately and never pooled with development;
  - agreement is described, and disagreement is not resolved post hoc.
- **Script:** `scripts/run_f3_tables.py` (value-free projection only).

### F4 — consequence for a published calibration-age definition

- Exploratory case study on Vishwakarma (2026) layouts (`docs/case_study_published_age_definition.md`). The study's selection dates lie in our development period, so no confirmatory claim is made from our own weekly data.
- **Pre-specified post-freeze external replication:** using the third-party Hugging Face dataset's timestamp fields only (`calibrated_time`, `snapshot_update_time`), which are 30-minute snapshots:
  - recompute the F4 table, turning bounded cases exact where its timestamps allow;
  - recompute the F3 shares for the same backends and families over the dataset's full date range.

  Its values are not used. Nothing from it is inspected before freeze.

## Secondary: H1 — incremental predictive signal, no causal claim

Unit: one latest-value decision per backend × gate × weekly cutoff. In development, couplers within a snapshot are measured almost simultaneously (within-snapshot age IQR ≤ 1 h in every snapshot, typically seconds; about 1.4–3.6% stragglers), so the selected coupler's benchmark age mostly carries snapshot-level staleness.

Outcome views, always reported together:

1. raw absolute change of the selected coupler at its next new measurement;
2. the measurement-to-measurement interval for that change;
3. change per hour (1 ÷ 2), as a sensitivity view;
4. next-snapshot reported regret.

Statistics, within backend × gate strata, combined as a stratum-size-weighted mean:

- Spearman correlation of benchmark age with outcomes (1) and (4);
- the same for backend age;
- partial Spearman of benchmark age with (1) and (4), controlling for backend age; for (1), also controlling for the interval (2).

Intervals use a backend-week circular block bootstrap with 4-week blocks. "Incremental predictive value" means the partial association of benchmark age, controlling for backend age, has a 95% interval that excludes zero. An association with raw change that disappears once the interval is controlled is reported as consistent with exposure time, not as a freshness effect.

## Exploratory: H2 — pre-specified freshness rules, no success criterion

The rules are fixed now from mechanism and development ages/values only. No next-snapshot outcome was used, and no rule will be added after blind data are read:

| Rule | Development decisions changed |
|---|---:|
| R1: exclude stragglers (age > snapshot median + 24 h) | 3/126 |
| R2: rolling-4 mean when snapshot median age > 72 h, else latest | 5/126 |
| R3: defer (no commitment) when snapshot median age > 72 h | 12/126 |

For each rule and blind window, report:

- intervention count and rate, before outcomes;
- paired differences from latest value in mean, p95, and CVaR95 next-snapshot reported regret (for R3: regret among committed decisions, plus the deferral rate), each with a backend-week block-bootstrap 95% interval.

There is no event-count threshold, no non-inferiority margin, and no binary success label. When an interval includes zero, the result is written as "direction not determined (underpowered at this sample size)", together with the interval. With about 130 decisions per window, a CVaR95 tail contains only about 7 events, and this is stated alongside the tail results.

Withdrawn earlier specifications (kept for the record): skip couplers older than 72 h (0/126 interventions); 1 × 10⁻⁴ mean-regret margin (unjustified); "fewer than 20 interventions = non-informative" (arbitrary).

## Kill gate

Stop the project, and do not design a further selector, if both conditions hold:

1. In **both** the backcast and forward windows, benchmark age shows no incremental predictive value (every H1 partial-association interval controlling for backend age includes zero).
2. The collision review does not support even the narrow F3 + F4 short-note contribution relative to Xu and Szefer (2023), Deng et al. (2025), Vishwakarma (2026), and other close prior art.

The 2026-12-01 collision decision passes condition 2 only at short-note scope. If (1) holds, the result is reported as a descriptive data note with a bounded null for incremental signal. Full-paper scope requires H1 to replicate in both blind windows under the frozen analysis.

## Evidence and claim boundary

- The target at each decision time is the vendor-reported `cz` or `rzz` gate error for an undirected physical coupler.
- Future reported regret uses the next available decision snapshot. It is not latent physical error or application-level regret.
- Development change rates define sensitivity scales; they are not estimated drift bounds and do not give frequentist coverage.
- The analytic non-identifiability result explains why public unreplicated point histories cannot separate benchmark noise from latent drift.
- A unique robust winner is conditional on the stated rectangular uncertainty set. If no unique winner exists, the procedure returns a candidate set and abstains from a singleton claim.

## Fixed data handling

1. `requested_at` in the retrieval manifest is the decision cutoff.
2. Each property `date` is its measurement time; backend `last_update_date` remains separate metadata.
3. Negative evidence ages are cutoff-order violations and are excluded with counts reported.
4. Gate error at least one denotes unavailable hardware and is not treated as a continuous observation.
5. Equal directional `cz`/`rzz` records are one undirected coupler. The older of their measurement times is used. Unequal directional values cause a hard failure.
6. Repeated appearances of the same property event across retrieved snapshots are not counted as independent measurements.
7. **Unit eligibility (pre-specified for blind windows):** a snapshot is analysis-eligible for a family only if that family is present and its unit equals the development unit:
   - `us` for T1 and T2;
   - empty for readout_error and for cz/rzz gate_error.

   Only the unit field is read for this check, before any outcome. Ineligible snapshots are counted and excluded for that family.
8. **Analysis eligibility regime:** blind-window snapshots lacking any core field are excluded from analyses that need that field. The exclusion is fixed from schema alone.

## Partitions

The current 35 weekly decision snapshots per backend are ordered chronologically as first 21 development, next 7 validation, final 7 holdout. A documented diagnostic error exposed one coupler's later values, so validation and holdout are exploratory only.

Confirmatory evidence comes from two blind windows read only through the fail-closed reader after an external freeze record exists:

1. `backcast_blind`: weekly requests for 2025-11-03 to 2026-03-30 (not retrieved by this project as of 2026-11-30). No access before freeze; schema compatibility is judged pre-freeze from IBM documentation and development snapshots only. The post-freeze value-blind schema probe runs first, then the analysis download, whose payload hashes must match the probe.
2. `forward_blind`: 8 weekly requests after the freeze date, at the same weekday and clock time as the panel (Monday 07:33:42 UTC), collected with the retrieval script and manifest.

## Supporting analyses

- Sensitivity uses half-width `e + d × age`. `e` ∈ {0, half the development median absolute reported change, half the development p90}; `d` ∈ {0, development median, p90, p99 absolute reported change per hour}. These are sensitivity intervals, not confidence intervals. Results always include e > 0 cells: with e = 0, unique-winner rate is 33.3% at d = median, but 0% once e is at the median anchor.
- Descriptive: ranking persistence and top-k retention by snapshot staleness status.
- Secondary: selection optimism; age-penalized selector change rate; robust candidate-set size.
- Established baselines (rolling-4 mean, all-history mean, rolling-4 plus one SD) are reported against latest value; development comparisons did not distinguish them under a four-week block bootstrap.

## Freeze checklist for the next commit day

- run both test commands from the repository root with no PYTHONPATH: `python -m unittest discover` and `python -m pytest`; both must pass on the owner's Windows machine;
- run the data audits; verify the 160-record library and 13 reading notes;
- record the contamination incident; never describe the current later partitions as untouched;
- judge backcast schema compatibility from IBM documentation and development snapshots only (no backcast access before freeze);
- commit the freeze candidate without generated outcome files;
- run `python scripts/make_freeze_record.py --grant backcast_blind ...` (git-blob SHA-256); fill attestation fields only after the external record shows the commit;
- copy the generated record verbatim into the external registration;
- confirm `read_panel_rows` is the only outcome path for blind splits;
- `scripts/run_f3_tables.py`, `scripts/run_h1_h2_analysis.py`, and `scripts/fetch_vishwakarma_layouts.py` are committed and listed among the frozen files.

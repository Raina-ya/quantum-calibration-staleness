# Analysis plan v0

Status: development draft. No confirmatory holdout has been run or frozen externally. A local diagnostic accidentally displayed one coupler's later-partition values; the current validation/holdout partitions are therefore exploratory only, and confirmation uses a backcast window not retrieved by this project as of 2026-11-30 and a forward-collected window (see Blind windows).

## Unit and time axes

- A **retrieval snapshot** is the backend-properties object returned for a requested historical date; the manifest's `requested_at` is its decision cutoff.
- A **property event** is identified by backend, entity, metric, and property measurement time.
- A **decision time** is the retrieval snapshot time at which a selector would act.
- Component evidence age is decision time minus property measurement time. Backend `last_update_date` is preserved as a separate control-calibration timestamp and is not substituted for decision time.

The same property event may legitimately appear in several retrieval snapshots. It is one measurement reused at multiple decision times, not independent repeated data.

## Chronological partitions

The 35 weekly decision snapshots per backend are ordered by snapshot time and partitioned without shuffling:

- development: first 21 snapshots (60%);
- validation: next 7 snapshots (20%);
- holdout: final 7 snapshots (20%).

Boundaries are rank-based per backend so all three devices contribute equally despite small differences in returned timestamps. These partitions remain useful for exploratory bookkeeping but are no longer fully blind; see `docs/decision_log.md`. No further later-partition outcome analysis is authorized before owner review. All outcome readers go through `quantum_calibration_staleness.read_panel_rows`, which returns development rows only unless an external freeze record grants a later split.

## Blind windows

- `backcast_blind`: weekly snapshots requested for 2025-11-03 to 2026-03-30, not retrieved by this project as of 2026-11-30. Nothing touches them before freeze. Schema compatibility is judged pre-freeze only from IBM documentation and the development snapshots. After freeze, `scripts/probe_backcast_schema.py` (value-blind: the API returns full payloads, the script persists no values) records schema, regime, and timestamp coverage; it refuses to run without a verified freeze record.
- `forward_blind`: weekly snapshots collected after external freeze.

Both are read only after the freeze record exists. H1 and H2 (decision log) are evaluated on each window separately; agreement across windows is reported, disagreement is not resolved post hoc.

## Sampling-cadence caveat

Weekly retrieval shows at most one gate-error measurement per coupler per week, so the development median interval between observed measurements (about 169 h) reflects the retrieval cadence, not the vendor benchmark cadence; median evidence age at the cutoff (6–8 h) suggests most components are re-measured far more often. Change-per-hour anchors computed over observed intervals can therefore understate per-hour drift by up to the ratio of retrieval to benchmark cadence. This is one more reason the `d` grid is a sensitivity anchor, not a bound.

## Initial scope

Primary component metrics are two-qubit `cz`/`rzz` `gate_error` and per-qubit `readout_error`. Other operation classes are not pooled into the same change distribution. T1/T2 enter only a separately defined coherence-aware score because larger is better and naive addition to error losses is invalid. Schema-only metrics and thresholds are not outcomes. Error values marking an unavailable component are modeled as availability states, not silently removed as outliers.

CZ/RZZ selection candidates are undirected physical couplers. Development data contain two directional records per coupler with equal values; when their measurement timestamps differ by microseconds, the older timestamp is used conservatively. Any directional value disagreement is a hard data error rather than an averaging opportunity.

## Baselines

1. latest reported value, ignoring component age;
2. latest value plus a common backend-level age penalty;
3. per-component age penalty;
4. rolling historical mean;
5. shrinkage toward the backend-wide metric mean;
6. top-k candidate set;
7. interval-robust candidate set with abstention when no unique winner exists;
8. exploratory freshness rules R1–R3 (see `protocol_freeze_candidate.md`); the earlier per-coupler 72 h skip rule was withdrawn after 0/126 development interventions.

## Outcomes and reporting

- change in selected candidate caused solely by component-level timestamps;
- future-reported regret at the next new property event;
- top-k retention;
- robust candidate-set size and unique-winner rate;
- sensitivity to benchmark-error and drift bounds, always with e > 0 included in the grid (e = 0 alone makes fresh evidence look certain).

Future reported values remain vendor benchmark estimates, not latent truth or application performance.

## Leakage controls

- Fit bounds and shrinkage only on development property events.
- Select model family and sensitivity grid before validation comparison.
- Use validation to choose at most one primary rule.
- Do not inspect holdout outcome tables before an external protocol freeze.
- Hash the final split manifest and analysis configuration before the one-time holdout run.

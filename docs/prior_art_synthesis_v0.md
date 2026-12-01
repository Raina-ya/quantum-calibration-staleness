# Prior-art synthesis v0

Status: provisional after three discovery rounds and 13 close-paper readings. This is not a novelty claim.

## What is already established

1. IBM calibration metrics vary spatially and temporally over weeks to months.
2. Calibration-aware allocation, routing, remapping, and device selection can improve modeled reliability or hardware fidelity.
3. The latest calibration snapshot can be misleading by execution time.
4. Historical averages or windows can sometimes be more robust than the latest snapshot.
5. Public calibration history contains duplicate records, abrupt changes, missing causal context, and measurement regimes that should not be interpreted as latent truth.
6. Reported calibration scores can disagree with application performance.
7. Top-k physical mappings and ensembles have already been proposed because the apparent best mapping can fail at runtime.
8. Learning-to-rank methods already optimize application-derived layout rankings directly.
9. Winner's curse has already been demonstrated in hardware VQE using independent later remeasurement.
10. Long-term calibration studies already use autocorrelation, clustering, and hardware validation to identify stable/noisy qubits.
11. A 2026 three-processor QAOA study already combines calibration-aware ranking, hardware selection regret, temporal repeats, refresh, top alternatives, and abstention.
12. Noisy-ranking work already represents ambiguous comparisons as partial orders or tied performance classes rather than forcing a total order.
13. Robust quantum-characterization methods can use posterior sampling, tempered likelihoods, subsampling, and adaptive experimental design when shot-level likelihoods and controls are available.
14. Calibration telemetry has been studied as an integrity surface: natural variation can hide manipulated values from simple point thresholds.
15. Calibration-conditioned decoders already separate a slow hardware-embedding path from a folded low-latency inference path and test transfer to later snapshots.

## Superseded candidate gap

The earlier proposed combination of age-indexed selection, regret, refresh, and abstention is no longer treated as a gap. Vishwakarma (2026) covers most of it prospectively on hardware.

- rank persistence and top-k retention versus evidence age;
- future reported regret of the selected qubit/edge/layout;
- explicit correction for select-the-best optimism;
- chronological development/validation/holdout separation;
- shrinkage or uncertainty-aware selection compared with naive latest-value selection;
- an abstention/expiry output when stale evidence cannot support a robust winner.

## Revised candidate gap

IBM backend-property snapshots expose a backend-level update time while individual qubit and gate properties carry their own measurement times. Existing calibration-aware ranking work inspected here treats the snapshot as having one time. The revised question is whether this hidden mixture of evidence ages changes decisions, and whether one can certify a winner or candidate set under explicit bounds when public snapshots do not identify measurement noise separately from drift.

This remains a candidate gap until a focused timestamp/partial-identification search and two stable citation-chase rounds are complete.

## Important narrowing

The primary outcome must initially be **future reported metric**, not application fidelity. Hardware-derived application results may later be an exploratory external check. This makes the main study reproducible without QPU time but also limits its claim.

## Techniques learned from prior art

- Matched-in-job comparison reduces hardware-time confounding.
- Rolling histories and variability penalties are essential baselines.
- Topology-aware selection must be distinguished from scalar component ranking.
- Duplicate snapshots and regime changes are data-quality states, not ordinary observations.
- Simulator success can be circular when the same snapshot constructs both the model and the compiler score.
- Simple non-noise-aware compilation remains a necessary baseline.
- Independent winner remeasurement should include a same-future-epoch comparator so common drift can be differenced.
- A top-k ensemble is an established baseline, not a proposed novelty.
- Autocorrelation and stable/noisy clustering are established descriptive baselines, not main contributions.
- Partial ranking is an established response to noisy ties; the possible contribution here is the mixed-age uncertainty construction and decision guarantee, not the graph representation itself.
- Distribution-shift monitoring can flag telemetry changes but does not identify whether a change is drift, benchmark noise, schema change, or manipulation.
- Active Bayesian characterization can resolve uncertainty that public point histories cannot; its assumptions must not be imported into retrospective vendor metadata.
- Separating slow calibration processing from a fast decision path is a useful systems pattern if this project later adds an online prototype.

## Development evidence boundary

Exploratory development comparisons do not distinguish latest-value and historical-window policies once snapshot dependence is represented by a four-week block bootstrap. A single extreme vendor-reported event makes maximum regret unstable, so p95 and CVaR95 are reported instead. These results do not authorize an abstention-only contribution. Because the original ranking/regret framing collides with Vishwakarma (2026), the provisional working direction (route b) is a timestamp integrity audit with a snapshot-level staleness diagnostic. H1 (incremental predictive signal of benchmark age beyond backend age) is secondary, and freshness rules (H2) are exploratory. Development data show that gate-error age varies mainly between snapshots, so the "hidden within-snapshot asymmetry" framing is reported as a small straggler effect. Distinctness from Xu and Szefer (2023), Deng et al. (2025), and Vishwakarma (2026) must be shown in the feature matrix (kill-gate condition 2). See `docs/decision_log.md`.

## Round-2 questions

1. Has selective inference or empirical-Bayes correction already been applied to quantum qubit/layout selection?
2. Has any paper estimated top-k persistence or future regret from public calibration histories?
3. Does Kurniawan et al.'s dataset/code permit direct replication of its historical-window result?
4. Which statistical model separates measurement noise from latent drift with only irregular vendor snapshots?
5. What guarantee is possible without replicate measurements at each timestamp?
6. Can development-derived uncertainty sets retain useful coverage without importing the rare catastrophic tail of historical smoothing?

## Route (b) collision update (2026-11-30)

A public dataset (Hugging Face `phanerozoic/qiskit-calibration-drift`, CC-BY-4.0, same Heron backends, 30-min polling since 2026-01-31) already stores per-property `calibrated_time`, snapshot `last_update_date`, per-property age, and reuse flags. IBM documentation states that the two timestamps are independent. Separating the three times is therefore not a contribution. The remaining candidate gap is narrow:

- quantifying how much the backend timestamp understates benchmark freshness for decision-relevant components;
- showing that a published calibration-aware compilation study (Vishwakarma 2026, released code) defines calibration age with the backend timestamp;
- H1 (incremental predictive signal).

On 2026-12-01 this gap passed the collision gate only at **short technical/data-note scope**. F3 (quantified understatement) and F4 (consequences for a published backend-level age definition) are the core; the audit is the method, and the staleness labels are not claimed as novel. Full-paper scope requires the frozen H1 result to replicate in both blind windows.

Details: `docs/collision_check_route_b.md`.

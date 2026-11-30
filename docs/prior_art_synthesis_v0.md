# Prior-art synthesis v0

Status: provisional after three discovery rounds and nine close-paper readings. This is not a novelty claim.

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

## Round-2 questions

1. Has selective inference or empirical-Bayes correction already been applied to quantum qubit/layout selection?
2. Has any paper estimated top-k persistence or future regret from public calibration histories?
3. Does Kurniawan et al.'s dataset/code permit direct replication of its historical-window result?
4. Which statistical model separates measurement noise from latent drift with only irregular vendor snapshots?
5. What guarantee is possible without replicate measurements at each timestamp?

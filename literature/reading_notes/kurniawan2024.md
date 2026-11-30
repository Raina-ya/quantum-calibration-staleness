# Kurniawan et al. (2024) ??On the Use of Calibration Data in Error-Aware Compilation Techniques for NISQ Devices

- DOI: `10.1109/QCE60285.2024.00048`
- Evidence level: relevant sections read from the 11-page author manuscript; bibliography and DOI cross-checked against the paper.
- Direct relevance: closest known prior art for historical calibration aggregation and calibration-aware layout/routing.

## Question and design

The paper asks whether calibration-aware compilation improves circuit fidelity and how historical calibration should be processed when real-time calibration is unavailable. It evaluates IBM Perth and Brisbane plus a simulator, comparing non-noise-aware Qiskit against TriQ/TriQ+ and Qiskit's noise-adaptive mapper.

Historical rules include the latest snapshot, all-history average, latest-or-average, rolling-window averages, and versions penalized by historical standard deviation. Real circuits are grouped in jobs to improve comparability. The paper uses several fidelity measures and benchmark circuits rich in two-qubit gates.

## Findings relevant here

- Calibration-aware compilation can improve application fidelity, but there is no universally best processing rule.
- Data closer to execution time tends to help when it reflects current conditions.
- A rolling or averaged history can prevent sharp failures when the latest vendor snapshot has become misleading.
- Circuit structure and backend size modify the benefit.
- Two-qubit gate count or circuit depth alone is insufficient to predict application fidelity.

## Clever techniques worth reusing

1. Put competing compilation rules into the same quantum job to reduce temporal confounding.
2. Compare latest, rolling, aggregate, and variability-penalized summaries under matched conditions.
3. Use a real-device/simulator contrast to expose a circular digital-twin success: a simulator generated from the same snapshot naturally favors that snapshot.
4. Preserve non-noise-aware compilation as a serious baseline.

## Limits and remaining questions

- The study optimizes application fidelity, not rank persistence, top-k retention, or future reported regret as explicit age-dependent estimands.
- It does not isolate selection optimism created by choosing the minimum among many noisy reported errors.
- The standard-deviation penalty is heuristic rather than a coverage-calibrated shrinkage or selective-inference correction.
- It reports that no processing rule is universal but does not derive an abstention or expiry rule.
- Hardware comparisons are valuable but make prospective replication costly; the reusable reported-metric question remains separable.

## Consequence for this project

The novelty claim cannot be ?istorical calibration is useful??or ?atest calibration can be stale.??The candidate contribution must be the age-indexed selection problem: quantify future reported regret and selection optimism, evaluate corrections prospectively, and state when the evidence is too stale to support selection.

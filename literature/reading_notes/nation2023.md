# Nation and Treinish (2023) ??Suppressing Quantum Circuit Errors Due to System Variability

- DOI: `10.1103/PRXQuantum.4.010327`
- Evidence level: relevant sections read from the complete 9-page paper.
- Direct relevance: calibration-scored post-routing remapping and device selection.

## Question and design

MAPOMATIC enumerates isomorphic physical layouts after routing or compilation and scores them using reported calibration data. The paper evaluates standard application circuits on IBM devices and also selects across devices.

## Findings relevant here

- Fast calibration-based remapping recovers a substantial fraction of missing fidelity on average.
- Calibration scores sometimes fail because parameters drift or the simple cost function omits relevant error mechanisms.
- Estimated fidelity does not equal hardware fidelity.
- Ties can arise when reported-score differences are smaller than device fluctuations and sampling uncertainty.

## Clever techniques worth reusing

1. Separate topology feasibility from cheap post-routing ranking.
2. Enumerate equivalent layouts, making selection multiplicity visible rather than hidden in a compiler heuristic.
3. Evaluate cross-device selection, not only within-device layout.
4. Explicitly discuss scoring degeneracy and information missing from vendor calibration.

## Limits and remaining questions

- The selected minimum score is treated as actionable without correcting its selection-induced optimism.
- No age-indexed analysis asks how long the winning layout remains the winner.
- The paper calls for better scoring information but does not supply calibrated uncertainty or an abstain option.
- Application execution validates usefulness but does not identify how much failure comes from stale reports versus model inadequacy.

## Consequence for this project

MAPOMATIC provides a natural downstream selection rule and baseline. A useful contribution would attach uncertainty and temporal validity to its reported-score ranking rather than propose another uncalibrated cost heuristic.

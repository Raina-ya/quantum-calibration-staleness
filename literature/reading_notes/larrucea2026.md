# Larrucea (2026) ??The Winner's Curse in Hardware VQE

- arXiv: `2609.27704`
- Evidence level: relevant main-text and methods sections read; preprint status retained.
- Direct relevance: quantum-hardware demonstration of finite-shot selection bias and independent remeasurement.

## Question and method

The study asks whether optimizer-selected best VQE energies retain their apparent advantage. Selected and final parameter vectors are later remeasured independently, and a paired difference removes calibration shifts common to the later epoch.

## Clever techniques

1. Preserve full optimization trajectories rather than report only the lucky minimum.
2. Independently remeasure the selected winner.
3. Remeasure selected and comparator points in the same later epoch, then difference them to remove common epoch shifts.
4. Keep circuit, layout, calibration, shot allocation, and acquisition-lag provenance.
5. Distinguish exploratory post-hoc choices from prospective evidence.

## Limits and remaining questions

- The study concerns finite-shot VQE objective selection, not selection among qubits or couplers using vendor-reported calibration estimates.
- Long source-to-remeasurement lags confound selection with parameter-dependent drift; the paired contrast removes only common shifts.
- It does not provide a prospective selection correction, shrinkage rule, or expiry policy.
- Its central lesson eliminates any claim that winner's curse is novel to this project.

## Consequence for this project

Use ?election optimism in reported hardware metrics,??not ?iscovering the winner's curse.??A future-value check must include a comparator measured in the same future snapshot, and the design should be prospective with a frozen temporal holdout.

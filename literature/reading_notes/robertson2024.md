# Robertson et al. (2024) ??Learning to Rank Quantum Circuits for Hardware-Optimized Performance Enhancement

- DOI: `10.22331/q-2024-11-27-1542`
- Evidence level: relevant sections read from the 18-page Quantum paper.
- Direct relevance: layout ranking, top-k losses, application-derived ranking targets, and context-aware scoring.

## Question and method

The paper learns a phenomenological circuit score from measured layout batches so that the score's ordering matches hardware Hellinger-fidelity ordering. It compares against random layout and MAPOMATIC-style proxy scoring. Losses include pointwise score error, correlation/rank losses, and a negative log-likelihood objective for the observed top-k layouts.

## Clever techniques

1. Optimize ranking directly instead of assuming absolute fidelity prediction is necessary.
2. Train on batches of equivalent layouts, so only the physical placement changes.
3. Use physics-informed features but learn their relative importance from hardware measurements.
4. Compare several listwise ranking losses and a top-k objective.
5. Reveal that context-dependent and coherent errors explain failures of simple calibration proxies.

## Limits and remaining questions

- The method needs a substantial measured training set and is not a zero-QPU solution.
- It learns a point ranking but does not attach temporal lifetime or selective uncertainty to the selected winner.
- Its target is application fidelity, whereas this project's first-stage target is explicitly limited to future reported metrics.
- Dataset dependence and temporal transport remain central concerns.

## Consequence for this project

Ranking itself and top-k losses are established. The candidate contribution must be staleness-aware uncertainty around a reported-metric ranking, with temporal holdout and an abstention option. Learning-to-rank is a comparison or future extension, not the default method.

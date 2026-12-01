# Ramôa, Santagati, and Wiebe 2025 reading note

**Evidence level:** relevant sections read (motivation, contributions, discussion, experimental considerations).

## Contribution

The paper compares Bayesian numerical representations for quantum characterization, including SMC, tempered likelihoods, MCMC/HMC variants, subsampling, and adaptive experimental design. It reports improved uncertainty or data efficiency for IBM Hahn echo and Ramsey calibration experiments and studies failures caused by multimodality, dimension, data ordering, and heuristics.

## Clever techniques

- Spend classical computation to reduce scarce quantum measurements.
- Replace Gaussian-assuming Liu-West resampling with MCMC moves when the posterior is multimodal.
- Temper likelihoods to traverse modes; use control-variate subsampling to reduce likelihood evaluations.
- Treat experiment ordering and adaptive design as part of the estimator rather than incidental implementation detail.

## Limits and relevance

This is active characterization with a known likelihood and experimental controls. Our public historical snapshots lack shot-level replicate data and a likelihood for benchmark error, so these methods cannot simply recover the missing uncertainty. The paper reinforces the gap: better inference is possible when the measurement experiment is controlled, while vendor point histories do not supply the information needed to identify noise versus drift.

# Stein et al. 2026 reading note

**Evidence level:** relevant sections read (architecture, experiments/results, discussion, conclusion).

## Contribution

The work conditions a low-latency repetition-code decoder on a graph embedding of hardware calibration features. Heavy calibration processing produces FiLM parameters asynchronously and outside the real-time decoding path. Experiments use more than 2.7 million IBM shots across three processors and test unseen chains and later calibration snapshots.

## Clever techniques

- Exploit separation of timescales: compute the hardware embedding slowly, then fold FiLM parameters into fast convolutional weights.
- Condition on a calibration subgraph so one model can move across physical qubit chains.
- Evaluate spatial and temporal generalization on experimental rather than simulated-only data.

## Limits and relevance

The evidence is limited to 1D repetition codes, and calibration features are used as predictive covariates rather than certified measurements. The model may infer latent correlations but does not identify which calibration fields are causally sufficient. It is adjacent prior art showing that calibration conditioning can transfer; it does not propagate per-property timestamp uncertainty into a selection certificate.

# Das and Ghosh 2025 reading note

**Evidence level:** full text read.

## Contribution

The paper studies adversarial misreporting of calibration error rates in multi-tenant allocation. Simulated attacks on Greedy and COMDAP allocations increase latency or reduce success probability. A two-week calibration history shows natural CNOT-error variation large enough to hide a 15% manipulation from simple thresholds; the authors propose distributional monitoring with KDE and KL divergence.

## Clever techniques

- Attack the reported calibration layer without changing physical hardware, cleanly separating telemetry integrity from device noise.
- Compare a local greedy allocator with a topology-aware community allocator to expose structural robustness.
- Replace point thresholds with distribution-shift monitoring over calibration cycles.

## Limits and relevance

Hardware effects are evaluated with a fake backend, and the proposed KL detector is a framework rather than a finite-sample guarantee. Its historical records are treated as a distribution without separating reused measurements, benchmark noise, schema changes, or component age. The project should include telemetry corruption as a possible cause, but must not interpret every unusual value as adversarial.

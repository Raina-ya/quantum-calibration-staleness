# Focused search round 1

Scope: per-property calibration timestamps, noisy ranking, partial rankings, winner inference, and robust selection under time-varying evidence.

## Findings

1. IBM documentation explicitly distinguishes dynamically updated device calibrations (`last_update_date`) from periodic benchmarking properties, each of which carries its own measurement timestamp. Therefore a negative backend-time minus property-time difference is semantically possible and must not be treated as an impossible timestamp.
2. Vishwakarma (2026) is a direct collision for backend-level calibration ranking, temporal repeat, refresh, regret, and abstention. Its released implementation uses a snapshot-level update time and does not propagate individual property times into the selector.
3. Partial ranking under overlapping measurement ranges is established methodology; a robust candidate set must be framed as an application of, or a quantum-specific extension to, that literature rather than a new idea by itself.
4. Winner-adjusted inference and shrinkage are established. Novelty cannot rest on correcting selection optimism alone.

## Remaining search tests

- Find a quantum compiler that propagates each property's measurement time into layout uncertainty.
- Find work proving a selection certificate with asynchronous component ages and bounded drift.
- Find an identification result separating benchmark measurement noise from device drift using vendor snapshots without within-time replicates.

Classification after this round: the asynchronous-age gap survives provisionally, while the original stale-ranking gap is rejected.

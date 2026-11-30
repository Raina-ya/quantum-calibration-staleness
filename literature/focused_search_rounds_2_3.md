# Focused search rounds 2–3

## Round 2: exact terminology

Queries combined per-property timestamps, calibration age, asynchronous calibration, noise-aware compilation, and robust ranking. The search found IBM's timestamp semantics and adjacent calibration-conditioned QEC decoding, but no primary research result that propagates each benchmark property's age into an uncertainty-aware qubit or layout selector.

The QEC decoder work is adjacent rather than gap-closing: it conditions on calibration data across days but addresses learned syndrome decoding, not robust layout selection from mixed-age properties.

## Round 3: compiler and uncertainty terminology

Queries broadened to heterogeneous calibration timestamps, freshness-aware routing, mixed-age snapshots, and interval-robust qubit allocation. Results included calibration-aware compilers, provenance systems, in-situ QEC calibration, and robust calibration estimators. None combined all of:

- individual property measurement times inside one snapshot;
- a target decision time;
- explicit drift and benchmark-error bounds;
- a certified winner or candidate set for qubit/coupler/layout selection.

## Stop decision

Two consecutive rounds after the direct-collision pivot did not change the revised classification. The asynchronous-age question passes the provisional literature stop rule. This is still not proof that no related work exists; forward citation monitoring and claim-level verification continue during writing.

# Vishwakarma 2026 reading note

**Evidence level:** full text plus released code/manifests inspected.

## Contribution

The study prospectively compares calibration-aware QAOA configuration selection on three IBM Heron processors, measures configuration-selection regret, repeats selected circuits after roughly twelve days, and runs a refreshed-selection panel. It therefore directly covers most of this repository's original combination of ranking, drift, refresh, regret, top alternatives, and abstention.

## Techniques worth retaining

- Freeze candidate pools and selectors before hardware execution.
- Run competing configurations in matched hardware jobs.
- Separate selection-time scores from execution-time outcomes.
- Preserve manifests, circuit hashes, timestamps, counts, and analysis ledgers.
- Use exact-circuit temporal repeats to avoid recompilation as a confounder.

## Limits relevant to this project

- Calibration age and execution order are confounded, so the design does not identify a causal age effect.
- The score uses public marginal summaries and omits coherent, contextual, and leakage effects.
- Scope is three IBM Heron r2 processors and shallow QAOA.
- The paper and released implementation use one backend-level `last_update_date` for a snapshot. They do not model the distinct timestamps carried by individual qubit and gate properties inside that snapshot.

## Consequence

The original project framing is not sufficiently novel. The defensible pivot is to study asynchronous evidence age inside calibration snapshots and what selection guarantees remain possible when drift and measurement noise cannot be separated from public history alone.

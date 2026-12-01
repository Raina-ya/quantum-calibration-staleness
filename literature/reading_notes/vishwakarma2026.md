# Vishwakarma 2026 reading note

**Evidence level:** complete 16-page open-access article read on 2026-12-01, plus released code and manifests inspected at pinned commit `30d6ac6`. Article DOI `10.1088/2058-9565/aeb8eb`; downloaded PDF SHA-256 `fa5626a4cbd80b5b691adca810658ff7beaeb00d8998a6952197298f69e19c68`.

## Contribution

The study prospectively compares calibration-aware QAOA configuration selection on three IBM Heron processors, measures configuration-selection regret, repeats selected circuits after roughly twelve days, and runs a refreshed-selection panel. It therefore directly covers most of this repository's original combination of ranking, drift, refresh, regret, top alternatives, and abstention.

## Techniques worth retaining

- Freeze candidate pools and selectors before hardware execution.
- Run competing configurations in matched hardware jobs.
- Separate selection-time scores from execution-time outcomes.
- Preserve manifests, circuit hashes, timestamps, counts, and analysis ledgers.
- Use exact-circuit temporal repeats to avoid recompilation as a confounder.

## Limits relevant to this project

- The article explicitly treats calibration age and queue history as operational provenance confounded with workload size and execution order (pp. 5 and 13), so the design does not identify a causal age effect.
- The score uses public marginal summaries and omits coherent, contextual, and leakage effects.
- Scope is three IBM Heron r2 processors and shallow QAOA.
- The article does not mention `last_update_date` or analyze per-property evidence ages. The released implementation defines its age variable from one snapshot-level `actual_update_datetime`, sourced from backend `last_update_date`; individual gate and qubit benchmark timestamps are not used in that age definition. This is an implementation-level F4 claim, not a criticism of the article's hardware conclusions.

## Consequence

The original ranking/refresh/regret framing is not sufficiently novel. The defensible short-note gap is narrower: quantify the difference between backend-level age and the per-property evidence age used by a decision, then show how that proxy enters the released implementation's age definition. The article's refresh and hardware-transfer conclusions remain out of scope.

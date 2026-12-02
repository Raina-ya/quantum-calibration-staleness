# Kill-gate and scope decision table, written before any forward-window data exist

Written: 2026-12-02 (Asia/Taipei), by Claude under delegated authority. At writing time no file matching
`forward_blind` exists under `data/`. This table only applies the frozen protocol
(`docs/protocol_freeze_candidate.md`, "Kill gate", lines 103-110 at `c5e9c7d`); it adds no rule.

## Inputs and their status

| Input | Frozen definition | Status |
|---|---|---|
| C1-backcast | Every H1 partial-association interval controlling for backend age includes 0 | **Holds.** benchmark-age vs regret given backend age: 0.037 [-0.127, 0.197]; benchmark-age vs raw change given backend age and interval: 0.139 [-0.011, 0.294] (`h1_h2_backcast_blind.json`) |
| C1-forward | same, forward window | pending (first cutoff 2026-12-07 07:33:42 UTC, last 2027-01-25) |
| C2 | Collision review does not support even the short F3 + F4 note | **Does not hold** (review 2026-12-01; re-checked 2026-12-02 with 41 sources, no high-risk collision: `literature_supplement/collision_check_2026-12-02.md`) |
| Upgrade rule | Full-paper scope requires H1 to replicate in **both** blind windows | Already unreachable: backcast H1 is null |

## Outcomes, fixed in advance

| Forward H1 result | Kill gate (C1 and C2) | Scope | H1 wording in the note |
|---|---|---|---|
| Both partial intervals include 0 | C1 holds, C2 does not, so **no stop** | Short technical/data note | "In both blind windows, benchmark age added no detectable predictive value beyond backend age (all partial-association intervals include zero)." Reported as a bounded null with the intervals. |
| At least one partial interval excludes 0 | C1 does not hold, so no stop | Short technical/data note (H1 not replicated in both windows) | "Benchmark age showed an incremental association in the forward window only; it did not replicate in the backcast window, so we make no predictive claim." Give both windows' intervals; no pooling. |
| Forward window cannot be analysed (acquisition fails, hash mismatch, unit ineligible) | Not evaluable for forward | Short note on backcast + development, with the failure reported | Record a DEV entry; do not substitute other dates. |

Under every outcome the deliverable is the short technical note (F3 primary, F4 case study,
H1 secondary, H2 exploratory). Only the H1 sentence changes.

## Events that would reopen the decision (owner decision, not automatic)

- A newly found source that quantifies the `last_update_date` versus per-property time gap (C2 could flip).
- F3 itself failing in the forward window would not trigger the kill gate (F3 is descriptive),
  but the note would report the per-window estimates as they are.

## Not allowed after seeing forward data

New thresholds, new H1 specifications, pooling windows, dropping a backend or family, or
re-running H2 with a rule. Any departure goes into a new DEV entry first.

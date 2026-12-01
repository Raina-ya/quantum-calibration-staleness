# Development findings

Status: exploratory development results. One named coupler's later-partition values were accidentally displayed during diagnosis; the current validation and holdout are contaminated for prospective claims.

## Corrected time model

The historical API request time, backend control-calibration update time, and individual property measurement time are distinct. After using request time as the decision cutoff, median component evidence age across the three backends is about 6.1–8.0 hours, while the 90th percentile is about 54.0–75.6 hours. Some properties are older than seven days.

## Data states

- Three synchronized schema regimes appear across all backends.
- Property measurements can be reused across many requested weekly snapshots.
- Directional CZ/RZZ records have equal values and represent the same undirected coupler; timestamp differences are sometimes only microseconds.
- Gate error equal to one is treated as unavailable, not as an ordinary continuous outlier.
- A small number of Fez/Kingston property times slightly exceed the requested cutoff and are excluded as cutoff-order violations.

## Mixed-age sensitivity

There are 126 backend-by-week-by-gate development groups. With zero uncertainty, each has a unique best coupler after canonicalizing direction. Half-width is `e + d × age`; both are sensitivity anchors from development changes, not identified bounds.

| e (benchmark error) | d (per hour) | Selector changes | Unique robust winner | Median candidate-set size |
|---|---|---:|---:|---:|
| 0 | 0 | 0.0% | 100.0% | 1 |
| 0 | median | 1.6% | 33.3% | 2 |
| 0 | p90 | 3.2% | 4.8% | 33.5 |
| median anchor (2.1e-4) | 0 | 0.0% | 0.0% | 17 |
| median anchor | median | 1.6% | 0.0% | 26 |
| p90 anchor (1.4e-3) | 0 | 0.0% | 0.0% | 137 |

The earlier e = 0 grid reported 33.3% unique winners at the median drift scale. That figure is an artifact: once any benchmark-error term at the median anchor is admitted, no development group has a certifiable singleton winner. Full 12-cell grid: `data/summaries/development_selection_sensitivity.json`.

Outcome-reuse check: for all 120 latest-value development decisions, the selected coupler's next-snapshot value is a new measurement (different `measured_at`), so weekly next-snapshot regret is not inflated by reused measurements in this sample.

Sampling-cadence caveat: the median interval between observed gate-error measurements (about 169 h) reflects weekly retrieval, not the vendor benchmark cadence, so per-hour change anchors may understate drift per hour.

## Freshness is mostly snapshot-level

Within a snapshot, coupler gate errors are measured almost together: the within-snapshot age IQR is at most about 2 minutes in nearly every development snapshot (≤ 1 h in all of them; a nearest-rank calculation earlier reported exactly 0 h, which overstated it because batch timestamps differ by seconds), and only about 1.4–3.6% of coupler appearances are stragglers more than 24 h older than the snapshot median (timestamp audit) (maximum range about 141 h at the median group). Snapshot median age itself varies from 2.4 h (p10) to 69.1 h (p90), maximum 104.5 h.

Consequence for H2 (computed from current and past values and ages only; no next-snapshot outcome used): skipping couplers older than 72 h changes **0/126** decisions. Excluding stragglers changes 3/126, switching to rolling-4 when the snapshot is stale changes 5/126, and deferring when the snapshot is stale affects 12/126. A per-coupler freshness rule has little to act on. The owner chose route (b): the project became a timestamp integrity audit with a snapshot-level staleness diagnostic, and H2 was demoted to exploratory (R1–R3 above, no success criterion). Coupler-level mixed age is reported as a small straggler phenomenon.

## Predictive baseline result

The preliminary baseline code was corrected so selection uses all candidates available at the current snapshot before future availability is checked. In the development sample, all selected candidates remain available at the next snapshot, so complete-case and bounded-missingness means coincide.

Latest-value selection has mean next-snapshot reported regret 0.000451. The rolling-four mean is 0.001456, but its paired difference from latest has a four-week circular block-bootstrap 95% interval of approximately [-0.000064, 0.003087]. Corresponding intervals for p95 and CVaR95 differences also include zero. The development data therefore do not distinguish these policies at the chosen dependence-aware resolution. They do not justify calling rolling history better or worse.

One extreme vendor-reported event (`ibm_kingston`, `cz:82,83`) drives much of the tail contrast. It is not the unavailable sentinel and has equal directional values, but its cause is not identifiable from the snapshot. Maximum regret is retained only as a diagnostic; the comparison reports p95 and CVaR95 instead.

The earlier idea of making candidate sets or abstention the main contribution was a data-informed pivot and was not adopted. Because the original estimands collide with Vishwakarma (2026), the provisional working direction is evidence age as a freshness diagnostic (H1) and a freshness-aware rule (H2), with ranking persistence and top-k retention as descriptive context. One development observation motivated H1 and is not evidence for it: the extreme `cz:82,83` event followed a selection whose evidence age was 126.8 h, versus a development median of 18.4 h for coupler gate errors.

## Confirmatory boundary incident

During the extreme-event audit, one ad hoc command accidentally displayed the later values for the same named coupler because it omitted a development-only filter. The original validation and holdout partitions are therefore contaminated for prospective claims. No further outcomes from them will be queried; confirmation uses a backcast window not retrieved by this project as of 2026-11-30 and a forward-collected window after external freeze. See `docs/decision_log.md`.

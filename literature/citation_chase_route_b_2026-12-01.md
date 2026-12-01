# Citation chase — route (b), round 1 (2026-12-01)

Seeds: Vishwakarma 2026; Xu & Szefer 2023; the HF calibration-drift dataset; Kurniawan et al. 2024. Method: targeted web searches for forward citations and for phrases about per-property calibration timestamps and `last_update_date` (search engine coverage, not a database citation index).

| Found | Relation to F3/F4 | Action |
|---|---|---|
| arXiv 2611.27507 (QAOA geographic coverage, hardware diagnostics, 2026) | Preserves parameter timestamps; notes that `last_update_date` moved between submission and job start without identifying the changed parameter. No systematic understatement analysis | Added to collision matrix (F1 partial); cite as related practice |
| RealAradhyaGupta/staleness-project (student course project, Aug–Oct 2026 windows) | Staleness = queue delay; scripts check within-card timestamp agreement and value ages, but no result reported | Added to collision matrix (F1/F2 partial, informal) |
| Huo et al., ICCAD 2025 (arXiv 2507.01195) | Questions the benefit of daily noise-aware transpilation; uses calibration snapshots, not per-property times | Background (refresh value), not a collision |
| Ji, Brandhofer & Polian, QCE 2022 (arXiv 2207.08205) | Calibration-aware transpilation; notes outdated calibration under queuing | Background |
| arXiv 2605.11860 (equivalent-age calibration state, runtime control) | Models calibration quality as an age state in simulation | Background; conceptual relation to "age" only |
| Ravi et al. 2022; Dasgupta & Humble 2021; Smith et al. 2022 (arXiv 2211.07880) | Calibration crossovers; stability; fingerprinting from daily records | Already covered / background |

**Outcome:** no new source quantifies how much `last_update_date` understates per-property benchmark age (F3), or links that to a published age definition (F4). The classification is unchanged by this round. Gate B requires two consecutive rounds without classification change, so this counts as round 1 of 2. Round 2 should use a citation index (Semantic Scholar / OpenAlex forward citations of Vishwakarma 2026 and Xu & Szefer 2023) shortly before freeze.

## Round 2 — citation index (OpenAlex, 2026-12-01)

- Xu & Szefer 2023 (OpenAlex `W4385713514`): cited by 3 according to the work record; the `cites:` filter returned 2:
  - "Security Attacks Abusing Pulse-Level Quantum Circuits" (2025);
  - "QAgent: an LLM-based multi-agent system for OpenQASM programming" (arXiv 2508.20134, 2025).

  Neither concerns calibration timestamps, age, or `last_update_date`.
- Vishwakarma 2026 (OpenAlex `W7223300328`): cited by 0 as of 2026-12-01.

**Outcome:** no classification change. With round 1 (web search) also unchanged, Gate B's "two consecutive rounds without classification change" is met for the route (b) gap statement. Caveats: OpenAlex coverage of very recent work is incomplete, and the HF dataset and informal drafts are not indexed. Repeat a quick check immediately before freeze.

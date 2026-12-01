# Collision check — route (b)

Date: 2026-11-30. Scope: whether the route (b) contribution (timestamp integrity audit + snapshot-level staleness diagnostic; H1 secondary) is distinct from close prior art. This informs **kill-gate condition 2**, which remains an **owner judgment**. Matrix: `literature/collision_matrix_route_b.csv` (features in `collision_matrix_route_b_features.csv`). Cell codes: Y covered, P partial, N not found in the checked source, ? not checked at this granularity. "N" means "not found in what was read", not "proven absent".

## Sources checked

| Source | What was checked | Key finding for route (b) |
|---|---|---|
| Xu & Szefer 2023 | earlier full read + targeted PDF check | Record-level repetition interpreted as copied data; no per-property timestamps; no age metric |
| Deng et al. 2025 | earlier full read + targeted HTML check | In-house IQM; one daily cycle; no staleness or reuse analysis |
| Vishwakarma 2026 | released code inspected (commit `30d6ac6`); article page blocked to automated access | Calibration age = job start − frozen `last_update_date`; per-property `date` used only for a placeholder field |
| Ravi et al. (arXiv 2203.13121) | targeted PDF check | >20% of jobs crossed a daily calibration boundary; inferred from job times and an assumed calibration window |
| Dasgupta & Humble (arXiv 2105.09472) | targeted PDF check | Per-register calibration-time fields listed in the dataset but not analyzed |
| **HF dataset `phanerozoic/qiskit-calibration-drift`** + collector | README + `poll.py` (commit `e0c33b6`) | **Same three backends**, 30-min polling since 2026-01-31, CC-BY-4.0; stores `calibrated_time`, `snapshot_update_time`, `observed_time`, `calibration_age_seconds`, reuse and failure-ceiling flags. Stores both timestamps but does not analyze their gap |
| XuanJi-ISA issues #531–534 | #533 read; others via snippets | Informal, not peer-reviewed; uses the HF dataset; "stragglers" means early regime-transition qubits (a different notion); notes stale per-property times qualitatively |
| IBM docs + Qiskit/documentation #5713, PR #5749 | official guide and issue snippets | IBM states `last_update_date` changes independently of per-property benchmark timestamps; the docs were inconsistent about what the per-property timestamp means until PR #5749 |
| Kurniawan et al. 2024 | earlier relevant-section note | Historical-window rules; timestamp handling not recorded |

## Feature verdicts

| Feature | Verdict |
|---|---|
| F1 three-time separation | **Covered**: IBM documents it; the HF dataset stores all three times |
| F2 per-property age | **Covered**: HF `calibration_age_seconds` |
| F5 measurement-reuse detection | **Covered** at dataset level (HF `is_new_measurement`); Xu & Szefer partially (record level) |
| F12 public redistributable data | **Covered** by the HF dataset (CC-BY-4.0) |
| F6 batch structure / stragglers | Partial (informal issues use the word for a different notion) |
| F8 schema/telemetry regimes | Partial (HF marks events; Xu & Szefer and Deng mark regimes) |
| F9 integrity states | Partial (HF failure ceiling; Xu & Szefer placeholder 1) |
| F11 incremental predictive signal of age | Partial (Vishwakarma tests drift/refresh with backend-level time only) |
| **F3 quantified understatement by `last_update_date`** | **Not found** in any checked source |
| **F4 link to published age definitions** | **Not found** in prior work; now supported by an exploratory case study (`docs/case_study_published_age_definition.md`): where identified, selected components were older than the study's backend-level age |
| F7 snapshot-level staleness labels | Not found (low novelty weight: descriptive labels) |
| F10 value-blind fail-closed audit | Not found (methodological; low novelty weight) |

## Assessment (external reviewer; not an owner decision)

1. The **infrastructure layer of route (b) is not novel**. The three-time decomposition, per-property age, reuse flags, and a public dataset already exist (IBM docs + HF dataset), on the same backends and at a far denser cadence than our weekly snapshots. The paper cannot present "separating the three times" or "an audit tool that computes per-property age" as a contribution.
2. The **remaining candidate gap is narrow**: (F3) quantifying how much the backend-level timestamp understates benchmark freshness for decision-relevant components, and (F4) showing that a published calibration-aware compilation study defines calibration age with that backend-level timestamp, so its age-based conclusions inherit the understatement. F11 (H1) is the only predictive extension.
3. **Kill-gate condition 2 is therefore borderline.** Distinctness rests on F3 + F4 (+ H1). If the owner judges F3/F4 too thin for a paper, the honest outcome is a short data/technical note or a contribution to the existing dataset's documentation, not a full paper.

## Consequences if route (b) continues

- **Reframe the primary contribution** from "timestamp integrity audit" to "backend calibration timestamps systematically understate benchmark freshness; quantification, and consequences for calibration-age definitions in the literature". The audit code becomes the method, not the contribution.
- **Cite and compare against the HF dataset.** Replicating F3 on its 30-minute data (CC-BY-4.0) is a strong external check that also addresses the redistribution problem (Gate A). This needs an owner decision because:
  - its 2026-01-31 → present coverage overlaps our backcast window (Feb–Mar 2026) and our development period;
  - **nobody should open its Feb–Mar 2026 values before freeze** if the backcast window stays blind (timestamps-only use is compatible with the value-blind rule).
- F4 must be stated carefully: it concerns the *definition* of age in the released code, not a claim that Vishwakarma's results are wrong. Their conclusions concern refresh benefit, which may be robust; quantifying any effect would require their data and is out of scope.
- The informal XuanJi-ISA drafts are not citable as peer-reviewed work but should be acknowledged as public prior discussion of stale per-property timestamps.

## Scope decision (2026-12-01)

F3 + F4 are sufficiently distinct to continue as a **short technical/data note**, not as a full new-method paper. The audit is the method, and the staleness labels have low novelty weight. A full-paper scope may be reconsidered only if the frozen H1 analysis finds incremental predictive signal in both blind windows. This is a scope decision, not a positive empirical claim; see `docs/decision_log.md`.

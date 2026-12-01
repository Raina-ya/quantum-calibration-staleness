# Case study (F4): a published calibration-age definition versus component benchmark age

Status: **exploratory, development-period metadata; not a paper claim and not a critique of the study's hardware results.** Date: 2026-11-30. Output: `data/summaries/case_study_published_age_definition.json` (reproduction run IDENTICAL).

## Question

Vishwakarma (2026) defines calibration age in its released code as job start minus the snapshot `last_update_date`. For the physical qubits and couplers that study actually selected, how old was the per-property benchmark evidence compared with that backend-level age?

## Inputs

- `data/external/vishwakarma2026_selection_layouts.json` (git-ignored; rebuilt byte-identically by `scripts/fetch_vishwakarma_layouts.py` from the study repository at commit `30d6ac6`): selection times, the backend `last_update_date` used, and physical qubits per circuit. Extracted from the study's released manifests and `refresh_diagnostics.csv` (commit `30d6ac6`, CC BY 4.0, attributed). Timestamps and layouts only; no scores, counts, or values.
  - Primary campaign: 2026-07-26, selection time = exact `retrieved_at`.
  - Refresh campaign: 2026-08-07/08, selection time = manifest `created_at` (approximate; `retrieved_at` not published).
- Our value-free development projection (both campaigns fall inside development, which runs to 2026-08-24). Read through the fail-closed reader using SAFE_FIELDS only.

## Identification

For each component, the latest measurement at selection time is bracketed by our weekly retrievals before and after it:

- **Exact:** the next retrieval's latest measurement time is not after the selection time.
- **Bounded:** age lies in [0, selection − previous retrieval's measurement time].

Components counted:

- T1, T2, and readout_error of selected qubits;
- cz gate_error of hardware couplers with both endpoints selected. This approximates the couplers used after routing.

The understatement itself, `last_update_date − measured_at`, does not depend on the selection time; only exactness does.

## Results (identified components; development metadata)

| Campaign / backend | Backend age (study definition) | Exact share | Exact-age median | Benchmark age certainly > backend age | Oldest component, bounds |
|---|---|---|---|---|---|
| primary / ibm_fez | 0.75 h | 75% | 10.8 h | 75% | 191 h |
| primary / ibm_kingston | 23.4 h | 28% | 24.6 h | 28% | 155–180 h |
| primary / ibm_marrakesh | 0.5 h | 2% | 16.4 h | 2% | 16–184 h |
| refresh / ibm_fez | 30.4 h | 100% | 48.3 h | 100% | 48 h |
| refresh / ibm_kingston | 0.5 h | 0% | — | 0% (bounds only) | 0–159 h |
| refresh / ibm_marrakesh | 30.4 h | 100% | 34.0 h | 100% | 171 h |

Reading:

- Wherever the age is identified exactly, the selected components' benchmark evidence was older than the backend-level age the study's code would report. Examples:
  - primary/fez: backend age 0.75 h, but three quarters of selected components were measured about 10.8 h earlier;
  - one fez component was about 8 days old.
- Where weekly retrievals cannot pin the measurement (most of primary/marrakesh and refresh/kingston), only bounds are reported. Those campaigns neither support nor refute understatement.
- Shares of components older than the backend age **by more than 24 h** are small (0–4%), but such components exist in several layouts.

## Boundaries

- This compares two **age definitions**. It does not evaluate the study's conclusions, which concern refresh benefit and score–hardware agreement; whether those conclusions would change is out of scope and would require the study's full snapshots.
- Coupler set is an approximation (all hardware couplers within the selected qubits).
- Weekly retrieval limits identification. The third-party CC BY 4.0 dataset can make more bounded cases exact, but its overlapping timestamps are primary metadata outcomes. It is therefore reserved for the pre-specified post-freeze external replication.
- Development data are exploratory; confirmation uses blind windows after freeze.

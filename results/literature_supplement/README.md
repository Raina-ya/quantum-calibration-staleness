# Literature supplement — 2026-12-02 (route b)

Staged under `results/` on purpose: `literature/` is tracked on the frozen commit
c5e9c7d, and editing it now would break forward-window freeze verification.
Merge into `literature/` only after the forward window (2027-01-25) is analysed.

## What this adds
- `candidates_2026-12-02.csv`: 35 OpenAlex hits from 7 route-(b) search families
  (calibration-metadata use, temporal drift, recalibration scheduling, TLS/T1 fluctuations,
  Age of Information, provenance metadata, calibration-history analysis).
  30 are not yet in `library.csv` (29 unique works: the two "Live Noise Fingerprinting"
  entries are the same work, arXiv and ICST versions); 5 are already in the library.
- `known_sources_to_verify_2026-12-02.csv`: 10 sources named in earlier sessions whose
  metadata was NOT re-checked today — all marked 待人工確認.

## Status of every new row
- Screening is by title only (`reading_level=title_only`), `bibliography_verified=no`.
  `proposed_decision` is a proposal, not a final screen.
- Searches were run via the OpenAlex API through a fetch tool, not via
  `scripts/build_literature_library.py` (OpenAlex is unreachable from the VM/container shell),
  so these rows have no abstract yet. Before merge: pull abstracts, re-screen, dedupe on DOI.

## Priority reads (possible collision with F3/F4)
1. On the Use of Calibration Data in Error-Aware Compilation Techniques (QCE 2024) — already in library; needs full reading note.
2. Sufficient quantum provenance: retained fields (arXiv 2610.09931).
3. QC-MM metadata schema (Applied Sciences 2026).
4. Just-in-time Quantum Circuit Transpilation Reduces Noise (QCE 2020).
5. Enabling Efficient Real-Time Calibration on Cloud Quantum Machines (TQE 2023).

## Update 2026-12-02 (afternoon)
- `candidates_2026-12-02.csv`: abstracts screened for the 29 new works; new columns
  `screen_decision_f3`, `q1_quantifies_per_property_gap`, `q2_defines_calibration_age`,
  `q3_f3_comparator`, `screen_reason`. Result: include_core 2, background 16, exclude 11 works.
  No work quantifies a per-property timestamp gap.
- `collision_check_2026-12-02.md`: round 2 section added; rows 8 and 12 updated with closed checks.
- `known_sources_to_verify_2026-12-02.csv`: all 10 sources now resolved (see source_verification).
- `f3_wording_constraints_draft.md`: draft wording limits for F3/F4, including DEV-013 template for HF.

## Update 2026-12-02 (late afternoon)
- Round 3 full-text checks closed every open item (collision_check, "Round 3"); no high-risk collision.
- `library_field_sync_proposal.csv`: 4 library rows whose reading level / bibliography status is out of date.
- `merge_into_library.py`: dry run by default; `--apply` refused until forward analyses exist.
  Plan: 160 → about 204 rows (18 already read/verified but absent from library.csv, e.g. Vishwakarma,
  Xu & Szefer, Ravi, Dasgupta & Humble; plus 26 screened candidates), before DOI dedupe.

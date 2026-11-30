# Quantum Calibration Staleness

When a calibration snapshot mixes component measurements taken at different times, what selection claims can its evidence support?

This repository studies asynchronous evidence age inside vendor calibration snapshots and the conditions under which a qubit, coupler, or layout can be selected robustly—or must remain a candidate set.

## Evidence boundary

Reported calibration metrics are estimates produced by vendor benchmarking routines. They are not treated as latent hardware truth or direct evidence of application-level performance.

## Status

**Phase 0–1 — literature collision check and timestamp audit.** The discovery library contains 160 abstract-screened records; nine close papers have been read more deeply. A direct 2026 prior-art collision caused the original ranking/refresh/regret framing to be rejected. The revised asynchronous-timestamp gap remains provisional.

## Current deliverables

- `docs/protocol.md`: research question, evidence levels, and stop rules.
- `docs/schedule.md`: evidence-gated work plan and current completion state.
- `literature/library.csv`: deduplicated candidates with screening fields.
- `literature/references.bib`: machine-generated BibTeX staging library; entries still require verification before citation.
- `literature/verified_references.bib`: individually checked records used in close-prior-art work.
- `literature/feature_matrix.csv`: close-prior-art comparison.
- `literature/reading_notes/`: evidence-tagged reading notes.
- `data/summaries/`: compact timestamp audits; raw vendor snapshots remain local pending a terms review.

## License

Code is intended for release under the MIT License. Original prose and figures are intended for CC BY 4.0 unless otherwise noted. Third-party data retain their original terms. License files will be added before public release.

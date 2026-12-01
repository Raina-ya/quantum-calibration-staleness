# Quantum Calibration Staleness

IBM backend-property snapshots carry three different times: the request time, the backend control-calibration time, and each property's own benchmark measurement time. How far does the backend timestamp misrepresent the actual benchmark freshness of the qubits and couplers a user relies on?

This repository quantifies how much a backend-level calibration timestamp understates the age of decision-relevant benchmark evidence, and examines how that mismatch enters published calibration-age definitions. A reproducible timestamp integrity audit is the method; snapshot-level staleness labels are a reporting interface. As secondary work, the project tests whether benchmark age adds predictive risk signal beyond the backend timestamp. It is not a freshness-aware selector paper.

## Evidence boundary

Reported calibration metrics are estimates produced by vendor benchmarking routines. They are not treated as latent hardware truth or direct evidence of application-level performance.

## Status

**Short-note direction approved; not freeze-ready.** Route (b) was chosen on 2026-11-30 after a prior-art collision (Vishwakarma 2026) ruled out the original ranking/regret framing, and after development data showed that gate-error age varies mainly between snapshots, not between couplers. The discovery library has 160 abstract-screened records; 13 close papers have been read more deeply. A second collision check found that a public dataset already separates per-property and snapshot timestamps on the same backends. The project therefore continues as a narrow technical/data note about quantified timestamp understatement and its consequence for published age definitions. Full-paper scope is reconsidered only if the frozen H1 analysis replicates in both blind windows. See `docs/decision_log.md` and `docs/collision_check_route_b.md`.

The current 35-week panel is exploratory; one coupler's later-partition values were accidentally displayed, so its validation and holdout are not used for prospective claims. Secondary analyses will use a backcast window (not retrieved by this project as of 2026-11-30) and a forward window, both read only after external freeze through a verified, fail-closed split reader.

## Current deliverables

- `paper/main.tex`: draft technical/data note (development numbers exploratory; blind-window results pending).
- `scripts/run_f3_tables.py`, `scripts/run_published_age_definition_case_study.py`, `scripts/run_h1_h2_analysis.py`: F3 tables, F4 case study, H1/H2 (development dry run).

- `docs/protocol.md`: evidence levels and stop rules.
- `docs/protocol_freeze_candidate.md`: current research question, hypotheses, and fixed data rules (not yet frozen).
- `docs/decision_log.md`: direction changes, incidents, and owner-review status.
- `docs/schedule.md`: evidence-gated work plan and current completion state.
- `literature/library.csv`: deduplicated candidates with screening fields.
- `literature/references.bib`: machine-generated BibTeX staging library; entries still require verification before citation.
- `literature/verified_references.bib`: individually checked records used in close-prior-art work.
- `literature/feature_matrix.csv`: close-prior-art comparison.
- `literature/reading_notes/`: evidence-tagged reading notes.
- `data/summaries/`: compact timestamp audits; raw vendor snapshots remain local pending a terms review.

## Running tests

From the repository root, with no `PYTHONPATH` and no editable install:

```
python -m unittest discover
python -m pytest
```

`tests/__init__.py` and `[tool.pytest.ini_options]` put `src/` on the path; analysis scripts do the same through `scripts/_bootstrap.py`. Both commands must report the same test count.

## License

Code: MIT (`LICENSE`). Original prose and figures: CC BY 4.0 (`LICENSE-docs.md`). Third-party data keep their own terms; vendor metadata is not relicensed, and raw retrievals are not distributed (`docs/data_terms_memo.md`). Citation metadata: `CITATION.cff`.

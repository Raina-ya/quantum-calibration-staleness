# Technical/data note (draft)

`main.tex`: two-column article with numeric `abbrv` bibliography (`references.bib`, a subset of `literature/verified_references.bib`). Build with `latexmk -pdf main.tex`.

Status: draft. All numbers are from the development partition and are labeled exploratory; blind-window results are marked as pending. Do not cite the draft as a result. Numbers trace to `data/summaries/f3_tables_development.json` (Table 1) and `data/summaries/case_study_published_age_definition.json` (Table 2).

For cross-runtime reproduction of floating-point analysis JSON, use `python scripts/compare_numeric_json.py TRACKED REPRODUCED`. It requires identical structure and non-numeric fields, ignores only `generated_at`, and permits only the printed numeric tolerances.

The tracked PDF predates the latest claim-boundary edits to `main.tex`. This environment has no TeX engine, so `main.pdf` must be rebuilt and visually rechecked in a TeX-enabled environment before it is treated as current.

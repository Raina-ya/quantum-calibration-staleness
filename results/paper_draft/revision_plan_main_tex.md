# Planned edits to paper/main.tex (apply only after the forward window is analysed)

`paper/main.tex` is frozen-adjacent: editing it now moves nothing in the freeze check, but the agreed
order is to keep `main` untouched until forward analyses are committed. These are drafted now so
that only the forward numbers remain to fill in. Line numbers refer to `main.tex` at `c5e9c7d`.

Wording rules: `../literature_supplement/f3_wording_constraints_draft.md`.

## 1. Abstract (line 21)

Replace the development-only numbers and the readout sentence:

- old: "...exceeds 24 h for about 15% of CZ and RZZ coupler appearances, whereas readout errors are never understated by more than 24 h."
- new (draft): "In a blind backcast window of 22 weekly snapshots, the backend timestamp understated the benchmark age of two-qubit gate errors by a median of 16.4 h for CZ (95% block-bootstrap interval 13.2–18.7 h) and exceeded 24 h for 24% of CZ and 28% of RZZ coupler appearances. Readout errors were understated much less (median 3.2 h), but by more than 24 h for 4.6% of appearances. [Forward window: …]"
- last sentence: replace "confirmatory estimates will come from two blind temporal windows" with the actual windows.

## 2. Figure/table caption (line 52) and readout row (line 63)

- Remove "Readout errors are never understated by more than 24 h." Replace with
  "Readout understatement exceeded 24 h in 0% of development and 4.6% of backcast appearances."
- Add backcast (and forward) columns or a second table; never pool windows.

Backcast values (`data/summaries/f3_tables_backcast_blind.json`, all backends pooled, 66 backend-snapshots):

| Family | Appearances | Median u (h) [95%] | Share u > 24 h [95%] | > 72 h | > 168 h |
|---|---|---|---|---|---|
| CZ gate error | 11,238 | 16.43 [13.19, 18.67] | 24.36% [14.32, 35.67] | 6.13% | 0.75% |
| RZZ gate error | 11,291 | 16.84 [14.82, 20.61] | 28.49% [16.00, 41.57] | 10.26% | 1.43% |
| T1 | 10,274 | 17.61 [11.42, 20.06] | 23.55% [12.36, 35.28] | 9.67% | 0.75% |
| T2 | 10,274 | 17.08 [11.03, 19.96] | 21.16% [10.71, 33.03] | 9.50% | 1.16% |
| Readout error | 10,296 | 3.22 [2.44, 4.66] | 4.55% [0.00, 9.09] | 1.52% | 0.00% |

Development, for contrast (63 backend-snapshots): CZ 15.06 h / 15.08%; RZZ 15.73 h / 14.71%;
T1 9.46 h / 12.40%; T2 9.16 h / 9.70%; readout 2.55 h / 0.00%.
Note for the text: the backcast shares > 24 h are higher than development for every family; the
intervals are wide (block bootstrap over 22 weeks), so state the difference descriptively, not as a test.

## 3. F3 paragraph (line 68)

Replace "Blind-window estimates: \pending." with a backcast sentence and a forward sentence, e.g.
"In the backcast window the pooled CZ median was 16.4 h [13.2, 18.7] and the share above 24 h 24% [14, 36]; forward: …".
Re-check that the "within-snapshot IQR ≤ 1 h" statement holds in each blind window (from the audit summaries) before keeping it.

## 4. F4 paragraph (line 89)

- "A pre-specified post-freeze replication with 30-minute timestamps will tighten these bounds"
  must change (DEV-013): "An event-weighted external sensitivity analysis using the 30-minute
  archive's timestamps [phanerozoic2026drift] turns bounded cases into exact ages where the archive
  covers the selection time: …" Add QC-MM as a second downstream example (one sentence).

## 5. Related work / introduction (around line 27)

Line 27 already says exposing the timestamps is not new; keep it. Add the difference sentences for
Dasgupta & Humble (2021), Ravi et al. (2022), Kurniawan et al. (2024) and Wilson et al. (2020) from
the wording-constraints draft. Bib entries to add: those four, QC-MM (Huenchuleo et al. 2026),
and Huo et al. (ICCAD 2025) only if used for H1.

## 6. H1 / H2 paragraphs

- H1: insert the outcome sentence from `../kill_gate_decision_table.md` that matches the forward result.
  Backcast: partial association of benchmark age with regret given backend age 0.037 [-0.127, 0.197];
  with raw change given backend age and interval 0.139 [-0.011, 0.294].
- H2: exploratory, per window, no thresholds; the backcast R1 mean difference (-0.00088 [-0.00254, -0.000002])
  is reported only as an exploratory observation, with the tail caveat recorded in DEV-011.

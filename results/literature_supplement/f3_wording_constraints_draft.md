# Draft: wording constraints for F3 (and F4) — 2026-12-02

Status: draft for the owner. Staged under `results/`; to be moved into the paper only after the
forward window. It does not change any frozen claim; it only limits how F3 is phrased.

Evidence base: `collision_check_2026-12-02.md` (rounds 1-2, 12 + 29 sources),
`source_verification_2026-12-02.md`, `../deviations.md` DEV-013.

## 1. What F3 may claim

> To our knowledge, the gap between a backend's `last_update_date` and the measurement
> times of the individual properties it reports has not been quantified, nor shown to change a
> published definition of calibration age.

Every novelty sentence in the note must stay within that scope: **quantification under a stated
unit, and its consequence**. The scope is the registered unit (one canonical component appearance
per retrieved snapshot), the stated backends, and the stated windows.

## 2. Do not say / say instead

| Do not say | Why not | Say instead |
|---|---|---|
| "IBM's per-property timestamps are undocumented / unknown / overlooked." | IBM documentation states that each property carries its own date; Dasgupta & Humble (2021, App. A, p. 7) list `last_update_date` next to `*_cal_time` fields. | "Per-property measurement times are documented and have appeared in published datasets (e.g. Dasgupta & Humble 2021), but the gap between them and the backend-level update time has, to our knowledge, not been quantified." |
| "We discover that properties are measured at different times." | Same as above; also Kurniawan et al. (2024) already act on per-qubit calibration days. | "We measure how far the backend-level time misstates per-property age, by property family." |
| "Prior work assumes calibration is daily / ignores staleness." (as a blanket claim) | Wilson et al. (2020) and Ravi et al. (2022) study staleness explicitly, at snapshot or job level. | Name the specific assumption and the specific paper (see section 3). |
| "No one has studied calibration staleness." | False: JIT transpilation, calibration crossovers, historical-calibration compilation all do. | "Prior studies measure staleness at the level of the whole snapshot or the job; F3 measures it at the level of the property." |
| "First / novel / unprecedented" without "to our knowledge" and without the scope. | Search is finite (41 sources screened for this question). | Keep "to our knowledge" and the unit/backends/windows. |
| "IBM's `last_update_date` is wrong / buggy." | It is a backend-level time with its own meaning; we have no IBM statement of intent. | "`last_update_date` is a backend-level time; used as a per-property age it understates age by u = last_update_date − measured_at." |
| "Our HF analysis replicates F3." / "independent replication" | DEV-013: the HF collector deduplicates by `(backend, property, qubit_a, qubit_b, calibrated_time)`, so it cannot rebuild the snapshot-appearance-weighted estimand. | "An event-weighted external sensitivity analysis on the HF archive (estimand differs from F3; see DEV-013) gives …" — and report the mismatch next to the number. |
| "The RealAradhyaGupta repository / IBM documentation reproduces our result." | Repo archives no raw data; docs are not a dataset (source_verification §3). | Cite the repo only as related code that computes the same difference on fresh API pulls; cite IBM docs only for field semantics. |
| "The understatement holds for all IBM backends / all time." | Measured on stated backends and windows only. | State backends and windows; generalisation is a limitation. |
| Readout "never exceeds 24 h". | Backcast: readout share > 24 h = 4.55 % (development: 0 %). | Report the share per window. (Edit `paper/main.tex` only after the forward window.) |

## 3. Difference sentences for the closest prior work

**Dasgupta & Humble (2021), arXiv 2105.09472.**
> Dasgupta and Humble's public IBM dataset already carries both the backend-level
> `last_update_date` and per-property calibration times (their App. A), but their analysis treats
> each daily record as one observation and does not examine the difference between the two; F3
> quantifies that difference.

(Do not say they "used the wrong timestamp": the paper does not state which timestamp it binned on.)

**Ravi et al. (2022), arXiv 2203.13121.**
> Ravi et al. estimate that over 20 % of IBM cloud jobs are compiled against an older calibration
> cycle than the one they run under, assuming roughly daily calibration and using job queue and
> execution timestamps. That gap lies between job submission and execution. F3 concerns a different
> gap, between the backend-level update time and each property's own measurement time, and shows
> that properties in one published snapshot do not share a single calibration time.

(Keep "assuming roughly daily calibration" attributed to them; do not overstate it as a claim they tested.)

**Kurniawan et al. (QCE 2024), arXiv 2407.21462.**
> Kurniawan et al.'s "mix" strategy substitutes averaged values for qubits not calibrated on the
> submission day, which implicitly relies on per-qubit calibration dates; they do not name the
> field or measure calibration age. F3 makes that dependence explicit and quantifies it.

**Wilson et al. (QCE 2020), arXiv 2005.12820.**
> Wilson et al. report the age of IBM's calibration snapshot at execution time (about 10 h in shared
> mode, 28-49 h in dedicated mode) and re-measure errors just in time; their age is that of the whole
> snapshot, whereas F3 shows that the snapshot-level time misstates the age of individual properties.

**F4 downstream examples.**
> Vishwakarma (2026) [existing case study] and the QC-MM metadata schema (Huenchuleo et al. 2026,
> which stores one `timestamp_captured` and `valid_until` per calibration snapshot) both use a
> snapshot-level time; under F3, such a record understates per-property age by u.

AoI framing (optional, one sentence): age-of-information work (Kaul et al. 2012; Yates et al. 2021)
counts age from the generation time of the latest update; the analogue here is `measured_at`, not
the publication time.

## 4. HF analysis wording (DEV-013), fixed template

> **External sensitivity analysis (HF archive).** Because the HF collector stores each
> `(backend, property, component, calibrated_time)` once rather than once per poll, this analysis is
> event-weighted and does not reproduce the snapshot-appearance-weighted F3 estimand. It is reported
> as a sensitivity check only.

Banned near HF results: "replicate", "replication", "independent confirmation", "reproduces".

## 5. Supporting sentence on the "daily calibration" convention (round 3)

> Analyses of IBM calibration histories commonly treat a daily record as one calibration cycle or
> assume roughly daily calibration (e.g. Smith et al. 2022; Ravi et al. 2022; Huo et al. 2025).
> F3 shows that, within one published snapshot, properties can be substantially older than the
> backend-level update time.

Do not cite Huo et al. as evidence for select-the-best optimism: they report load-imbalance effects
and only hypothesise overfitting to transient characteristics; they do not test whether reported
errors predict observed fidelity.

## 6. Open items

None for the collision check (rounds 1-3 closed). Re-run a lightweight search immediately before
submission (new 2026-2027 preprints).

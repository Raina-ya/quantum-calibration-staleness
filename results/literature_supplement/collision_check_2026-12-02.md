# Collision check, 2026-12-02 (F3 / F4)

Claim under test (F3): the backend-level `last_update_date` understates the age of
individual calibration properties (per-property `date`); we quantify that gap
(u = last_update_date - measured_at) per property family on IBM Heron backends.

Method: read the full text (arXiv HTML / publisher HTML) of each source via a fetch tool and
asked the same questions: which calibration fields; whether per-property `date` or
`last_update_date` are used; whether calibration age is measured. Level = full_text_skim
(questions answered from the full text, not a line-by-line read). Anything not seen is marked 待人工確認.

| # | Source | Uses per-property date / last_update_date? | Measures calibration age? | Collision with F3 | Collision with F4 |
|---|---|---|---|---|---|
| 1 | Kurniawan et al., "On the use of calibration data in error-aware compilation techniques for NISQ devices", arXiv 2407.21462 / QCE 2024 | Neither named. "mix" strategy uses whether a qubit was calibrated today, so per-qubit dates are used implicitly | No; queue delay (up to 8 h) and drift discussed qualitatively | **Partial / closest.** Shows awareness that qubits are recalibrated on different days, but no quantification of backend vs per-property timestamp gap | Low |
| 2 | Wilson, Singh, Mueller, "Just-in-time Quantum Circuit Transpilation Reduces Noise", arXiv 2005.12820 / QCE 2020 | No | Yes, by experiment timing only (IBM data ~10 h old in fairshare; 28-49 h old in dedicated mode on Paris) | None (they measure age of the whole snapshot, not timestamp mismatch). Useful motivation citation | Low |
| 3 | Huenchuleo, Sepulveda, Fernandez, "QC-MM: A Metadata and Schema Model for Traceable Quantum-Circuit Experiments", Appl. Sci. 16(13):6346, 2026 | Snapshot-level `timestamp_captured` and `valid_until` only; no per-property dates | No; freshness-aware metadata named as future work | None. **Supports F3's recommendation**: a single snapshot timestamp is exactly the field F3 shows misstates per-property age. Cite as a schema that would inherit the problem | Low |
| 4 | Kourousias et al., "Sufficient quantum provenance: retained fields and certified recording precision", arXiv 2610.09931 (v4 2026-11-26) | No | No (assumes stationarity) | None. Adjacent: which record fields are sufficient; F3 adds that the timestamp field itself must be per-property | None |
| 5 | Liu et al., "Enabling Efficient Real-Time Calibration on Cloud Quantum Machines", IEEE TQE 4, 2023 | Not from abstract; full text not read (待人工確認) | Proposes on-demand recalibration framework (RCF) | Low (calibration operations, not metadata) | None |
| 6 | Qi et al., "Isolating Recurring Backend-Dependent Abnormal Patterns on NISQ Quantum Devices", arXiv 2604.17519 | No; notes T1/T2 live in backend target, error rates shift between calibration windows | No | None; adjacent (drift between recalibrations) | None |
| 7 | Ravi, Smith, Gokhale, Chong, "Quantum Computing in the Cloud: Analyzing job and machine characteristics", arXiv 2203.13121 | No (full text checked). Sec. V-D "Calibration Crossovers" assumes IBM calibrates about once a day and uses queue/execution timestamps only | Coarse: >20% of jobs compiled on an older calibration cycle than the one they ran under; median queue ~60 min, ~10% wait >=1 day | **Medium (framing), not F3.** They study request→execution gap (our first clock pair); F3 studies last_update_date→measured_at (second pair). Their "once a day" assumption is exactly what F3 shows is not true per property. Must cite | Low |
| 8 | Dasgupta & Humble, "Stability of noisy quantum computing devices", arXiv 2105.09472 | **Fields present, not analysed.** IBM yorktown public daily data (673 records, 2019-2020). Appendix A, p. 7 (PDF-verified, see source_verification_2026-12-02.md section 1) lists `last_update_date` and `q0_readout_err_cal_time`, `cx01_gate_err_cal_time`, `q0_T2_cal_time`, `cx01_gate_length_cal_time`. The difference between them is never computed | No; one point per daily record | **Medium.** Both timestamp kinds were visible in published work since 2021, so F3 claims quantification, not discovery of the fields | Low |
| 9 | Smith et al., "Fast Fingerprinting of Cloud-based NISQ Quantum Computers", arXiv 2211.07880 | Abstract only: not mentioned (待人工確認) | Uses historical calibration data | Low; possible user of per-property history | None |
| 10 | Deng, "Runtime Calibration as State-Trajectory Feedback Control in Quantum-Classical Workflows", arXiv 2605.11860 | Not checked | Uses "initial calibration age" as a simulation parameter | Low (simulation, no IBM metadata) | Low |
| 11 | Dasgupta, "Stability of Quantum Computers" (PhD dissertation, UTK), arXiv 2404.19082, 2024 | Not mentioned in first 100k chars (of 337k); uses IBM daily characterization data "as-is" | No | Low-to-medium; same lineage as #8. Rest of text 待人工確認 | Low |
| 12 | Huo, Wei, Kverne, Akewar, Bhimani, Patel, "Revisiting Noise-adaptive Transpilation in Quantum Computing: How Much Impact Does it Have?", ICCAD 2025 (Munich, 26-30 Oct 2025), pp. 1-9, DOI 10.1109/ICCAD66269.2025.11240918; arXiv 2507.01195 (venue verified, see source_verification section 2) | Abstract: no | Indirect: circuits compiled once can be reused across calibration cycles with little fidelity loss | Low for F3. **Relevant to H1 framing** (noise-aware mapping concentrates load on few qubits, consistent with select-the-best optimism). Read full text before citing for H1 | Medium (age definition consequences) |

Not relevant after check: arXiv 2611.27507 (Luiz et al., QAOA diagnostics on geographic coverage benchmarks) - no calibration-timestamp content; drop from collision list.

## Verdict (provisional)
- Wording constraint for the note: do NOT say the per-property timestamps are undocumented or unknown. Dasgupta & Humble (2021) list both kinds of field. Say instead that, to our knowledge, the gap between them has not been quantified or shown to change a published age definition.
- No source read so far quantifies the gap between backend `last_update_date` and per-property `date`. F3 still appears novel.
- Closest prior work: Kurniawan et al. 2024 (implicit per-qubit calibration day). Must be cited and distinguished in the note.
- QC-MM (2026) gives F3 a concrete downstream consequence beyond Vishwakarma: a published metadata schema stores one snapshot timestamp.
- Closed in `source_verification_2026-12-02.md`: Dasgupta & Humble appendix field names; Huo's ICCAD 2025 venue; and the exact-F3 reproducibility assessment for the HF dataset, RealAradhyaGupta repository, and IBM documentation. Still open: Dasgupta's 2024 follow-up 2404.19082, Smith 2211.07880 full text, and Liu TQE 2023 full text.

## Round 2: abstract screening of the 29 new OpenAlex candidates (2026-12-02)

Abstracts reconstructed from OpenAlex `abstract_inverted_index` (3 had none in OpenAlex; one of
these, W4416258259, was read from arXiv 2509.18679). Each work was scored on three questions; the
per-row results are in `candidates_2026-12-02.csv` (columns `screen_decision_f3`, `q1..q3`,
`screen_reason`). 30 rows = 29 works (SIMSHADOW appears as arXiv and ICST versions).

| Decision for F3 note | Works |
|---|---|
| include_core | 2: Wilson et al. 2020 JIT transpilation (W3031510546); QC-MM 2026 (W7165928241) |
| background | 16 (calibration scheduling, in-situ calibration, TLS/T1 physics, Age of Information, provenance) |
| exclude | 11 works (12 rows) |

- Q1, quantifies a per-property timestamp gap: **0 of 29.**
- Q2, defines an age quantity: AoI papers (Kaul et al. 2012; Yates et al. 2021) define age from the
  generation time of the latest update; Wilson et al. 2020 report snapshot age at run time;
  QC-MM has a snapshot-level `valid_until`; the time-aware calibration scheduler (W7225388738) tracks
  per-parameter time between recalibrations on the calibration side. None applies this to published
  IBM per-property metadata.
- Q3, usable as an F3 comparator: Wilson 2020 (snapshot age vs per-property age) and QC-MM (downstream
  schema). AoI is a conceptual comparator for F4 only.

**High-risk collision found in round 2: none.** The F3 novelty statement is unchanged; its wording
limits are in `f3_wording_constraints_draft.md`.

Not yet done: full-text reads for W4413755271 (12 days of IBM calibration data; timestamp handling
unknown) and W7225388738 (Qiskit Experiments metadata). Both scored low risk from abstracts; full text
would confirm.

Cross-references: `source_verification_2026-12-02.md` (closed checks), `../deviations.md` DEV-013
(HF estimand mismatch). Frozen files untouched.

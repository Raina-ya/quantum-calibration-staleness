# Source verification for F3, 2026-12-02

This note closes five source-verification items left open in the 2026-12-02
collision check. It does not change the frozen protocol. "Independently
reproduce F3" means that the source, without access to this project's local
panel, contains enough archived information to reconstruct the registered F3
unit and quantity: one canonical component appearance per retrieved snapshot,
with backend, property family, component identity, snapshot identity,
`last_update_date`, and the component's own measurement time.

## 1. Dasgupta and Humble (2021): appendix fields

The arXiv PDF (2105.09472), Appendix A, p. 7, was checked both from extracted
text and a rendered page. The appendix lists the following exact examples:

- backend-level update time: `last_update_date`;
- readout value and per-register calibration time:
  `q0_readout_err`, `q0_readout_err_cal_time`;
- CNOT error value and calibration time:
  `cx01_gate_err`, `cx01_gate_err_cal_time`;
- decoherence value, unit, and characterization time:
  `q0_T2`, `q0_T2_unit`, `q0_T2_cal_time`;
- CNOT length, unit, and calibration time:
  `cx01_gate_length`, `cx01_gate_length_unit`,
  `cx01_gate_length_cal_time`.

The appendix says the Yorktown dataset contains 673 daily records from March
2019 through December 2020. It later says the multi-device dataset contains
update time, readout errors and calibration times, and CNOT errors and
calibration times. The paper analyzes metric-value distributions and does not
quantify `last_update_date - *_cal_time`.

**Conclusion:** the earlier matrix entry is correct, except that the exact
field names are now PDF-verified. The two timestamp kinds were explicitly
visible in published work; F3's defensible gap is quantification under a stated
unit, not discovery of the fields.

## 2. Huo et al.: ICCAD 2025 venue

The venue is verified, not merely inferred from the arXiv record.

- IEEE Xplore identifies the paper as published in the **2025 IEEE/ACM
  International Conference on Computer Aided Design (ICCAD)**, held
  26-30 October 2025 in Munich, Germany.
- DOI: `10.1109/ICCAD66269.2025.11240918`.
- The official ICCAD 2025 program lists paper 417 at 12:30 on 28 October in the
  session "Addressing noise and optimization of quantum and photonic systems".
- The arXiv v2 PDF's first-page footnote states that the work is published in
  the ICCAD 2025 proceedings; its acknowledgement thanks the ICCAD reviewers.

**Conclusion:** cite it as an ICCAD 2025 conference paper, pages 1-9, rather
than as an unverified arXiv-only item.

## 3. Can the remaining sources independently reproduce registered F3?

| Source | Independent exact F3? | What it can support | Missing requirement |
|---|---|---|---|
| Hugging Face `phanerozoic/qiskit-calibration-drift` | **No** | Event-weighted comparison of `snapshot_update_time - calibrated_time`, stratified by backend, property family, and component; useful external sensitivity analysis | The collector stores one row per `(backend, property, qubit_a, qubit_b, calibrated_time)` and removes repeats. It therefore does not preserve every component appearance in every 30-minute retrieved snapshot, which is the registered F3 unit. |
| `RealAradhyaGupta/staleness-project` repository | **No, as an archived artifact** | Its scripts demonstrate how to walk IBM history and compute `last_update_date - entry["date"]` for T1, T2, readout, SX, and CZ | The repository explicitly omits raw calibration cards and per-job files. Re-running requires an IBM account and whatever historical API data remain available; it also lacks RZZ in the relevant audit. Code plus fresh API access is a new collection, not independent reproduction from the repository. |
| IBM Quantum documentation | **No** | Authoritative field semantics and a recipe for `backend.properties(datetime=...)`; supports that each property carries its own measurement date | Documentation is not an archived longitudinal dataset and provides no fixed snapshot panel or numerical F3 result. Reproduction additionally requires account/API access, backend history, a sampling schedule, canonicalization, and analysis code. |

### Consequence for the pre-specified HF replication

The frozen protocol must not be edited after registration. When that analysis
is run, its result must be labeled an **event-weighted external sensitivity
analysis**, not an exact independent replication of snapshot-appearance-weighted
F3. The estimand mismatch must be reported next to the result. Exact external
replication would require the HF source to archive every polled snapshot (or an
equivalent snapshot-membership table), not only newly observed measurements.

## Sources checked

- Dasgupta and Humble, *Stability of noisy quantum computing devices*,
  [arXiv 2105.09472](https://arxiv.org/abs/2105.09472), Appendix A, p. 7.
- [IEEE Xplore record](https://doi.org/10.1109/ICCAD66269.2025.11240918),
  [official ICCAD 2025 technical program](https://confcats-event-sessions.s3.us-east-1.amazonaws.com/iccad25/uploads/ICCAD_2025_Program_v8.pdf),
  and [Huo et al. arXiv 2507.01195v2](https://arxiv.org/abs/2507.01195).
- HF dataset card and collector `CharlesCNorton/qiskit-calibration-drift`, commit
  `e0c33b6483afb00b1e5d06ad4238cd3bb5842022`, especially `README.md` and
  `poll.py` deduplication keys.
- `RealAradhyaGupta/staleness-project`, commit
  `e1dc9518ff16ae61355bf8b1122679e73dc911c8`, especially `README.md`,
  `scripts/13_download_all_snapshots.py`, and `scripts/16_card_quality.py`.
- IBM Quantum documentation, ["View backend details"](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/qpu-information),
  dynamic backend information and historical-properties sections.

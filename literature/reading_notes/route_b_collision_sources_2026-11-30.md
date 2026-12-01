# Route (b) collision sources — notes (2026-11-30)

Evidence levels are stated per source. Claims below are paraphrased; no source text is reproduced.

## Hugging Face dataset `phanerozoic/qiskit-calibration-drift`; collector `CharlesCNorton/qiskit-calibration-drift`

- Evidence: dataset README read; collector `poll.py` inspected (commit e0c33b6, 2026-10-22).
- Backends ibm_fez, ibm_kingston, ibm_marrakesh (Heron r2) and ibm_torino (retired 2026-04-27). A GitHub Action polls every 30 min and back-reads historical properties for each half hour; full capture from 2026-01-31. Parquet, 10M–100M rows. License CC-BY-4.0 (one covariate column CC-BY-NC-4.0).
- Columns include observed_time, calibrated_time (per property), snapshot_update_time (last_update_date; NA for torino before 2026-05-08), calibration_age_seconds = observed − calibrated, is_new_measurement, is_failure_ceiling (error/probability ≥ 0.999), chip-wide recalibration event id, and space-weather covariates.
- Notes that property families recalibrate on independent schedules and that two-qubit directions are stored separately and can differ (our panel found equal values in development).
- Does not analyze snapshot_update_time against calibrated_time.
- Consequence: three-time separation, per-property age, and reuse flags are not novel; the dataset is a candidate external replication source (CC-BY-4.0).

## XuanJi-ISA GitHub issues #531–534 (Oct 2026)

- Evidence: #533 read in full via fetch; #531, #532, #534 seen in search snippets.
- Self-described preprint drafts posted as GitHub issues; not peer-reviewed; vague references.
- Analyze T1 regime transition (~2026-05-07/08) in the HF dataset; "stragglers" are qubits that transitioned earlier than the bulk.
- Mention qualitatively that per-property calibrated_time can lag months; no comparison with last_update_date.

## Vishwakarma 2026 — released code

- Evidence: repository vishwaka-2419/calibration-aware-compilation-transfer, commit 30d6ac6 (2026-08-08), inspected 2026-11-30.
- Calibration age for provenance = job started_at − frozen_calibration_datetime, where the frozen value is the snapshot's actual_update_datetime from last_update_date (build_final_analysis.py; run_qst_campaign.py; qst_campaign_common.py).
- The per-property date is read only to timestamp an imputed placeholder frequency field (noise.py).
- Article page could not be fetched by automated tools (robots); paper-level claims rely on the earlier reading note and search snippets.

## Ravi, Smith, Gokhale & Chong — arXiv 2203.13121

- Evidence: targeted PDF check.
- Calibration crossovers: over 20% of studied jobs compiled before a new daily calibration that preceded execution; inferred from queue/execution times and an assumed daily calibration window; no per-property timestamps; no age quantification.

## Dasgupta & Humble — arXiv 2105.09472

- Evidence: targeted PDF check.
- Their yorktown records include per-register calibration-time fields and last_update_date; analysis uses metric values (Hellinger distances), not the timestamps.

## IBM documentation; Qiskit/documentation issue #5713 and PR #5749

- Evidence: official calibration-jobs guide and GitHub issue/PR, via search snippets.
- IBM states last_update_date updates with dynamically triggered calibrations, independently of per-property benchmark timestamps.
- Issue #5713 reported that the guides disagreed on whether the per-property timestamp is the last calibration or the measurement time; PR #5749 aligns the text with "measured during benchmarking".

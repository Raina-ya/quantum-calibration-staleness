# Gate status

Status date: 2026-11-30. This document records evidence status; it does not override `docs/schedule.md`.

## Gate A — historical-data feasibility: PASSED UNDER A NO-RAW-REDISTRIBUTION POLICY

### Evidence available

- `ibm_fez`: 35/35 requested weekly snapshots returned.
- `ibm_kingston`: 35/35 requested weekly snapshots returned.
- `ibm_marrakesh`: 35/35 requested weekly snapshots returned.
- All three have distinct serialized snapshots and at least 30 usable decision cutoffs.
- IBM documentation supports historical retrieval with `backend.properties(datetime=...)` and says individual properties carry benchmark/characterization measurement times.
- The runtime client documents that the returned snapshot is the closest one older than the requested datetime.
- IBM's calibration guide distinguishes backend `last_update_date` from independently updated per-property benchmark timestamps.
- Retrieval code proves manifest `requested_at` is the exact retrospective datetime passed to the API.

Official sources:

- https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/qpu-information
- https://quantum.cloud.ibm.com/docs/en/guides/calibration-jobs
- https://github.com/Qiskit/qiskit-ibm-runtime/blob/main/qiskit_ibm_runtime/ibm_backend.py

### Release boundary

No specific official term granting redistribution of bulk historical backend-property JSON was located. This uncertainty is removed from the release path rather than interpreted as permission: raw snapshots remain local and git-ignored. The public artifact is limited to retrieval code, value-free manifests and schemas, and aggregate derived summaries. Under that boundary, historical access and analyzability are demonstrated on all three backends, so Gate A passes. This is an operational research decision, not legal advice.

## Gate B — close-prior-art reading: PASSED FOR THE SHORT-NOTE GAP

The discovery library contains 160 deduplicated abstract-screened records. Thirteen close works have structured notes and feature-matrix rows.

### Full text read

1. Das and Ghosh (2025), calibration-error misreporting.
2. Deng, Schulz, and Schulz (2025), qubit-health analytics.
3. Vishwakarma (2026), calibration-aware ranking, refresh, regret, and abstention.
4. Xu and Szefer (2023), long-term public calibration dependability.

### Relevant sections read

1. Kurniawan et al. (2024), historical calibration in error-aware compilation.
2. Larrucea (2026), winner's curse in hardware VQE.
3. Nation and Treinish (2023), calibration-scored remapping.
4. Ramôa, Santagati, and Wiebe (2025), robust statistical calibration.
5. Robertson et al. (2024), learning to rank layouts.
6. Sankaran, Karlsson, and Bientinesi (2024), ranking with ties.
7. Stein et al. (2026), calibration-conditioned FiLM decoding.
8. Tannu and Qureshi (2018/2019), variability-aware policies.
9. Tannu and Qureshi (2019), diverse mapping ensembles.

### Metadata check for the four newest notes

- Sankaran et al.: title and arXiv `2405.18259` checked against arXiv.
- Ramôa et al.: title and arXiv `2507.06941` checked against arXiv.
- Das and Ghosh: title and arXiv `2504.04285` checked against arXiv.
- Stein et al.: title and arXiv `2601.16123` checked against arXiv.

### Claim-level boundary

Relevant-section reading is not treated as full-text reading, and bibliographic inclusion alone is not scientific verification. The closest collision, Vishwakarma (2026), has now been read in full from the official 16-page open-access article (DOI `10.1088/2058-9565/aeb8eb`) and checked against pinned released code. The article establishes ranking, hardware regret, temporal repeats, and refresh; the F4 age-definition statement is explicitly an implementation-level claim because `last_update_date` does not appear in the article text. Numerical or theorem claims from other sources still require passage-level verification when introduced into the manuscript.

## Update 2026-11-30 (late) — route (b) checks

- **Gate A (terms):** passed under the no-raw-redistribution boundary above. See `docs/data_terms_memo.md` (not legal advice).
- **Backcast compatibility:** provisionally compatible for core fields, judged from documentation and development data only. See `docs/backcast_schema_compatibility.md`.
- **Gate B / kill-gate condition 2 (collision):** see `docs/collision_check_route_b.md` and `literature/collision_matrix_route_b.csv`. A public dataset (Hugging Face `phanerozoic/qiskit-calibration-drift`) already covers the three-time decomposition, per-property age, and reuse flags on the same backends. The project continues at short-note scope on the narrower F3+F4 gap; H1 is a secondary possible extension, not required for the descriptive note.

## Update 2026-12-01 — Gate B citation chase (route b)

Two rounds without classification change: round 1 targeted web search, round 2 OpenAlex forward citations of Xu & Szefer 2023 and Vishwakarma 2026. See `literature/citation_chase_route_b_2026-12-01.md`. Two new partial overlaps (a student staleness project; arXiv 2611.27507) were added to the collision matrix; neither quantifies F3 or addresses F4. The official Vishwakarma full text was subsequently obtained through the Crossref-listed IOP open-access PDF endpoint and read completely; it did not change the classification. Repeat a lightweight citation check immediately before freeze.

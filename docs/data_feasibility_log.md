# Historical-properties feasibility log

## 2026-11-30 per-property timestamp audit

Thirty-five distinct weekly `ibm_marrakesh` snapshots produced 181,183 property rows. After correcting the time axis to use the API request cutoff as decision time, the median component evidence age is about 6.11 hours and the 90th percentile is about 75.62 hours. IBM documentation distinguishes this request/decision time from `last_update_date`, which records dynamically triggered device-calibration updates; individual properties are periodic benchmark or characterization measurements with their own times.

The same audit was repeated on 35 weekly snapshots each from `ibm_fez` and `ibm_kingston`. Median component evidence ages are about 6.79 and 8.04 hours, respectively. Their 90th percentiles are about 63.06 and 54.04 hours. All three backends contain properties older than seven days and wide within-snapshot timestamp ranges. Fez and Kingston also contain small cutoff-order violations (up to about four minutes), which remain data-quality states rather than being clipped to zero. The mixed-age phenomenon is therefore not unique to `ibm_marrakesh`, although its magnitude and metric composition differ by backend.

An earlier audit incorrectly used backend `last_update_date` as the decision time. It has been superseded because historical selection acts at the requested cutoff, not at the most recent control-calibration update. The pipeline now preserves `decision_time`, `backend_calibration_time`, and `measured_at` separately, with a regression test for this distinction.

The three backends share ten metric names and the same three chronological schema regimes. `threshold` appears in the middle regime and `init_error` in the latest regime. Individual measurement timestamps are reused across multiple weekly snapshots; the maximum observed reuse is 14 snapshots on `ibm_fez`, 17 on `ibm_kingston`, and 23 on `ibm_marrakesh`. Analyses must therefore key observations by property measurement time rather than treating every requested weekly snapshot as a new measurement.

## Official-semantics check

IBM's QPU-information documentation explicitly supports `backend.properties(datetime=<datetime>)` for historical retrieval and describes each qubit property as paired with the time it was measured during benchmarking or characterization. The runtime client's documented behavior is to return the backend-properties instance whose snapshot timestamp is closest to, but older than, the requested datetime. IBM's calibration guide separately states that `last_update_date` records device-control calibration updates and changes independently of the per-property benchmark timestamps. These sources support the corrected three-time model used here.

No equally specific official statement granting redistribution of bulk historical backend-property snapshots was located. The raw JSON therefore remains local and git-ignored. Public reproducibility should initially distribute retrieval code, manifests, hashes, schemas, and derived aggregate tables only; publication of raw snapshots requires a clearer applicable term or written permission. This is a conservative project policy, not a legal conclusion.

The retrieval script assigns `requested = now - timedelta(days=7 * week)`, passes that exact object to `backend.properties(datetime=requested)`, and serializes the same value as manifest `requested_at`. Thus `requested_at` is the intended historical cutoff supplied to the API, not the later response time or an independently sampled wall-clock timestamp. The week-zero request is naturally close to the retrieval wall clock; older rows are explicit retrospective targets.

## Directional-coupler audit

Across all three local panels there are 36,960 backend-by-decision-time-by-gate-by-undirected-coupler groups for `cz`/`rzz` gate error. Every group has exactly two directional records. `different_values = 0`; the two directions therefore always report the same value in this sample. `different_times = 1,395`; these timestamp differences are retained and the older time is used conservatively. A directional value disagreement remains a hard pipeline error.

## Development extreme-event audit

The largest preliminary regret was traced to `ibm_kingston`, `cz:82,83`: between the 2026-04-20 decision snapshot and the next one, its vendor-reported gate error rose by roughly two orders of magnitude, while the best coupler at the next snapshot stayed at an ordinary level. Both directional records agree. The value is below the `1.0` unavailable sentinel, and the snapshot does not expose a per-coupler operational flag. It is retained as an extreme vendor-reported event of unknown cause; it is not by itself evidence that a selector is structurally unsafe. (Individual vendor values were removed from public files on 2026-12-01 under Gate A option (b); they remain reproducible from local retrievals.)

## 2026-11-30 — initial read-only probe

- Account configuration: saved IBM Quantum Platform Open Plan account; credential value was not printed or copied.
- Backend: `ibm_marrakesh` (156 qubits).
- Requested ages: current, 7, 30, 90, 180, and 365 days.
- Result: all six requests returned properties with distinct historical `last_update_date` values close to the requested dates.
- QPU usage: none; only backend metadata was queried.

Returned timestamps:

| Requested age | Returned `last_update_date` |
|---:|---|
| current | 2026-11-30T14:48:53+08:00 |
| 7 days | 2026-11-23T14:39:56+08:00 |
| 30 days | 2026-10-31T14:55:58+08:00 |
| 90 days | 2026-09-01T14:36:39+08:00 |
| 180 days | 2026-06-03T14:25:48+08:00 |
| 365 days | 2025-11-30T14:36:24+08:00 |

## Interpretation boundary

This establishes API accessibility and approximate historical reach for one backend and one account. It does not establish snapshot completeness, daily retention, cross-backend consistency, unchanged benchmark methodology, data redistribution rights, or correspondence with latent hardware performance.

## Next check

Run the versioned weekly feasibility probe, quantify duplicate snapshots and per-property timestamps, compare with a platform CSV, and inspect applicable data terms before committing to a public dataset.

## 2026-11-30 — weekly-history probe

- Requested 35 weekly snapshots from `ibm_marrakesh`, covering 2026-04-05 through 2026-11-30.
- All 35 requests returned successfully.
- All 35 returned distinct `last_update_date` values and distinct serialized snapshot hashes.
- Local raw size: approximately 24.1 MB.
- Raw snapshots remain git-ignored until redistribution terms and the public-data policy are resolved.

This passes the narrow API-access portion of Gate A. It does not yet pass schema comparability, per-property timestamp, terms, or cross-backend checks.

## 2026-11-30 — duplicate `ibm_kingston` 2026-11-30 raw file

`data/raw/feasibility/ibm_kingston/` holds two `2026-11-30_*.json` files of identical size. `2026-11-30_85e82c71c0a0.json` (backend update 2026-11-30T15:25:58+08:00) is the one listed in `manifest.json` and used downstream. `2026-11-30_9c7820c9a84d.json` (backend update 14:51:54+08:00) is an orphan from an earlier probe run whose manifest was overwritten by the later run. The normalizer reads only manifest-listed files, so the orphan does not appear in any processed table (verified: zero rows reference it). It is kept because raw data are append-only. The probe now renames an existing manifest to `manifest_superseded_<UTC>.json` instead of overwriting it, so future re-runs keep their provenance.

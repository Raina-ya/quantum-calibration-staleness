# Historical-properties feasibility log

## 2026-11-30 per-property timestamp audit

Thirty-five distinct weekly `ibm_marrakesh` snapshots produced 181,183 property rows. The median difference between backend update time and property measurement time is about 4.02 hours; the 90th percentile is about 27.11 hours. There are 3,668 negative differences and extreme positive differences. IBM documentation resolves the sign ambiguity: `last_update_date` records dynamically triggered device-calibration updates, whereas individual properties are periodic benchmark or characterization measurements with their own times. A property measurement can therefore occur after the latest control calibration. These differences are metadata findings, not physical-drift estimates.

The same audit was repeated on 35 weekly snapshots each from `ibm_fez` and `ibm_kingston`. Median timestamp differences were about 5.08 and 5.01 hours, respectively; all three backends contained negative differences, properties older than seven days, and wide within-snapshot timestamp ranges. The mixed-age phenomenon is therefore not unique to `ibm_marrakesh`, although its magnitude and metric composition differ by backend.

The three backends share ten metric names and the same three chronological schema regimes. `threshold` appears in the middle regime and `init_error` in the latest regime. Individual measurement timestamps are reused across multiple weekly snapshots; the maximum observed reuse is 14 snapshots on `ibm_fez`, 17 on `ibm_kingston`, and 23 on `ibm_marrakesh`. Analyses must therefore key observations by property measurement time rather than treating every requested weekly snapshot as a new measurement.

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

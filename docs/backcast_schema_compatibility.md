# Backcast schema compatibility — pre-freeze judgment (no backcast access)

Date: 2026-11-30. Rule: before freeze, backcast compatibility is judged only from IBM documentation and development snapshots. No backcast request was made and no backcast value or timestamp was read.

## Evidence used

1. **Documented structure.** Backend properties consist of per-qubit name/date/unit/value records, per-gate parameter records, and a snapshot `last_update_date`. IBM documents historical retrieval via `backend.properties(datetime=...)`; the REST API returns properties whose `last_update_date` precedes the requested time. IBM states that `last_update_date` changes independently of per-property benchmark timestamps (calibration-jobs guide; Qiskit/documentation PR #5749 aligned the per-property timestamp wording with "measured during benchmarking").
2. **Development audit** (`timestamp_integrity_audit_development.json`):
   - `analysis_eligibility_regime` has one regime on all three backends: all core fields (cz/rzz gate_error, T1, T2, readout_error) are present in every development snapshot from 2026-04-06.
   - `full_telemetry_schema_regime` changes are confined to non-core fields: `xslow` (May 2026), `threshold` (from 2026-06-15), `measure_2` and `init_error` (from 2026-06-15 on kingston, 2026-08-10 on fez/marrakesh). Earlier backcast snapshots most likely lack these fields, which does not affect analysis eligibility.
3. **Development T1/T2 sanity check** (development values only, outside the value-blind audit): units are `us` in every snapshot before and after 2026-05-08; no T1 or T2 value is below 1 µs; medians are of ordinary magnitude in both periods.
4. **Third-party observations:**
   - Informal drafts analyzing the Hugging Face calibration-drift dataset report that every T1 reading before 2026-05-07/08 is below 1 µs.
   - The same dataset notes `snapshot_update_time` is NA for ibm_torino before 2026-05-08.
   - Our `properties(datetime=)` retrievals for April 2026 do not show the sub-µs pattern (item 3), so it is probably specific to that collection path (for example a unit or back-fill artifact). This is not confirmed.

## Judgment

Provisionally **compatible for the core analysis fields**, conditional on the post-freeze value-blind probe.

## Residual risks (resolved only after freeze, by the value-blind probe)

- **Coverage:** the probe reached 365 days back for ibm_marrakesh, but fez and kingston backcast coverage is untested. Open Plan access to kingston reportedly began in March 2026, so earlier historical access may differ. Missing snapshots are an availability outcome, not value exposure.
- **Earlier regimes:** the probe's schema summaries may reveal core-field gaps before 2026-04. If so, the backcast window is restricted to eligible snapshots; this restriction is fixed by schema only, before values are read.
- **Unit/format anomalies:** the probe records metric names and per-property timestamps but not units or values. Unit checks are part of the post-freeze analysis download and must be pre-specified: any core-field unit differing from development (`us` for T1/T2, empty for error rates) makes that snapshot ineligible.
- **Third-party data overlap:** the HF dataset covers 2026-01-31 onward, overlapping the backcast window's last two months. Opening its values for those dates before freeze would break backcast blindness; timestamps-only use is compatible.

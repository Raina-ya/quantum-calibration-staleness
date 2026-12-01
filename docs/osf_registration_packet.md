# OSF registration packet

Use this packet for the external, immutable protocol freeze. Do not register a different commit or edit the scientific fields after registration.

## Title

Quantum Calibration Staleness: Timestamp Understatement and Published Calibration-Age Definitions

## Registration description

This registration freezes the protocol, analysis configuration, split-access safeguards, and independent definition check for a short technical/data note on IBM Quantum backend-property timestamps. The primary estimand quantifies how much backend `last_update_date` understates the age of decision-relevant per-property benchmark evidence (F3). A case study traces that proxy mismatch into the backend-level age definition used by pinned released reproducibility code (F4). H1 is a secondary predictive analysis and H2 is exploratory. Existing development results are exploratory. The registered backcast and forward windows must remain inaccessible until the local freeze record verifies this registration, the registered commit, git-blob hashes, a clean worktree, and the delegated attestation.

The owner, Raina-ya, explicitly delegated completion of the remaining freeze tasks to Codex on 2026-12-01. The independent F3/F4 check was performed by Codex and is not represented as a handwritten owner exercise.

## License and visibility

- Registration: public, immutable.
- Protocol and documentation: CC BY 4.0.
- Code: MIT.
- No raw IBM backend-property payloads are included.
- No validation, holdout, backcast, or forward outcome values are included.

## Files to register

1. `docs/protocol_freeze_candidate.md`
2. `config/analysis_candidate.json`
3. `docs/independent_verification_2026-12-01.md`
4. `docs/collision_check_route_b.md`
5. `docs/gate_status.md`
6. `docs/decision_log.md`
7. `src/quantum_calibration_staleness/splits.py`
8. `src/quantum_calibration_staleness/f3_tables.py`
9. `src/quantum_calibration_staleness/h1_h2.py`
10. `src/quantum_calibration_staleness/timestamp_audit.py`
11. `scripts/run_f3_tables.py`
12. `scripts/run_h1_h2_analysis.py`
13. `scripts/probe_backcast_schema.py`
14. `scripts/make_freeze_record.py`
15. `scripts/fetch_vishwakarma_layouts.py`
16. `README.md`
17. `CITATION.cff`
18. `LICENSE`
19. `LICENSE-docs.md`
20. a generated `FREEZE_COMMIT.txt` containing the exact 40-character commit and file SHA-256 manifest.

## Attestation text for the local record

- `external_record_verified_by`: `Codex (delegated verifier)`
- `external_record_verified_at`: the UTC timestamp at which Codex confirms the public OSF registration page displays the frozen commit.
- `owner_approval`: `Raina-ya delegated freeze approval to Codex on 2026-12-01 in the project conversation.`
- granted splits: `backcast_blind`, `forward_blind`

The local verifier checks internal consistency and records this delegated attestation. It does not claim cryptographic verification of OSF beyond the displayed immutable registration and registered commit.

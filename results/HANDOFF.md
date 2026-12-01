# HANDOFF — quantum-calibration-staleness (state at 2026-12-01, post-freeze, pre-blind)

Written by Claude (external reviewer, acting as executor on the owner's instruction). Every statement cites a command, file, or hash. Items marked **待人工確認** could not be verified by the agent and must not be assumed.

## 1. Current state

| Item | Value | Evidence |
|---|---|---|
| Scope | Short technical/data note: F3 primary, F4 case study, H1 secondary (no causal claim), H2 exploratory | `docs/decision_log.md` (2026-12-01 delegated decision); frozen protocol at `c5e9c7d` |
| Frozen commit | `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54` | `git cat-file -t c5e9c7d…` → `commit` |
| Local checkout | `main` at `c5e9c7d` | `git rev-parse HEAD`; `git branch --show-current` → `main` |
| GitHub | `main` = `c5e9c7d`; `blind-tooling` = `959c24c` | `git ls-remote` at 2026-12-01T02:48:36Z |
| Push time | 2026-12-01T10:45:29+08:00, both refs | `git reflog show --date=iso-strict origin/main` / `origin/blind-tooling` ("update by push") |
| Local `blind-tooling` | `959c24c` → `5b82d8a` → handoff commit (see §6); **not yet pushed** | `git log --oneline c5e9c7d..blind-tooling` |
| Freeze record | `docs/freeze_record.json` (git-ignored), SHA-256 `3dc2916bab730bbba702314d14cf3f257d0fae35d9ef972f14fdd77a7e18aae1`; grants `backcast_blind`, `forward_blind`; verified_by Codex (delegated) | file + `verify_freeze_record` |
| External record | https://osf.io/u8e4d/ | **待人工確認**: page not machine-readable (JS shell; API robots-blocked) |
| Blind data | none accessed | no `data/manifests/backcast_schema_*`, no `data/raw/*_blind`, no blind panel or projection (checked 2026-12-01 ~02:48Z and again at checklist time) |

## 2. Verified (with evidence)

1. **Freeze verification passes for both windows** on a checkout with `core.autocrlf=true` (Windows default here). 13 frozen files are checked against their git-blob hashes. On Linux defaults the verifier refuses because of CR-only differences (`git diff --ignore-cr-at-eol --stat` empty) → DEV-004.
2. **`results/` does not break the freeze:** a temporary file in `results/` → `PASS`; in `scripts/` → `REFUSED`; after cleanup → `PASS`.
3. **Tests:** repository `unittest` 59 OK, `pytest` 59 passed. Blind tooling 15 OK (`python results/blind_tooling/tests/test_blind_tooling.py`).
4. **Blind tooling matches the frozen protocol:**
   - schedules: backcast 22 Mondays 2025-11-03 → 2026-03-30; forward 8 Mondays 2026-12-07 → 2027-01-25; 07:33:42.099369 UTC;
   - hash formula identical to the frozen probe;
   - unit rule applied at snapshot × family level (fixed in DEV-007);
   - `split` labels.
5. **Fail-closed CLI behavior** (exit 5): invalid freeze record; backcast without probe; panel with nothing acquired.
6. **Deviation log is append-only:** the first 3465 bytes are identical to the published `959c24c` version. Current SHA-256 `e00ab1f5195be273bba4c8f9b047bd8892716585b097eb0d342f047590072000`.
7. **`blind-tooling` touches only `results/`** (`git diff --name-only c5e9c7d blind-tooling`) and is a fast-forward of `origin/blind-tooling` (`merge-base --is-ancestor` exit 0).

## 3. Open items

| # | Item | Who | How to close |
|---|---|---|---|
| 1 | **OSF browser check** | owner | Open https://osf.io/u8e4d/ and confirm: (a) public and not withdrawn; (b) title "Quantum Calibration Staleness: Timestamp Understatement and Published Calibration-Age Definitions"; (c) frozen commit `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54` cited; (d) ZIP SHA-256 `5900C1A58189AB7814B123D38414D4030CCFBD44706E882DA79E8825D5581E65`; (e) license shown (CC0 per Codex; DEV-002); (f) registration date/time. Record the result as a new DEV entry |
| 2 | **OSF ZIP hash** | owner | `certutil -hashfile D:\Codex\quantum-calibration-staleness_OSF_freeze_c5e9c7d.zip SHA256` should equal the value in 1(d). **待人工確認**: the file is outside the agent-accessible folder |
| 3 | **Who ran the 10:45:29 push** | owner | **待人工確認**: the reflog does not record the operator. Note it in a DEV entry |
| 4 | **Push `blind-tooling` fast-forward** | owner | `results/blind_tooling/PUSH_CHECKLIST.md`, then fill the DEV template |
| 5 | **Backcast run** | owner (needs IBM account) | §4 steps 1–3 |
| 6 | **Forward run** | owner | §4 step 4, after 2027-01-25 07:33:42 UTC (or weekly) |
| 7 | **HF timestamp replication tooling** | agent | Not yet written. Pre-specified in the frozen protocol (timestamps only). Write after blind runs and record a DEV entry before use |
| 8 | **Claims reported by Codex, not re-verified by the agent** | owner | Full-text reading of the Vishwakarma (2026) open version; Windows 59/59; OSF form steps. Treat as Codex-reported |
| 9 | Owner whiteboard check | owner | Not done by the owner (verification was delegated; DEV-005). Optional; record if done |

## 4. Windows execution steps (from `results/blind_tooling/RUNBOOK.md`)

Preconditions: `git rev-parse HEAD` = `c5e9c7d…`; `git status --short` shows only `?? results/`; tests pass (`python -m unittest discover`, `python -m pytest`, `python results/blind_tooling/tests/test_blind_tooling.py`).

1. **Probe** (frozen script), for each of `ibm_fez`, `ibm_kingston`, `ibm_marrakesh`:
   `python scripts/probe_backcast_schema.py --backend <b>`
2. **Download with hash check:**
   `python results/blind_tooling/acquire_blind_window.py --window backcast_blind --backend <b>`
   Exit 3 = mismatch → stop and record a DEV entry.
3. **Panel and analyses:**
   ```
   python results/blind_tooling/build_blind_panel.py --window backcast_blind
   python scripts/build_safe_timestamp_projection.py --split backcast_blind --panel data/processed/property_event_panel_backcast_blind.csv --freeze-record docs/freeze_record.json
   python scripts/run_timestamp_integrity_audit.py --split backcast_blind --freeze-record docs/freeze_record.json
   python scripts/run_f3_tables.py --split backcast_blind --freeze-record docs/freeze_record.json
   python scripts/run_h1_h2_analysis.py --split backcast_blind --panel data/processed/property_event_panel_backcast_blind.csv --freeze-record docs/freeze_record.json
   ```
4. **Forward:** steps 2–3 with `forward_blind` (no probe).
5. **Reporting:** keep the windows separate; no pooling with development; no new thresholds, rules, or metrics; every departure → new DEV entry.

## 5. Risks and rollback

| Risk | Detection | Response / rollback |
|---|---|---|
| HEAD moves off `c5e9c7d` before or during blind runs (any commit on `main`) | verifier `REFUSED … not the current HEAD` | Do not commit on `main` until analyses finish. If it happened by mistake and the new commit is local only: `git switch main` then `git reset --keep c5e9c7d` (keeps working files), and record a DEV entry. Never rewrite pushed history |
| Edit to a frozen file | verifier `SHA-256 mismatch` or a dirty-tree refusal | `git restore <file>`; re-run the verifier |
| CRLF false refusal on another machine | verifier lists many tracked files; `git diff --ignore-cr-at-eol` empty | Run on the Windows checkout, or set `core.autocrlf=true` for the run (DEV-004) |
| Probe/download hash mismatch | acquire exit 3; manifest entry `probe_match: false` | Stop. Keep files. Record a DEV entry. Do not re-run with a different rule |
| Corrupted or partial raw file | panel exit 4 (integrity) | Delete only that snapshot file and re-run acquire (the resume cache re-downloads only cutoffs that fail verification); record a DEV entry |
| API errors or rate limits | `status: error` entries; summary `error > 0` | Re-run later (resume skips verified cutoffs); `--retries` |
| Wrong push of `blind-tooling` | `git ls-remote` differs from expectation | Never force-push. Fix with a new commit and record a DEV entry |
| Accidental exposure of individual vendor values in public files | review before committing summaries | Summaries are aggregate by construction. If exposed, remove in a new commit and record (history purge is an owner decision) |
| OSF metadata mismatch (CC0) | DEV-002 | Cannot be edited; keep the record |

## 6. File and hash index (at handoff)

```
3dc2916bab730bbba702314d14cf3f257d0fae35d9ef972f14fdd77a7e18aae1  docs/freeze_record.json (git-ignored)
e00ab1f5195be273bba4c8f9b047bd8892716585b097eb0d342f047590072000  results/deviations.md
5fdad5febafcdde09c26a0c11fccabcdaeb9bcd8c7d83eb1cc19d4771fb27393  results/blind_tooling/common.py
06beb0faa519f3784beec28cd17be5f2c338f36c44b9cecf472023bf88d46c2b  results/blind_tooling/acquire_blind_window.py
91799350558e61c57bfcc6cb9c607abda4c64bd543531388ba8771ca5ff0091a  results/blind_tooling/build_blind_panel.py
9fa64b9aed025cf7b3f46149a7744ba6f0678f19f82fddfc7037c84c907cc9e1  results/blind_tooling/RUNBOOK.md
4e4a58525891c151abdacf20d52513977b1b99cecf700e35f6b473b4328fcfc2  results/blind_tooling/PUSH_CHECKLIST.md
0737c44cba9bfb5badb1e490a0f8a8ea62e7c8a5afeafedbfd1f6b6b38789ea9  results/blind_tooling/tests/test_blind_tooling.py
```

Commits: frozen `c5e9c7d`; `blind-tooling`: `959c24c` (pushed) → `5b82d8a` (local) → handoff commit (local; hash in `git log -1 blind-tooling`).

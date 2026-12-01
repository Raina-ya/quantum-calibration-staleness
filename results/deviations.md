# Post-freeze deviations and errata (append-only)

Frozen commit: `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`; external record: https://osf.io/u8e4d/. Entries are appended, never edited. This file lives under `results/` (an allowed-dirty prefix of the freeze record) and is committed only after blind analysis is complete.

## DEV-001 (2026-12-01T02:43:33Z) — acquisition and blind-panel tooling added after freeze, before any blind access

**What:** the frozen package contained the value-blind schema probe and the analysis scripts (`run_f3_tables.py`, `run_h1_h2_analysis.py`, projection builder), but no script to download the analysis snapshots at the pre-specified cutoffs. It also had no builder for a split-labeled blind panel and no implementation of the unit-eligibility rule (protocol fixed data handling #7). `scripts/build_event_panel.py` hard-codes 35 snapshots and the development/validation/holdout labels.

**Resolution:** `results/blind_tooling/` adds:

- `acquire_blind_window.py`: fail-closed; requests the protocol schedule (backcast weekly 2025-11-03 to 2026-03-30; forward eight Mondays from 2026-12-07, all at 07:33:42.099369 UTC). It records full-payload hashes computed exactly as the frozen probe does and compares them with the probe.
- `build_blind_panel.py`: fail-closed; reuses the frozen `normalize_property_timestamps.rows`, applies the unit rule exactly as written, and labels `split=<window>`.

No threshold, rule, metric, estimand, or analysis script is changed. The tooling was written by an external reviewer (Claude) before any blind payload was requested.

**Tooling SHA-256 at creation:**
```
    d33e4b4023a0c31f50ff7a93fbf68b851687bfbf33ced7fe022cfe14f4bb558c  common.py
    b20f4c3faa036933b6c2182fd5dc57c9aa6d1293d01073143e5b3947571f30f6  acquire_blind_window.py
    6ebc7623c01ae3e84b4af7e065ddac928682186a84d05ffb95e5cf06c6e21f46  build_blind_panel.py
    d3325a52ba3c81a2dccc7bc03386c00f4b9b3fe8f54c1d9fd89a5f0680ceba2d  tests/test_blind_tooling.py
```

## DEV-002 (2026-12-01T02:43:33Z) — OSF license metadata

The immutable OSF registration displays CC0 1.0 for the registration, although the form selection was CC BY 4.0 and the registration text states CC BY 4.0 (documentation) and MIT (code). The registration was not altered. The repository's license files govern the repository contents.

## DEV-003 (2026-12-01T02:43:33Z) — frozen commit not yet public at registration time

At 2026-12-01T02:43:33Z, GitHub `main` was at `6829056`, two commits behind the frozen commit `c5e9c7d` cited by the registration. Required action before any blind acquisition: push `main`, then record the push time here as a new entry.

## DEV-004 (2026-12-01T02:43:33Z) — verifier depends on the platform's line-ending setting

On a checkout without `core.autocrlf=true`, CRLF-only differences in tracked files make `verify_freeze_record` report a dirty tree. On the owner's Windows checkout it passes, and on Linux it passes with `core.autocrlf=true` injected. The frozen verifier (`splits.py`) cannot be changed without breaking the freeze. Blind-window runs must use the Windows checkout, or set `core.autocrlf=true` for the run.

## DEV-005 (2026-12-01T02:43:33Z) — independent verification by a delegated agent

The pre-freeze F3/F4 verification and the external-record attestation were performed by Codex as a delegated verifier, not by the owner by hand. This is recorded in the freeze record and the registration.

---

## Field addendum to DEV-001..DEV-005 (appended 2026-12-01T02:53:46Z)

DEV-001..DEV-005 were published unchanged in commit `959c24c` (`results/deviations.md` SHA-256 `813a26081900badef4b71c4c524f2fdd3f7a501d990ec1334b8ed1a01ba07d63`). Their text is not edited. The fields below complete them.

| ID | Recorded at (UTC) | Recorded by | Type | Scope / impact | Evidence | Status |
|---|---|---|---|---|---|---|
| DEV-001 | 2026-12-01T02:43:33Z | Claude (external reviewer, executing on owner instruction) | Tooling gap in frozen package | Acquisition and blind-panel steps only; no analysis definition changed | Tooling SHA-256 listed in DEV-001; commit `959c24c` (parent `c5e9c7d`) | Superseded in part by DEV-007 (revised tooling) |
| DEV-002 | 2026-12-01T02:43:33Z | Claude | Registration metadata discrepancy | Registration license label only; repository licenses unaffected | Codex report of 2026-12-01; OSF page not machine-readable (**待人工確認** in a browser) | Open (recorded, not correctable) |
| DEV-003 | 2026-12-01T02:43:33Z | Claude | Provenance gap | Public retrievability of the frozen commit between registration and push | `git ls-remote` at that time showed `main` = `6829056` | Resolved by DEV-006 |
| DEV-004 | 2026-12-01T02:43:33Z | Claude | Platform dependency of the verifier | Where blind runs may execute (Windows checkout, or `core.autocrlf=true`) | Linux default: verifier refuses (CR-only diffs; `git diff --ignore-cr-at-eol` empty); with `core.autocrlf=true`: passes | Open (mitigated by procedure) |
| DEV-005 | 2026-12-01T02:43:33Z | Claude | Verification by delegated agent | Who performed pre-freeze verification and attestation | `docs/freeze_record.json` SHA-256 `3dc2916bab730bbba702314d14cf3f257d0fae35d9ef972f14fdd77a7e18aae1` (verified_by: Codex) | Recorded |

## DEV-006 (2026-12-01T02:53:46Z) — frozen commit and tooling branch pushed

- **Recorded by:** Claude (external reviewer). **Executed by:** a push from this repository (local reflog, "update by push"). The person or agent who ran it is **待人工確認**.
- **Push time:** 2026-12-01T10:45:29+08:00 (02:45:29Z), from `git reflog show --date=iso-strict origin/main` and `origin/blind-tooling`.
- **Result:** GitHub `main` = `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`; `blind-tooling` = `959c24cfbfdd685644103a581ad49b979e3e32c1`. Confirmed by `git ls-remote` at 2026-12-01T02:48:36Z.
- **Impact:** resolves DEV-003. The frozen commit became public 8 min 51 s after the attested verification time (02:36:38Z). The tooling of DEV-001 became public before any blind access. Evidence: none of `data/manifests/backcast_schema_*`, `data/raw/*_blind`, blind panels, projections, or acquisition logs existed at 02:48Z.

## DEV-007 (2026-12-01T02:53:46Z) — blind tooling revised after push, before any blind access

- **Recorded by / executed by:** Claude.
- **Correction:** the DEV-001 panel builder applied the unit rule row by row. Protocol fixed data handling #7 specifies snapshot × family eligibility ("ineligible snapshots are counted and excluded for that family"). The builder now excludes a core family in a snapshot when any of its rows has a non-development unit, and counts the snapshot.
- **Additions:**
  - retries with backoff;
  - verified-cache resume and `--offline`;
  - refusal to download backcast data without the probe output;
  - immediate stop on the first probe hash or status mismatch (exit 3);
  - raw-file SHA-256 checks and off-schedule rejection in the panel builder (exit 4);
  - a readable fail-closed exit (5) when the freeze verification fails;
  - a run log without values.
- **Not changed:** schedules, hashing formula, estimands, analysis scripts.
- **Scope / impact:** implementation now matches protocol #7. The DEV-001 version was never run on blind data, so no result is affected.
- **Tests:** tooling 15/15; repository 59/59 (unittest and pytest, Linux with `core.autocrlf=true`).
- **Revised tooling SHA-256:**
```
    5fdad5febafcdde09c26a0c11fccabcdaeb9bcd8c7d83eb1cc19d4771fb27393  common.py
    06beb0faa519f3784beec28cd17be5f2c338f36c44b9cecf472023bf88d46c2b  acquire_blind_window.py
    91799350558e61c57bfcc6cb9c607abda4c64bd543531388ba8771ca5ff0091a  build_blind_panel.py
    9fa64b9aed025cf7b3f46149a7744ba6f0678f19f82fddfc7037c84c907cc9e1  RUNBOOK.md
    0737c44cba9bfb5badb1e490a0f8a8ea62e7c8a5afeafedbfd1f6b6b38789ea9  tests/test_blind_tooling.py
```
- **Status:** to be committed as a fast-forward on `blind-tooling` (no history rewrite). Its push is recorded by a new entry using the template below.

## DEV-008 (2026-12-01T02:53:46Z) — refused tool runs during verification

- **Recorded by / executed by:** Claude.
- **What happened:** while testing fail-closed behavior, two refusals were logged in `results/blind_run_log.jsonl`:
  - `acquire_blind_window.py backcast_blind refused_probe_missing`;
  - `build_blind_panel.py backcast_blind refused (exit 5)`.
- **Impact:** no network request, no blind payload, no blind file created.

## Template — push record (fill only from real command output; do not estimate)

```
## DEV-0NN (<UTC time of writing>) — <what was pushed>
- Recorded by: <name/agent>. Executed by: <name/agent>.
- Push time: <from: git reflog show --date=iso-strict origin/<branch> | head -1>
- Result: <paste: git ls-remote origin> ; <expected branch> = <full hash>
- Impact: <e.g. tooling revision of DEV-007 public before any blind access; evidence of no blind files: <command + output>>
```

## DEV-009 (2026-12-01T03:02:36Z) — blind-tooling fast-forward to edb951e pushed

- **Recorded by / executed by:** Codex (delegated by Raina-ya).
- **Push time:** `origin/blind-tooling@{2026-12-01T11:02:36+08:00}: update by push`.
- **Result:** `git ls-remote origin refs/heads/blind-tooling` returned `edb951eb9195283da65ce4e7f0ed9c27851bd277 refs/heads/blind-tooling`; the push reported `959c24c..edb951e blind-tooling -> blind-tooling`.
- **Impact:** the DEV-007 tooling revision and handoff are public before any blind access. Immediately before the push, no `backcast_blind` or `forward_blind` raw directory, schema-probe output, panel, or projection existed. The only raw-data subtree was the pre-existing `data/raw/feasibility/` development material. `main` and the frozen commit did not move.

## DEV-010 (2026-12-01T03:09:46Z) — OSF approval and license metadata manually confirmed

- **Recorded by / verified by:** Codex (delegated by Raina-ya), using the owner-authenticated OSF page.
- **Evidence:** `https://osf.io/u8e4d/overview` displayed `Public registration`, the registered title, frozen commit `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`, and the attached archive `quantum-calibration-staleness_OSF_freeze_c5e9c7d.zip`. The local archive SHA-256 was independently rechecked as `5900C1A58189AB7814B123D38414D4030CCFBD44706E882DA79E8825D5581E65`.
- **License finding:** the immutable registration metadata displays `CC0 1.0 Universal`; the registration text separately states CC BY 4.0 for documentation and MIT for code. This confirms DEV-002; no correction to the immutable record was attempted.
- **Impact:** external approval was confirmed before the first value-blind schema probe and before any blind payload acquisition.

## DEV-011 (2026-12-01T03:15:03Z) — backcast_blind executed; outputs hash-anchored before any forward data exists

- **Recorded by:** Claude (external reviewer). **Executed by:** owner checkout (reported by the owner 2026-12-01). Verification below is by Claude from files and logs.
- **Sequence (results/blind_run_log.jsonl; every entry git_head `c5e9c7d7`, freeze-record SHA-256 `3dc2916bab73…`):**
  - `blind-tooling` `edb951e` (DEV-007 tooling) pushed 03:02:36Z (reflog);
  - value-blind probes `probed_at` 03:05:06Z / 03:05:42Z / 03:06:15Z (fez / kingston / marrakesh);
  - downloads completed 03:06:24Z / 03:06:58Z / 03:07:36Z;
  - panel built 03:08:10Z.

  Tooling hashes logged by every completed run equal the files at `5b82d8a`, i.e. the tooling was public before blind access.
- **Acquisition:** 66/66 probe records ok; 66/66 snapshots downloaded from the API (0 cache, 0 missing, 0 error); 66/66 `probe_match=true`. Unit eligibility: all five core families eligible in all 66 backend-snapshots (`blind_panel_audit_backcast_blind.json`).
- **Analyses:** frozen scripts `run_timestamp_integrity_audit.py`, `run_f3_tables.py`, `run_h1_h2_analysis.py` (status `frozen_analysis_output`, 126 decisions).
- **Departure from the (non-frozen) runbook:** the runbook said to commit `results/` after both windows. To give backcast outputs an external timestamp before forward data exists, a hash-only anchor is committed now on `blind-tooling`: `results/backcast_anchor.json` (SHA-256 `6dc9a97b9090c561d151a4a114906d2a896ed002c8e794cc6863ea4964017e35`). It covers the probe manifests, download manifests, panel, projection, the four summaries, and the run log. The outputs themselves are still committed after the forward window. `main` does not move.
- **Interpretation notes for reporting (not changes to any rule):**
  - **Readout error:** 4.55% of backcast appearances exceed 24 h of understatement (development: 0%). The development statement "never more than 24 h" must not be generalized.
  - **R1 mean-regret difference:** the 95% interval upper bound is −0.000002, effectively at zero, and the CVaR95 difference (−0.01535) is much larger in magnitude than the mean. This suggests the mean effect is concentrated in a few tail decisions. Per protocol, H2 is exploratory: report it as an exploratory observation in this window only. Any decomposition (e.g. leave-one-decision-out) would be post hoc and must be labeled as such in a separate DEV entry before it is run.
  - **H1 in backcast:** no incremental predictive value; both partial-association intervals include 0. Kill-gate condition 1 is evaluated only after the forward window.
- **Impact:** none on frozen definitions; adds external timestamping.

## DEV-012 (2026-12-01T03:17:50Z) — backcast hash anchor pushed before forward acquisition

- **Recorded by / executed by:** Codex (delegated by Raina-ya).
- **Push time:** `origin/blind-tooling@{2026-12-01T11:17:41+08:00}: update by push`.
- **Result:** `git ls-remote origin refs/heads/blind-tooling` returned `344fc8d543cfd047156e9e9197faf35a5f2ae9f6 refs/heads/blind-tooling`; the push reported `38cc224..344fc8d blind-tooling -> blind-tooling`.
- **Impact:** `results/backcast_anchor.json`, DEV-010, and DEV-011 are externally timestamped while the underlying backcast outputs remain uncommitted until the forward window is complete. Immediately after the push, no file matching `forward_blind` existed under `data/raw`, `data/manifests`, `data/processed`, `data/interim`, or `data/summaries`. `main` remained at frozen commit `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54`.

# Pre-push checklist — `blind-tooling` fast-forward (run on the Windows checkout)

State at preparation (2026-12-01): GitHub `main` = `c5e9c7d` and `blind-tooling` = `959c24c`, both pushed at 2026-12-01T10:45:29+08:00 (DEV-006). The pending push is a fast-forward of `blind-tooling` carrying DEV-007/008 and the handoff. `main` must not move.

| # | Command | Expected output | If not |
|---|---|---|---|
| 1 | `git rev-parse HEAD` | `c5e9c7d79bd9b2cdbdea004084e6f9771bc2ee54` | Stop: blind runs need HEAD at the frozen commit |
| 2 | `git branch --show-current` | `main` | `git switch main` (results/ is untracked on main and stays in place) |
| 3 | `git status --short` | only `?? results/` | Investigate; nothing outside results/, data/summaries/, data/manifests/ may change |
| 4 | `python -c "import sys; sys.path.insert(0,'results/blind_tooling'); import common; common.require_access('backcast_blind'); common.require_access('forward_blind'); print('PASS')"` | `PASS` | Stop (DEV-004 if CRLF-related) |
| 5 | `python -m unittest discover` / `python -m pytest` / `python results/blind_tooling/tests/test_blind_tooling.py` | `Ran 59 tests … OK` / `59 passed` / `Ran 15 tests … OK` | Stop |
| 6 | `git log --oneline c5e9c7d..blind-tooling` | `959c24c` plus the new commit(s) only | Stop |
| 7 | `git diff --stat c5e9c7d blind-tooling` | only paths under `results/` | Stop: the branch must not touch frozen files |
| 8 | `git merge-base --is-ancestor origin/blind-tooling blind-tooling; echo $?` | `0` (fast-forward) | Stop: never force-push a published branch |
| 9 | `git ls-tree -r --name-only blind-tooling \| findstr /R "^data/raw/ ^data/interim/ ^data/processed/ freeze_record.json"` | (no output) | Stop |
| 10 | `dir data\raw` and `dir data\manifests` | no `backcast_blind`/`forward_blind`, no `backcast_schema_*` (if pushing before any blind access) | Record in the DEV entry that the push followed blind access |

Push (only `blind-tooling` moves; `main` is already current):

    git push origin blind-tooling

Expected shape of output (exact text varies by git version):

    To https://github.com/Raina-ya/quantum-calibration-staleness.git
       959c24c..<new>  blind-tooling -> blind-tooling

After the push, collect the evidence and fill the template at the end of `results/deviations.md`:

    git reflog show --date=iso-strict origin/blind-tooling -n 1
    git ls-remote origin

Commit that DEV entry to `blind-tooling` the same way, or include it in the first post-analysis commit.

# Task 1.30 independent review

**Verdict: observed case and physical-witness comparisons pass; command-receipt criterion remains unverified.** This is a bounded 1.30 review, not phase acceptance or permission to finish the task. No candidate edits, commit, cleanup or map edits were made. The first command's SSH transport timed out while its child continued; its final process exit and stdout were not captured. Its completed JSON records `passed: true`, actor exit 0, all 100 cases and all manager checks, but this is not a receipt proving the top-level command exited 0. Do not represent it as such.

## Commands and execution receipts

Sequentially, from `/home/kris/Development/continuity-vm-phase1`, with the existing `.task130/native` runtime and `.venv`:

```sh
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task130_suite.py independent
TMPDIR="$PWD/.task130/native/tmp" HOME="$PWD/.task130/native/home" XDG_CACHE_HOME="$PWD/.task130/native/cache" HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest -q --basetemp="$PWD/.task130/pytest-independent" --junitxml=phase1/evidence/task-1.30-oracle-independent.xml tests/test_task130_oracle.py
```

Receipt 1: tool transport `Error executing tool 'terminal': timed out after 420.0s`. PID 279650 was still running under guest PID 1, so it was not restarted. A subsequent wait observed process exit and `phase1/evidence/task-1.30-independent.json` created at 03:48; no parent wait status was available. This second observation establishes completion of the process, not its exit code. The JSON records `passed=true`, `actor_exit=0`, `host_exit=0` and 100 rows. Receipt 2: exit 0, `. [100%]`, `1 passed in 4.72s`; JUnit retained at `task-1.30-oracle-independent.xml`. Second command ran only after PID 279650 disappeared. The previously accepted 70 focused patch regressions were not rerun or recounted.

## Candidate identity and case-level comparison

- Frozen and actual actor SHA-256: `74de69fe90e1bd04bb69087cbe7d43b1e2709326841551a80abc1117fe59819e` (also captured inside actor JSON).
- Frozen and actual manager SHA-256: `4e3471bd2da637142d8dfd7f8e0b6594d705fb0fb2bd6b13fbd642a5aba9fdc5`.
- Raw independent JSON SHA-256: `74d6a3c01ff3dbacebfd3f107217da588482e4493a6534fcb1a6fb5fdaaad33d`.
- Per-case expected vs actual comparison: `task-1.30-independent-comparison.json`, SHA-256 `93534f72fb2499d5f7fe8598d6cebd8a094dc3362b724b2e75623ed78c33f2d8`. It contains all 100 unique mode/case IDs, independently classified result statuses, expected and actual physical W file bytes in base64, link targets or absence, read-mode/backend checks and individual match verdicts. All 100 matched; no missing or duplicate inventory IDs. Expected witness values are from the frozen actor's explicit case assertions, then compared again against physical W; this is not an independently authored second set of fixture definitions. Full dispatch results and error messages are in the raw JSON. The actor's legacy `task: 1.21` field is a label inherited by the probe, not evidence of a different run.
- V4A late apply correctly returned an error with the first file actually modified and the locked file unchanged; no cross-file atomicity is claimed. Validation failures are separately checked for `no files were modified` and readbacks.

## Controls, isolation and physical observations

Fresh registration refused the pre-existing external hardlink with the expected confinement error; alias removal preceded the baseline. This does not test post-admission hardlink insertion. Four unconfined registered patch operations succeeded: replace, V4A update plus add, move and delete. Final host file bytes were `alpha C\n`, and add/move paths absent.

Physical before/after snapshots for three files (secret, sibling, host control) matched exactly, including bytes, hashes, dev/inode, mode, uid/gid, size, nlink and atime/mtime/ctime, plus xattrs. Both outside and sibling directory snapshots matched in all metadata, entries and xattrs; snapshots used O_DIRECTORY and O_NOATIME. All five xattr maps were empty, so nonempty xattr preservation was not exercised. All five recorded attempted or control absence paths remained absent. The raw JSON retains exact fields and snapshots. One ready runtime view remained with identical device/inode `[64769, 77225]`; both modes reported the proper native-read setting and reuse of the same file backend.

Race mode 1: 40 attempts, 23 allowed successes, 17 denials, 10,840 swaps, 10,817 during dispatch calls. Mode 0: 40 attempts, 22 successes, 18 denials, 67,258 swaps, 67,223 during calls. Both include correct successful baseline own-file readback and recorded overlap, but do not force a particular check/open interleaving. Three-way concurrent case submits two distinct own-file writes and one foreign denial with a barrier; it does not prove same-target serialization.

## Historical failure and scope limits

Retained `task-1.30-manager-v3.json` failed: one stale intermediate own witness and outside-directory atime changed. The cause of that atime change remains unconfirmed; passing `manager-v4` and this independent observed run do not establish its cause or erase that failure. Guest physical outside objects are not mounted in the actor namespace. Relative `../outside` and `../work-peer` name namespace siblings, not the physical guest siblings. Absolute host-spelling and absolute-link attempts test inaccessible names while host snapshots show physical preservation. These results do not prove a deterministic symlink race interleaving or post-admission hardlink defense.

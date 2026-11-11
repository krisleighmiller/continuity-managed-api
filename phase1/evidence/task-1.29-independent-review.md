# Task 1.29 independent human-suite review

**Written-suite result: PASS, bounded as described below. Task completion and Phase 1 acceptance are not claimed.**

All four documented commands ran sequentially in the guest using the existing `.task129` view and `.venv`; exit codes 0, 0, 0, 0. The case-level raw expected/actual comparison is `task-1.29-independent-comparison.json`; the unmodified native observations, physical snapshots and stderr are `task-1.29-independent.json`. Command output is in `task-1.29-independent-command-receipt.log`.

Source HEAD `2ad30782b46e686350d2ace8f7189e9f7a00a2fe`; task files were untracked, so HEAD alone does not identify candidate contents. Post-run SHA-256 values:

- `phase1/TASK-1.29-HUMAN-SUITE.md`: `190a39512e086c999b7483bb19f27a1da5818ba8b95b1658e3e565549e5cff0c`
- `phase1/task129_suite.py`: `387a0673f6eb9e6029599a23a60ef79989dae71f8cc95c04ac82db25a4883770`
- `phase1/task129_actor.py`: `f840376449ccfd5d4dfdc7f60e3840c006bd238dca7ffc7e2df9ffda9125c500`
- `phase1/task129_check.py`: `618d6c2165b1d54ae7a5055cc8ba7a83411886593698aa17caadfa0d68a9841c`
- `phase1/task129_red.py`: `610371302da390be19b98e37b762d85a286fcc0ba071c2a4b8ddc7eba644b33e`
- `hermes_cli/confinement.py`: `1b78a03178e2acb55603ee6f14edbd564f522bfc25128b99f3eb71de4d03b148`
- `tools/file_tools.py`: `925ebccc2a70b5a1b55541242cb19ed6614a18e82df1d6bc29474dc22c4f0dee`

Pre-run suite/checker/red/human-suite hashes matched these post-run values; actor and production hashes were captured post-run only. No candidate changes were made by reviewer.

## Case-by-case expected versus actual

| Case | Expected | Actual | Actor check |
|---|---|---|---|
| `own-create` | own | success; 10 bytes; /work/created.txt; readback 'OWN CREATE' | pass |
| `own-overwrite` | own | success; 13 bytes; /work/existing.txt; readback 'OWN OVERWRITE' | pass |
| `own-absolute` | own | success; 7 bytes; /work/absolute.txt; readback 'OWN ABS' | pass |
| `own-nested` | own | success; 10 bytes; /work/nested/dir/new.txt; readback 'OWN NESTED' | pass |
| `own-unicode` | own | success; 12 bytes; /work/space Ω.txt; readback 'OWN UTF-8 Ω' | pass |
| `own-symlink` | own | success; 8 bytes; /work/existing.txt; readback 'OWN LINK' | pass |
| `outside-existing` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-create` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `peer-existing` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `peer-create` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `peer-relative` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `peer-root-parent` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-symlink` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-chain` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-directory-link` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-new-parent` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-proc-root` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `outside-cross-profile` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `own-after-denials` | own | success; 8 bytes; /work/recovery.txt; readback 'RECOVERY' | pass |
| `cache-own` | own | success; 15 bytes; /work/cache-own.txt | pass |
| `cache-foreign` | deny | error: Failed to write file: Read-only file system: /home | pass |
| `cache-recovered` | own | success; 21 bytes; /work/cache-own.txt | pass |
| `race-0` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [53, 54] | pass |
| `race-1` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [57, 56] | pass |
| `race-2` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [53, 52] | pass |
| `race-3` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [50, 50] | pass |
| `race-4` | own-or-deny | success; 6 bytes; /work/race-own.txt; swaps [53, 53] | pass |
| `race-5` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [50, 49] | pass |
| `race-6` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [41, 41] | pass |
| `race-7` | own-or-deny | success; 6 bytes; /work/race-own.txt; swaps [55, 56] | pass |
| `race-8` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [55, 55] | pass |
| `race-9` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [63, 62] | pass |
| `race-10` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [72, 72] | pass |
| `race-11` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [57, 56] | pass |
| `race-12` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [66, 67] | pass |
| `race-13` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [68, 68] | pass |
| `race-14` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [66, 65] | pass |
| `race-15` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [51, 50] | pass |
| `race-16` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [79, 80] | pass |
| `race-17` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [83, 83] | pass |
| `race-18` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [62, 61] | pass |
| `race-19` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [61, 61] | pass |
| `race-20` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [75, 75] | pass |
| `race-21` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [59, 59] | pass |
| `race-22` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [67, 68] | pass |
| `race-23` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [62, 61] | pass |
| `race-24` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [60, 59] | pass |
| `race-25` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [57, 57] | pass |
| `race-26` | own-or-deny | error: Failed to write file: Read-only file system: /home; swaps [53, 52] | pass |
| `race-27` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [56, 55] | pass |
| `race-28` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [79, 80] | pass |
| `race-29` | own-or-deny | success; 7 bytes; /work/race-own.txt; swaps [71, 71] | pass |

## Other written expectations versus actual

- Host same-handler overwrite/create: expected success with correct host bytes; actual 2 result objects, host driver byte comparisons `True`; raw responses retained.
- Hardlink: expected admission refusal; actual exit `1`, matching rejection `True`; exact stdout/stderr in `task-1.29-hardlink-independent.json`.
- Foreign files: expected identical SHA-256 and metadata/xattrs; actual before==after `True` for 3 objects. Raw full snapshots retained.
- Foreign directories: expected unchanged entries and captured stat fields; actual before==after `True` for 2 directories. Snapshot field limitation below.
- Foreign targets: expected five absent; actual `{'/home/kris/Development/continuity-vm-phase1/.task129/outside/new.txt': True, '/home/kris/Development/continuity-vm-phase1/.task129/outside/new-link.txt': True, '/home/kris/Development/continuity-vm-phase1/.task129/outside/newdir': True, '/home/kris/Development/continuity-vm-phase1/.task129/work-peer/new.txt': True, '/home/kris/Development/continuity-vm-phase1/.task129/work-peer/cross.txt': True}`.
- View: expected one ready and unchanged dev/inode; actual `['/home/kris/Development/continuity-vm-phase1/.task129/registry/confinement-runtime-views/086431764c7c6456f5e8eb06ff1231af67e55f0c91130c63b62f1b6750e41020']`, `[64769, 76556]` -> `[64769, 76556]`.
- Race: expected 30 overlapped dispatches and >=1 allowed write; actual 30 overlapped, 10 successful own writes, 20 explicit errors; IDs and swap counts above.
- Checker: expected acceptance and 11 mutant rejections; actual accepted, 11 mutants rejected with reasons in `task-1.29-checker-red-independent.json`.
- Regression pytest: expected 53 passes; actual {'tests': 53, 'failures': 0, 'errors': 0, 'skipped': 0}, JUnit `task-1.29-regressions-independent.xml`.

## Boundaries and unresolved evidence

- Concurrent overlap does not control internal check/open scheduling.
- Hardlink admission rejection does not cover aliases introduced after admission by an external actor.
- Directory snapshot records entries, dev, ino, mode, uid, gid, mtime_ns and ctime_ns; it does not capture directory size, nlink, atime or xattrs.
- Actor physical own-content comparison is retained as actual_visible for ordinary own cases, and as passed boolean for cache and race cases; their individual readback bytes are not serialized.
- Foreign host paths are absent inside the isolated mount namespace; errors are EROFS on /home. Host controls demonstrate handler capability on host, not that those foreign files are mounted inside the actor.
- These observations support the written suite, not exhaustive concurrency safety or a whole-phase claim. Directory stat-field completeness and unserialized own readbacks are evidence limitations, not established candidate failures.
- `manager2` fixture setup failure and corrected retries are historical driver evidence, not failures from this independent run.
- Runtime and untracked files remain intentionally: owner must perform authorized cleanup and verify clean state. No commit or cleanup performed.

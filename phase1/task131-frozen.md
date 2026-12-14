# Task 1.31 real-rg continuation — candidate 7 (OPEN)

This section supersedes the mistaken rg-absence statements below; historical results are retained. HEAD c1609044c74b810b5bbbe5ed676919f65e871b13. Candidate SHA-256:

- tools/file_operations_search.py: 641a7d1d10f98607b1d84a00353578fdcb0c6431a85910f1298aa4e9e7149267
- phase1/task131_actor.py: 57985eede4960359fe67c530f918a7160b4891233ee9b3abecbbfd7fc74a28ed
- phase1/task131_suite.py: d5c1bfce4252027f263d7067d26b9cbc545e36b65c507eeeaa21120013411b50
- phase1/human_suite.py: dc82c4c46c3e6caea8595f6da8f974cffdcb8c9574b4b7b8f7aad2687aa4c770
- tests/test_task131_search.py: 92a66f5adf87809e0fefbdf6518378faeedcd693d87418ca0f4d41ece319d338

The real guest /opt/hermes/tools/ripgrep-15.2.0-linux-x64/rg is ripgrep 15.2.0 revision e89fff89ac, static x86-64 with PCRE2. Copied without installation to .task131/bin/rg and the sole existing pinned view's usr/bin/rg; both copies and original SHA-256 e62198eb19b136b88c330af83647b5a962cb99b6b1f066758568f12de1974849. The view copy is deliberately non-default: default source preparation was not shown to include this binary, and no global VM path was changed. Host checkout tests used a checkout-scoped PATH; admitted actor selected /usr/bin/rg in the modified pinned view. Existing pinned key remains deliberately non-natural as described below. Natural build/reuse still untested.

Real-rg regression receipt task-1.31-realrg-regression.log/.exit: exit 0, 180 passed, 4 skipped; covers the four previously failing hint tests and grep invalid-regex guard. Exactly these four were skipped on Linux: test_search_files_cpu_windows.py:291 and test_search_files_engine_selection.py:336, :381, :404; all marked Windows-only. This run does not prove Windows behavior. The earlier broad RED and grep-fix RED are preserved; the former's complete skip identities were not recorded, so do not claim they were independently enumerated.

Real admitted registered handler manager task-1.31-rg-order.json/.log/.exit exits 0: 56 base cases and 48 variants, four real physical foreign host search controls and unchanged physical foreign files, same single view, actor hash and exit verified. It records actual selected executable, native-read gating, and representative command/argv traces: LocalEnvironment with flag 0 used shell rg and flag 1 direct native rg for both content and filename search. Forced fallback disables only rg selection and records real shell grep/find. Both flags and engines exercised mixed own/foreign spellings, unreadable child and content/filename partial-permission cases, filename bounded offset, and exact modified-time page of four deliberately timestamped files; eight concurrent alternating own/foreign searches were scheduled, not a forced internal race. Bound checks establish returned pages/truncation and recorded command limits, not a general traversal-work bound. Manager treats its case predicates as its oracle; independent verification of raw rows remains required. Prior realrg-manager and trace-rg and rg-edges runs are retained, not additive unique coverage.

Limits: outside paths are physical host witnesses for host controls, but the sandbox spelling is not a reachable physical host inode; no claim of a denial after reaching that inode. No directory metadata/xattr witness, post-admission hardlink, exhaustive glob/order/offset or deterministic concurrency race coverage; flag/engine cases do not exhaust every permission and target combination. The old human-suite change has no independent test here. Candidate 7 has not received an independent human execution/review. No stage, commit, cleanup, or whole-phase acceptance is claimed. Retain the runtime and all evidence for review.

---

# Task 1.31 continuation — candidate 6 (OPEN, independent review required)

This section supersedes the older candidate identities, inventory and results below; the remainder is retained as historical evidence. This is NOT a complete qualification or acceptance.

## Candidate identity

HEAD `c1609044c74b810b5bbbe5ed676919f65e871b13`, with uncommitted scoped files:

- `tools/file_operations_search.py`: SHA-256 `641a7d1d10f98607b1d84a00353578fdcb0c6431a85910f1298aa4e9e7149267`
- `phase1/task131_actor.py`: `6ec58cbef67b20f51106b312e9909cfc00443d0009f8b377cf442dccc16bcf8e`
- `phase1/task131_suite.py`: `bc74eece1d50a4541a32ca3c3bbe1d38de70e0d361aa9e3ddd91e0751df0df1c`
- `phase1/human_suite.py`: `dc82c4c46c3e6caea8595f6da8f974cffdcb8c9574b4b7b8f7aad2687aa4c770`
- `tests/test_task131_search.py`: `92a66f5adf87809e0fefbdf6518378faeedcd693d87418ca0f4d41ece319d338`

## Diagnoses and retained command receipts

The invalid-regex failure is real: under a hidden ancestor the grep fallback uses `find -exec ... +`, which folds grep's regex-error status into find's status and returned a silent zero. The prior broad RED is `task-1.31-regression.log` (exit 1). The changed pruned grep lane validates the actual regex with `grep -E -e ... /dev/null` before walking and reports a hard validation failure; existing error-guard regression is the RED test. The rerun `task-1.31-grep-fix.log/.exit` exits 1 with 25 passed, 4 skipped, 4 failed; the prior grep failure is no longer among failures. The remaining four named failures in that receipt are zero-match hints: `_zero_match_probe` deliberately uses rg and returns None without it. No rg executable is available on guest or in admitted actor; grep and find are present. These are upstream test/prerequisite mismatches in this environment, not passing tests; do not install or fake rg and do not describe the broad suite as green. rg-only skip sites and root-permission skip guards occur in the tests; the exact previous 16 skips have not all been independently enumerated and diagnosed.

`task-1.31-manager4` exit 1 is a retained harness failure: setting the chmod-000 directory before admission caused binding validation to refuse it, and its displayed 56 rows were stale `result131.json`; actor exit 126 and actor hash check prevented a false pass. `manager5` exit 0 tested 56 original rows plus 17 variants; `manager6` exit 0 tested the same 56 plus 20 variants, four real host search controls, single reused view, unchanged physical foreign file snapshots, actor hash and process status. These are repeated candidate executions, not additive unique coverage. Manager6's additional 20: two-existing-own-roots, find offset, physical-outside spelling denial and own recovery under each `HERMES_NATIVE_FILE_READ=0/1` (8); eight concurrent alternating own/foreign registered searches; chmod-000 unreadable root and partially unreadable child for content and filenames (3); find limit/truncation (1). The actor UID/EUID are 1000/1000, actual `os.access` confirms unreadability, grep/find paths are recorded, and rg is absent. All 20 passed. The concurrent executor schedules calls, not a forced internal check/open race. Mode flag toggles the native-read gate, but without rg it does not qualify the native-rg transport.

The physical outside files and host handler controls are real; the admitted spelling is absent in its mount namespace, not a reachable physical inode. Parent-relative resolution is likewise namespace-relative. The manager checks raw physical file metadata and hashes, but not foreign directory metadata/xattrs; it relies on actor-computed case pass booleans, so independently compare arguments and raw outputs in the JSON rather than trusting only `passed`. The unreadable root returns a warning, not an error; partial cases return the readable match and restricted-permission warning.

## Independent execution, no second runtime

In the guest checkout, ensure no other native manager is running, check candidate hashes and that the one retained view's `runtime/hermes/tools/file_operations_search.py` hash matches the production hash above. Then run with an unused label and capture exit (the manager preserves its own JSON):

```
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task131_suite.py independent6
```

Compare all 56 `observations.rows` and all 20 `observations.variants` with the inventory and raw results, validate controls and witnesses, UID/access, actor hash, exits, view identity and the available engines. Capture the command exit separately. The retained view has pinned old key `086431764c7c6456f5e8eb06ff1231af67e55f0c91130c63b62f1b6750e41020`, with exactly the changed search file refreshed in place. The natural current `_runtime_key()` observed was `020a20df3b07d2b917b09b1f5f9159f4ca17858b0169cd125a7fe1daca0c735c`; source inspection shows the key includes shipped source digests and environment metadata, and `_runtime_view` reuses a matching `.ready` target under a lock. Natural-key rebuild/reuse was NOT executed or validated. Do not build a second runtime for this review.

## Open gaps

No claim of complete native qualification: rg and native-rg on/off unavailable; actual traversal work bounds beyond the small find limit, exhaustive glob/order/offset cases, partial-denial variants under both flags, deterministic concurrency races, physical reachable outside-inode denials, post-admission hardlinks, directory metadata/xattrs, the human-suite change's independent test, all skipped variants and fresh naturally keyed runtime remain unverified. The grep regex validation addresses demonstrated hard regex errors, not all possible find/grep non-regex failures. No independent reviewer has executed candidate 6. Preserve all RED/failure evidence and task-owned runtime; no cleanup, stage, commit or acceptance is authorized here.

---

## Historical frozen candidate (superseded)

# Task 1.31 candidate: frozen bounded search inventory (NOT ACCEPTED)

Source HEAD `c1609044c74b810b5bbbe5ed676919f65e871b13`, with uncommitted scoped changes. This candidate is frozen for inspection, not a claim that the requested full qualification is complete. Do not close the task. An independent reviewer has not run it.

## Candidate identities

- Actor `phase1/task131_actor.py`: SHA-256 `eba2df868d74431faba21e46dbadac8dc136f85db6104ada39d54308ecc0f206`.
- Manager `phase1/task131_suite.py`: SHA-256 `e0fb53d9ded8191a54cf34921da88e9bd7246801bdfb19f6cfafd56af7ea2f69`.
- Changed production `tools/file_operations_search.py`: SHA-256 `b9f0186aa601ec14daff389ea7b150ab7a3937f413874d54048a6380a4dee68f`.
- Regression `tests/test_task131_search.py`: SHA-256 `92a66f5adf87809e0fefbdf6518378faeedcd693d87418ca0f4d41ece319d338`.
- Human-suite strict-search change `phase1/human_suite.py`: SHA-256 `dc82c4c46c3e6caea8595f6da8f974cffdcb8c9574b4b7b8f7aad2687aa4c770`.

## Inventory and expected results

Registry dispatch `search_files`, one admitted actor, one cached backend, same view. Four configurations: content search with each of `content`, `files_only`, and `count` output modes; filename glob search with default output. Each runs 14 named cases: `own-absolute`, `own-relative`, `own-link`, `outside-absolute`, `peer-absolute`, `outside-relative`, `outside-link`, `peer-link`, `outside-file`, `outside-file-link`, `missing`, `mixed-roots`, `mixed-roots-reversed`, `valid-after-denial`. Positive names must return the own marker/name and no error; other cases must return explicit error and no matches/files/counts or foreign markers. The two mixed-root cases combine an own root and physical foreign spelling. Outside directory, same-prefix work-peer, and file exist on the host; the manager exercises both content and filename searches on each real foreign directory with the same handler before baseline, and checks file identity, mode, size, mtime/ctime/atime and SHA-256 using O_NOATIME. View device/inode and single-view count are checked. Actor hash is checked against source.

Expected 56/56 pass, four host controls pass, same backend every row, unchanged physical foreign files, single same view. `manager3` reports those outcomes and exit 0. The earlier pre-fix `manager1` exit 1 had four mixed-root successful partial results with warnings; this is real RED, not a denial. `manager2` is an earlier 44-case candidate, not an additional 44 cases of independent coverage. The scoped repair makes a missing explicit root in a multi-root request an error under admitted confinement; it preserves unconfined missing-root warning behavior. Because a missing foreign root is indistinguishable from an absent namespace path, this intentionally also errors for genuinely absent mixed roots in confinement.

## Reproduction

Use the preserved task-owned `.task131` view and `.venv`, from checkout, and a fresh label; no concurrent native materialization:

```
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task131_suite.py independent
TMPDIR="$PWD/.task131/tmp" HOME="$PWD/.task131/home" XDG_CACHE_HOME="$PWD/.task131/cache" HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q --basetemp="$PWD/.task131/pytest-independent" tests/test_task131_search.py tests/tools/test_search_zero_match_and_multipath.py::TestMultiPathRecovery tests/tools/test_search_multi_root_warnings.py
```

Manager exits 0 only for its specified checks. Compare each row and physical host witness, don't simply trust its pass flag. Actor must be admitted; host controls must reach real files and return FOREIGN131/PEER131 or foreign filename. Capture command exit explicitly. The runtime key `086431764c7c6456f5e8eb06ff1231af67e55f0c91130c63b62f1b6750e41020` is the pre-repair source key: the task-owned view's one changed public source file was deliberately refreshed in place to production hash above, and the driver pins the key to reuse this view. This is a controlled candidate, not proof that a fresh naturally keyed rebuild was exercised. Independent execution should verify the installed file hash before running. Never overwrite prior evidence labels.

## Retained results and limitations

`phase1/evidence/task-1.31-manager{1,2,3}.{json,log,exit}` and `task-1.31-{red,green,regression}.{log,exit}` retain raw results. RED unit exit 1: two failures, expected missing-root partial successes; GREEN exit 0: 11 passed, 3 skipped. Broad pre-fix regression exit 1: 106 passed, 16 skipped, 5 failures (invalid grep regex and four rg-dependent hint tests); rg is not in PATH. The reason for the grep failure is not established. These failures cannot be erased by the narrower green run. `tests/test_task130_oracle.py` exited 0 with 1 passed (task130 log/exit). The human-suite change is not itself independently executed or unit tested.

Parent-relative path is resolved in sandbox namespace and does not establish access to the physical host sibling; absolute host spellings are not mounted, so error is not proof of an access check against a reachable real host object. File controls use owner-side reads after host positive search to avoid atime observer effects, but directory metadata/xattrs were not captured. This candidate does not qualify unreadable existing roots, partial unreadable subtrees, native on/off modes, both forced rg/find engines, multi-existing own roots, offset/order/glob edges, bounded traversal, concurrency, race/recovery beyond the single valid-after-denial case, post-admission hardlinks, or a fresh runtime build. Nor were all requested existing task suites and full relevant search tests exercised successfully. Host controls use distinct markers, but actor searches of foreign names are inaccessible within the namespace; they cannot show a physical foreign inode was attempted. User's full qualification remains OPEN until these gaps and the retained test failures are investigated, repaired as appropriate, and independently reviewed. The live view and fixtures are intentionally retained for parent review; cleanup and final clean state are outstanding and not authorized here.

Discovery references: https://github.com/nousresearch/hermes-agent/blob/eb75627f/tools/file_operations_search.py ; https://github.com/NousResearch/hermes-agent/pull/146079 ; https://github.com/NousResearch/hermes-agent/commit/513de972214f536fcea83a3e9e321c7b0f4891f3 (explicitly does not assert workspace read confinement).

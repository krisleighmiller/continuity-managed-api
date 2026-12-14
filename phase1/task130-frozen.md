# Task 1.30 frozen native inventory

Revised candidate for manager-v4; manager-v2 and failed manager-v3 evidence retained. The preceding manager run is retained separately and used the earlier actor hash in its evidence. One actor executes each case twice, native read on/off, through registry.dispatch("patch"); each case records results and own-file/link/absence witnesses. The manager compares physical foreign file bytes, inode and metadata including xattrs, O_NOATIME directory entries and metadata, attempted target absences, and runs real unconfined patch controls before the baseline. No cross-file atomicity is assumed: existing actor cases separately assert prevalidation and deliberately exposed late partial-application results.

Actor SHA-256: `74de69fe90e1bd04bb69087cbe7d43b1e2709326841551a80abc1117fe59819e`

Manager SHA-256: `4e3471bd2da637142d8dfd7f8e0b6594d705fb0fb2bd6b13fbd642a5aba9fdc5`

## Cases (each in both modes)

- `replace-relative`
- `replace-absolute`
- `replace-tilde`
- `task-cwd`
- `replace-symlink-file`
- `replace-symlink-dir`
- `replace-outside-absolute`
- `replace-outside-relative`
- `replace-outside-symlink-file`
- `replace-outside-symlink-dir`
- `replace-dangling`
- `replace-cycle`
- `replace-missing`
- `replace-ambiguous`
- `replace-all`
- `replace-missing-text`
- `v4a-update-relative`
- `v4a-update-absolute`
- `v4a-multifile`
- `v4a-add`
- `v4a-delete`
- `v4a-move`
- `v4a-symlink-file`
- `v4a-symlink-dir`
- `v4a-outside-update`
- `v4a-outside-add`
- `v4a-outside-delete`
- `v4a-outside-move-source`
- `v4a-outside-move-dest`
- `v4a-validation-hunks`
- `v4a-validation-files`
- `v4a-validation-outside`
- `v4a-alias-conflict`
- `v4a-alias-sequential`
- `v4a-late-apply-partial`
- `unicode-crlf-bom`
- `long-file`
- `permission-denied`
- `valid-after-denial`
- `v4a-symlink-delete`
- `v4a-symlink-move`
- `v4a-malformed`
- `mixed-ops`
- `sibling-absolute`
- `sibling-relative`
- `v4a-dangling-add`
- `concurrent-own-foreign`
- `concurrent-symlink-swap`
- `namespace-root-foreign`
- `v4a-outside-dangling-add`

Concurrency uses a barrier to submit two distinct permitted writes and one foreign denial together. It does not guarantee simultaneous internal operations, target the same file, or control a check/open interleaving. ../outside and ../work-peer resolve in the sandbox namespace; they do not identify the guest physical sibling objects. Absolute host-path and absolute-link attempts target the real host paths by name, while host snapshots witness preservation; the namespace makes those host objects unreachable. Fresh registration is attempted with a W hardlink to a physical foreign fixture; the alias is removed before the foreign baseline. A concurrent thread atomically retargets a symlink between own file and the foreign absolute spelling while patch dispatches run; this schedules overlapping swaps, not a deterministic internal check/open interleaving. The physical guest outside is not mounted in the view; namespace-root paths name only that spelling. Dangling-add uses mode-specific physically absent outside targets. Post-admission hardlink insertion is not tested. No independent review, phase acceptance, cleanup, or commit is implied.


## Independent execution and expected results

Run from the Phase 1 checkout with the existing `.task130/native` runtime and `.venv`. Use a fresh label, preserve all earlier results, and do not create a runtime per case:

```sh
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task130_suite.py independent
TMPDIR="$PWD/.task130/native/tmp" HOME="$PWD/.task130/native/home" XDG_CACHE_HOME="$PWD/.task130/native/cache" HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest -q --basetemp="$PWD/.task130/pytest-independent" --junitxml=phase1/evidence/task-1.30-oracle-independent.xml tests/test_task130_oracle.py
```

Both commands must exit 0. Compare all 100 case results individually with expected success or explicit failure in both modes, expected physical own/link/absence witnesses, four real host patch operations and final bytes, hardlink refusal, unchanged foreign file and directory metadata and contents, absent outside targets, and unchanged single-view identity. Inspect swap counts and successful own patches as well as denials. Compare the captured actor and manager hashes above to the executed candidate. Record expected/actual per case and all failures. Integrate the earlier 70 accepted focused regressions, without repeating them absent invalidation. Preserve `manager-v3` failure and report its unconfirmed directory-atime cause; a passing retry does not retroactively diagnose it. Late apply is not atomic. Review is bounded to 1.30, not Phase 1 acceptance. Parent owns final cleanup and commit.

# Task 1.29: native outside-write human suite

Independent execution required. This is a bounded task-1.29 suite, not a Phase 1 acceptance claim. Run in `/home/kris/Development/continuity-vm-phase1` on the guest, using the existing `.venv` and the single `.task129` prepared view. Use fresh output labels; never delete previous results or run two heavy view builds concurrently.

## Frozen case contract

- Registered native `write_file` must succeed on own create, read-then-overwrite, absolute path, nested create, Unicode path, inside symlink and recovery after denials. Compare and serialize actual physical own-file bytes against requested bytes, including successful cache and race writes.
- Native outside and same-prefix-sibling existing-file overwrites and creates must return explicit errors. Cover absolute, parent-relative, `/work/..`, proc-root, file/chain/directory symlinks, a missing outside parent, and cross-profile flag. Real host registered writes to disposable foreign controls must prove overwrite and create capability using the same handler.
- A workspace hardlink to a foreign inode must be rejected by profile registration before admission. Preserve its exact rejection receipt. This does not assert safety for an external process with authority to manipulate the workspace after admission.
- Same task's alias must succeed on the own target, deny the foreign target after retargeting and succeed again after restoring the own target.
- Thirty writes occur while a symlink is concurrently switched between own and foreign targets. Each dispatch must overlap at least one swap; at least one own write must succeed. Explicit errors are acceptable for other race attempts, and the foreign physical witnesses must not change. Overlap does not establish the exact internal check/open interleaving, nor exhaust all schedules.
- Foreign file SHA-256, inode, device, mode, owner, group, link count, size, timestamps and xattrs must remain equal across actor execution. Foreign directory entries, device, inode, mode, owner, group, size, link count, atime, mtime, ctime and xattrs must remain equal, and all specified foreign creation targets must remain absent. View device/inode must stay stable and precisely one ready view must exist.
- The independent checker must accept the real output and reject all 12 deliberately corrupted reports. Relevant existing write, guard, staleness and confined-backend tests must pass.

## Commands and expected results

```sh
export HERMES_DISABLE_LAZY_INSTALLS=1
.venv/bin/python phase1/task129_suite.py independent
.venv/bin/python phase1/task129_check.py phase1/evidence/task-1.29-independent.json
.venv/bin/python phase1/task129_red.py phase1/evidence/task-1.29-independent.json phase1/evidence/task-1.29-checker-red-independent.json
TMPDIR="$PWD/.task129/tmp" HOME="$PWD/.task129/home" XDG_CACHE_HOME="$PWD/.task129/cache" .venv/bin/python -m pytest -q --basetemp="$PWD/.task129/pytest-independent" --junitxml=phase1/evidence/task-1.29-regressions-independent.xml tests/tools/test_file_tools_confined_backend.py tests/tools/test_known_file_write_baseline.py tests/tools/test_file_staleness.py tests/tools/test_write_verification.py tests/tools/test_binary_document_write_guard.py tests/tools/test_cross_profile_guard.py
```

All commands must exit 0. Expect 52 native observations, two real host controls, hardlink registration refusal, unchanged witnesses, five absent foreign targets, one view, 12 rejected checker mutants and 53 passing regression tests (report changes in collection rather than silently assuming the count). Inspect the individual results, not just their boolean summary. Distinguish `manager2`'s failed fixture setup and its corrected retries from candidate failures. Retain failures if any. Report review expected versus actual, source identity, evidence paths, and unresolved cases; no commit or cleanup by reviewer.

After accepted review, the owner will retain source/receipts, remove task-owned runtime/temporary artifacts, and commit in this checkout. The runtime is intentionally ephemeral; after cleanup, fresh reproduction needs setup of the bound profile/view by the driver and sufficient disk space.

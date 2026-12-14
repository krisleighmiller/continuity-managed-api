# Phase 1 task 1.09: admission identity, scoped human test suite

Only task `t_6b4cc3de` / dependency `t_e4b21bf5`. No other row is completed.
All fixture homes, registrations, W directories and temporary test data must
remain under this checkout. Use the existing VM and `.venv`, not another VM,
venv or dependency install. Do not run the whole-phase human suite here.

## Prepare once, reuse for the entire suite

From `/home/kris/Development/continuity-vm-phase1` in the existing guest:

```sh
HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. .venv/bin/python phase1/task109_prepare.py
```

This reuses the existing PM Python/dependencies. It creates one task-local copy
of the already materialized public runtime, not a new environment. Native W
fixtures cannot be placed inside the trusted *installation*. Staging that same
installation as a sibling of the task fixtures allows all writes to stay inside
the checkout without weakening the source/runtime-overlap guard. The native
harness pins only the prepared public-byte cache key because the staged install
has no Git database. Binding validation, launcher, receipt, bwrap, child exec,
profile resolution and observed results are real, not mocked successes.

## Commands and expected observations

Supply checkout-local HOME/HERMES_HOME/TMPDIR/TMP/TEMP and a unique checkout-local
`--basetemp` for each concurrently running pytest process. Disable bytecode and
pytest cache output. Run serially if reusing one basetemp.

1. `tests/test_admission_identity.py tests/test_admission_identity_edges.py tests/test_admission_routes.py tests/test_native_route_refusal.py`
   - Expected: every case passes, none skipped. Explicit/default/sticky/BOM/env
     selectors reach the same gate; passthrough/option values remain passthrough;
     named/supervised identities are not overwritten by sticky selection.
   - Missing, malformed, unreadable, nonregular and dangling metadata refuse.
     A previously observed binding cannot downgrade after both metadata entries
     disappear, even through a home alias. Malformed/root-only receipts do not
     establish identity. Root and profile-object identities are checked afresh.
   - Actual dashboard ASGI HTTP routes and actual WebSocket upgrade/frame/RPC
     dispatch refuse before target file/SQLite opens, secret hydration, state
     bootstrap or served-set insertion. Config bytes, inode and mutation times
     remain unchanged. Ordinary requests after denial still work.
   - Explicit dotenv loading (external sources enabled/disabled, cold/warm),
     external-source application, scope construction and cached snapshot reads
     refuse. Warm launch and dedicated stores refuse, including omitted/empty
     and explicit own-profile selectors. Foreign recall's search/read/scroll and
     embedded profile-link paths refuse without owner fallback.
   - Repeated malformed-record refusal leaves the descriptor count unchanged.
2. `tests/test_admission_native.py`
   - Expected: every case passes, none skipped. Actual native profile-run,
     `-p`, `--profile`, equals, sticky and environment selection perform useful
     confined work without reading an outside canary or writing host registration
     config. All launches reuse the same one prepared view.
   - Missing marker/record, invalid JSON/schema, FIFO/link metadata and replaced
     W refuse with status 126, before config changes. Each denial is followed by
     successful native admission. Direct host getters refuse. Empty binding
     creation never publishes an ordinary profile.
   - Replacing the profile-state directory between host admission and child exec
     refuses even a plain shell command; its output file must not be created.
   - An admitted A cannot use a different bound or ordinary home inside W;
     actual dashboard selector and TUI explicit-store open refuse B, no DB created.
   - Stdout, stderr and nonzero exit status remain intact; absent/nonexecutable
     commands produce 127/126 respectively.
3. `PYTHONPATH=. .venv/bin/python phase1/task109_legacy_checks.py`
   - Expected: both original row-1.09 tests pass. Only fixture placement and the
     same-source trusted-installation path are adapted, so their original bodies
     can run without writing `/var/tmp` or constructing another runtime.
4. `PYTHONPATH=. .venv/bin/python phase1/native_route_map.py`
   - Expected: exit zero, `mapping_complete: true`, no errors. This source-map
     check is not whole-phase behavioral acceptance.

Record exact commands, exit status, expected versus actual observations and
bounded findings in `phase1/evidence/task-1.09-independent-review.json`.
Review the task's authorization boundary once; do not review a review.

## Regression boundary

The manager separately runs existing CLI/profile selection, bootstrap/env-loader,
secret-scope and session recall regressions. The broader exploratory run found
an existing GUI build-test assertion that does not recognize supervisor-wrapped
npm argv, and a cross-file `_explicit_cli_profile` leak in an existing gateway
test. The GUI comparison against pre-task `main.py` reproduces the same failure;
its two launch cases pass independently on both versions. Evidence is in
`task-1.09-baseline-comparison.json`. No unrelated GUI fix is authorized here.

HTTP/WS tests above execute the real ASGI app and protocol handlers in process;
they do not claim TCP/TLS deployment qualification, external service qualification,
other rows' tool behavior, or whole-phase acceptance.

## Finish

After the independent execution and affected regressions are accepted, the
manager removes the entire task-owned `.task109` tree and any task-owned child
process. Retain only intentional source/tests/docs/evidence. Preserve all
pre-existing dirty/untracked work. No commit, push, external board or Vault edit
is part of this checkout-only task.

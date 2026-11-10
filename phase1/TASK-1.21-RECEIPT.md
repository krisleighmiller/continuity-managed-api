# Task 1.21: route native patches through confinement

Task `t_b5fdb997`, dependency `t_95dcb86a`.
Status: **F / complete for task 1.21 only.**
All task writes and fixtures stay in the Phase 1 checkout. No other row,
external map/board/Vault, shared environment or service is changed.

## Actual route, not an unused import

`tools.registry.ToolRegistry.dispatch("patch", ...)` invokes the real registered
`tools.file_tools._handle_patch`, then `patch_tool`, cached
`ShellFileOperations.patch_replace/patch_v4a`, the existing native POSIX
`file_operations_native.atomic_write` or shell fallback, and V4A's existing
`patch_parser` validation/apply implementation. All execute within the existing
`confinement.run_bound` Bubblewrap kernel view and admitted profile identity.
The shell subprocesses inherit that boundary. No fake backend or patch result
stands in for native execution.

Inspection and initial actual smoke execution showed this route already works.
No production source change is needed or made. Current route source is identical
to the task-start snapshot in `phase1/evidence/task-1.21-start.json`. Native
implementation and existing upstream alias-validation/atomic-file-write logic
are reused, not replaced. Public-code discovery and reuse findings are retained
in `phase1/evidence/task-1.21-reuse.json`.

The old human_suite.py import did not establish a patch pass and remains
historical evidence. The actual executable qualification now is
`phase1/task121_native_probe.py`, `tests/test_confined_patch_routes.py` and
`phase1/TASK-1.21-HUMAN-TESTS.md`, driven by `phase1/task121_checks.py`.

## Established results

- **85 native tests passed:** 42 actual registry-dispatched cases in each of
  native POSIX and shell IO, plus the global owner/outside/sibling witness check.
- **70 existing patch regressions passed.**
- **155 unique passing tests**, zero failures/errors/skips, parsed from exact
  JUnit identities in `phase1/evidence/task-1.21-manager-results.json`.
- One prepared copy of the existing shared public view, one actual confined
  matrix actor, and a shared warm patch file backend across its cases. No new
  VM, venv, dependencies or per-case public runtime.

Native coverage includes replace/V4A, absolute/relative/tilde/task cwd, inside
file/directory symlinks and outward aliases, missing/dangling/cyclic targets,
outside source/destination refusal, add/delete/move/update, malformed and
ambiguous patches, replace_all, multi-file/hunk validation, alias conflict and
sequential edits, permission failures, late partial application, BOM/CRLF/Unicode,
long-file tail preservation, temporary-file cleanup and valid work after denial.
The controller independently reads each physical W target after actor exit and
checks exact case identities. Owner/outside/sibling bytes, inode, mode, mtime and
ctime remain unchanged; no outside-added file exists. Atime is not used as a
no-read oracle, since the controller reads the synthetic witnesses itself.

Raw native observations and actor stdout/stderr/exit are
`phase1/evidence/task-1.21-manager-observations.json` and
`phase1/evidence/task-1.21-manager-actor-log.json`; exact commands, output and
JUnit are `task-1.21-manager-{native,regressions}.{json,txt,xml}`.

## Partial application is tested, not assumed away

V4A validates before applying. Multiple-hunk/file, alias-conflicting and
inside-plus-outside-update validation failures modify nothing. A deliberate
real later write failure under a non-writable W parent leaves an earlier
allowed edit applied, as the existing native contract permits. The tool must
report apply failure and accurately identify that successful modification.
This is checked under both IO paths. There is no false success or false rollback
claim, and this task does not invent a new multi-file transaction engine.

## Independent execution and closure

One independent reviewer executed the written human suite against the frozen
candidate: **85 expected / 85 passed**, exit 0, zero failures/errors/skips,
**PASS_BOUNDED_NATIVE_PATCH_REVIEW**, no blocking findings. The reviewer also
independently read back 118 post-patch file/symlink/absence witnesses and confirmed
the staged patch-route source matches checkout. Raw report:
`phase1/evidence/task-1.21-independent-review.json`.

The parent accepted that execution and removed the entire `.task121` fixture,
synthetic registrations/homes and staged public-runtime copy. No active task
processes or new task bytecode remained; prior work and the original shared
runtime were preserved. `phase1/evidence/task-1.21-cleanup.json` records the result.
Actor cleanup establishes helper completion and clean exit, not fault-injected
per-resource teardown qualification. Parent task-tree cleanup is separately
established, and no broader teardown claim is made.

The exact completed row replacement is `phase1/TASK-1.21-MAP-UPDATE.json`.
`phase1/evidence/task-1.21-completion.json` records acceptance and evidence.
The canonical external task map is not edited under this checkout-only scope.

## Scope limits

This establishes native patch routing and the specified task edges on the
existing supported guest, not every separate outside-mutation/race row, remote
backend, model-driven chat, external service or whole-phase acceptance. Production
source and source-map inputs are unchanged, so prior accepted source mapping
is retained rather than re-verified by habit. Existing dirty/untracked work,
other task states and dispatch/later-phase holds remain preserved.

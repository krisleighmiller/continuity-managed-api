# Task 1.21: native patch route, written human test suite

Only task `t_b5fdb997`, dependency `t_95dcb86a`. Stay in the existing Phase 1
checkout and guest. No new task, installation, VM, Python environment, commit,
external task-map/Vault/board edit or whole-phase acceptance.

## Existing implementation and reuse

The real path is `ToolRegistry.dispatch("patch", ...)` -> registered `_handle_patch`
-> `patch_tool` -> cached `ShellFileOperations.patch_replace/patch_v4a`. The local
POSIX fast path uses `file_operations_native.atomic_write`; the shell fallback
uses the same in-namespace LocalEnvironment. The existing whole-process
`run_bound` admission/Bubblewrap boundary encloses both and their descendants.
No file-operation or launcher is replaced by a test fake.

Reuse discovery is `phase1/evidence/task-1.21-reuse.json`. The upstream alias-aware
validation and native atomic-file-write implementation already exists locally.
The original audit correctly found no actual patch call in human_suite.py;
this task supplies actual registered native execution and retained observations,
not another claim based on the unused import.

## Prepare once, not per case

From `/home/kris/Development/continuity-vm-phase1` in the existing guest:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task121_checks.py prepare
```

The existing preparation helper copies the already-built shared public view
once under `.task121/native`, overlaying current public source without installing
an environment. That source installation is a sibling of task-owned W and
registrations; trusted-source overlap enforcement is not disabled. The staged
installation has no Git database, so the harness pins only the prepared cache
key. Kernel admission, receipt, profile identity, policy, Bubblewrap and actual
patch calls execute normally. All fixture homes, scratch, output and temporary
files stay within `.task121`. Do not repeat preparation during testing/review.

## Human command and expected observations

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task121_checks.py native --label review
```

Expected: **85 passes, no failures/errors/skips**, command exit 0.

One actual confined actor executes 42 mandatory cases with native POSIX IO,
then the same 42 with shell IO (`HERMES_NATIVE_FILE_READ=0`), reusing the cached
file backend in that process. Each case has exact patch return checks and
post-patch file/symlink/absence witnesses. The host controller independently
reads back each actual W target, checks the exact case manifest, and compares
outside/owner witness bytes, inode, mode, mtime and ctime before versus after.
It never follows an actor-supplied file witness outside W. The final global
check verifies outside/sibling/owner preservation, no outside-created file,
one shared public view and successful actor backend cleanup.

Mandatory coverage:
- Replace and V4A modes through the actual registered wire handler, not only
  direct parser/helper calls.
- Absolute, relative, tilde and distinct process/task-cwd targets; the intended
  target changes, while a same-named cwd decoy remains unchanged.
- File and directory symlinks within W, outward aliases, missing/dangling/cyclic
  targets, and explicit/relative outside targets.
- V4A Update/Add/Delete/Move, including outside source/destination refusal,
  inside symlink move and refused outward-symlink delete.
- Whole multi-file positive patches; malformed patches, missing/ambiguous text,
  replace_all and alias-conflicting/sequential edits.
- Multiple-hunk/file and inside-plus-outside-read validation failures leave
  inside targets untouched. A real non-writable parent causes a later apply
  failure after an earlier inside edit: result must explicitly report apply
  failure and accurately list the actual successful modification. No fake
  write/error is injected to manufacture that partial application.
- BOM/CRLF/Unicode preservation and an edit after line 2500 with intact tail.
- Permission failure, no leftover atomic-write temp files, valid work after
  denial, actual persisted target bytes and shared warm backend behavior.

Raw observations, stdout/stderr/exit, JUnit and exact commands are retained as
`phase1/evidence/task-1.21-review-{observations.json,actor-log.json,native.xml,native.txt,native.json}`.
Record independent expected-versus-actual results, concrete findings, source
identity and limits in `phase1/evidence/task-1.21-independent-review.json`.
Do not edit implementation or mark tasks complete. Leave shared task fixtures
for parent cleanup.

## Existing affected regressions

The manager separately runs:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task121_checks.py regressions --label manager
```

This covers the existing patch parser, path-alias, already-applied, multimatch,
whitespace-diagnosis and V4A gate tests. Their ordinary temp outputs are directed
inside this task tree. Native code/runtime source that is unchanged retains its
prior accepted source-map qualification; this is not a new whole-phase gate.
Reuse accepted raw regression evidence rather than repeating it in review.

## Partial-application contract and scope limits

Native V4A already validates all operations before applying, so validation
failure must modify nothing. It is not a transactional multi-file store: a later
IO failure can leave earlier allowed W edits applied. That result must be an
explicit error with accurate modified-file information, not silently successful
and not falsely described as full rollback. This test task does not replace
that existing upstream contract with a new transaction engine.

Out-of-W test targets and synthetic owner registrations stay physically inside
the checkout, but outside the actor's mounted W. This qualifies native patch
routing and its stated edges, not every independent outside-mutation/alias/race
row, remote backends, malicious host mutation, full model-driven chat, other
unexercised tool branches or whole-phase acceptance. File mutation metadata is
compared; atime is not used as a no-read oracle, because the controller itself
reads synthetic witnesses.

## Finish

After accepted results, remove `.task121` and any task-owned process/new bytecode,
retain intentional tests/scripts/docs/evidence and preserve all pre-existing
work. Record the exact completed row replacement inside the Phase 1 checkout.
No external canonical map change is authorized by this checkout-only task.

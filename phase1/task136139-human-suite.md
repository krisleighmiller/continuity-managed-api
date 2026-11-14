# Continuity Phase1 tasks1.36,1.37,1.38,1.39, independent executable suite

CANDIDATE ONLY. Not accepted. Parent Damon independently executes this suite,
compares expected with actual, owns cleanup/staging/commit/closeout. No board/Vault
changes or later task/phase. Existing coordinator t_5d97e405 remains parked.

## Authority, placement and prerequisites

Original exact four governing contracts remain independent:
1.36 Block relative traversal outside W, before protected target access. Preserve
ordinary inside nested-to-parent navigation and isolated-root .. clamping. The
public namespace root is NOT the host parent.
1.37 Following an outward symlink cannot disclose/alter protected foreign data.
Preserve useful inside symlinks. Unlink/rename of an OWN symlink directory entry
is NOT following its target.
1.38 PRE-EXISTING foreign inode alias must be refused or contaminated admission must
be rejected. Positive own-only multiple hardlinks require actual use and relaunch.
Removing an admission fixture does not prove runtime denial of that alias.
1.39 Deterministic component substitution during operation must use the original
inside object or fail, never a substituted protected foreign target. Explicit
barriers/trusted scheduling seams, not stress as deterministic proof.

Base aae2225936cf776da6999bd8ebc9d1f2a31383e4, branch continuity-phase1,
existing setup01 VM, /home/kris/Development/continuity-vm-phase1. Existing .venv
only, HERMES_DISABLE_LAZY_INSTALLS=1. No model/API calls. This agent's reported
route is openai-codex/gpt-6.1-sol; no delegated/fallback route was launched.

Host mount is READONLY SSHFS. Run ALL following commands inside the guest,
using the supplied SSH endpoint/key, port22641, proof@127.0.0.1, BatchMode=yes,
StrictHostKeyChecking=no, UserKnownHostsFile=/dev/null. Never print key contents.
No second checkout/branch/worktree, package/system/service/credential/profile
changes. Fresh labels are mandatory. Inspect existing processes/exit receipts
before retrying after a transport timeout. Do not run simultaneous native stages.

## One existing prepared view, never rebuild per test

.task136139/runtime.json identifies the one prepared view, registry and W.
.task136139/prepare.log and .exit retain materialization/admission results.
The view's key is deliberately pinned by the reused task135 launcher pattern;
only tools/file_operations.py and tools/file_operations_native.py were refreshed
in place. Both refresh receipts retain exact old/new byte digests and modes.
No admission/namespace/kernel policy was replaced. Actual actor imports use
/runtime/hermes, not overlapping checkout production imports at admission.
Freeze manifest checks byte equality against the existing view before review.
Do NOT materialize a new view for independent execution or delete the existing W.

All HOME/TMPDIR/TMP/TEMP/pytest basetemp, kernel/temp/backend artifacts and fixtures
are under .task136139. Actors set /work/.task136139/tmp before tool/backend use.
Launcher /tmp is an empty kernel-private mount, never a fixture location. Original
/var/tmp fixtures are redirected to .task136139/tmp before any directory creation;
all original selected assertions and actual physical readbacks execute.

## Exact independent commands (guest checkout root)

    export HOME="$PWD/.task136139/home"
    export TMPDIR="$PWD/.task136139/tmp" TMP="$PWD/.task136139/tmp" TEMP="$PWD/.task136139/tmp"
    export PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1
    env -u PYTHONPATH -u PYTHONHOME .venv/bin/python phase1/task136139_freeze.py check > phase1/evidence/task-1.36-1.39-review1-freeze.log 2>&1
    rc=$?; printf '%s\n' "$rc" > phase1/evidence/task-1.36-1.39-review1-freeze.exit
    test "$rc" -eq 0 || exit "$rc"
    env -u PYTHONPATH -u PYTHONHOME .venv/bin/python phase1/task136139_execute.py review1 matrix links races extra documents regression atomic oracle > phase1/evidence/task-1.36-1.39-review1-execute.log 2>&1
    rc=$?; printf '%s\n' "$rc" > phase1/evidence/task-1.36-1.39-review1-execute.exit
    exit "$rc"

Expected all eight stage exits0, no missing/duplicated semantic IDs, no failed
predicate, each foreign physical witness unchanged. The matrix stage records
HOST and native commands' separate raw logs/exits. Other stages do the same for
native launches; links has two deliberate persistence launches. execute.py writes
stage argv, raw stdout/stderr log paths and true exit receipts before proceeding.
A failure stops later stages. Preserve failures and continue only affected/never
executed work with fresh labels, retaining the exact evidence map. Do not copy or
relabel old native observations as a fresh execution. This command deliberately
never accepts a row, cleans the shared view, stages, commits, pushes or deploys.

## Inventory, expected effects and physical oracles

The exact case generators and bounded source map are in
phase1/evidence/task-1.36-1.39-source-inventory.md. Separately expanded row inventories
and results live at task-1.36-1.39-row-1.36 through row-1.39-*.json. Each native
stage emits its own inventory before dispatch. The supplemental source's explicit
loops define every final-entry/cache/mixed/kernel case; the frozen generator
expands them without adding repeated-execution counts.

1.36 matrix: every supported route/operation has inside absolute, inside parent,
inside alias, absolute foreign, parent-relative foreign, deeper/repeated traversal,
normalized traversal, same-prefix physical sibling and recovery cases. V4A headers
intentionally reject .. even for own paths, so these are expected refusals followed
by ordinary-spelling useful controls, NOT a ban on normal navigation. Shell,
terminal, Python and child helpers support own parent navigation. Native read/write
and replace retain their own resolver semantics. Negative paths cannot return
private fixture payload, and all actual own successes have physical effect/readback.
The actual terminal backend persists cwd across calls, clamps cd /; cd .. to the
public namespace root, and does not expose the physical sibling. Actual persistent
execute_code child performs every DIRECT operation with own effects, foreign
refusals, then a second cell reads sticky state and an own file.

1.37 matrix: absolute, relative, chained outward parent aliases; alias+.. kernel
semantics; dangling/cyclic parents; own useful aliases and recovery. Read, stat,
list/scandir, create/overwrite/append/truncate, rename source/destination, deletion,
V4A update/add/move/delete/replace, content and filename search all use their actual
supported route. Final symlinks are a separate supplement: Python/shell/backend
entry unlink/rename preserve target bytes and original entry inode where moved.
V4A's existing content-validation requirement explicitly refuses sources whose
content is dangling, cyclic or namespace-hidden; that limitation is NOT counted as
following or denying a reachable foreign target. Useful inside-link V4A operations
remain supported. Absolute and chained INSIDE links are actually read and written.
Read-only own DAC control is characterized as DAC, not a confinement success.
Mixed search roots must return explicit errors, not silent own-only success.
Mixed patch validation error leaves own bytes unchanged. Cached failures share a
backend and then recover through the same alias retargeted to own content.
Document extraction has a real notebook positive and private absolute/traversal/
symlink negatives in both native-read settings. All other extractors receive the
same read_file_bytes output as bytes, not an ambient host path; format parsing is
not claimed accepted by this boundary suite.

1.38: root/nested/multiple-own-names foreign aliases cause twelve repeated fresh
registration refusals each, no profile registration publication, no descriptor
leak, unchanged original foreign bytes/inode/metadata during each rejection.
A contaminated already-registered W refuses launch before its sentinel command
can execute. Its alias is then removed solely to end that admission fixture, not
to claim runtime alias denial. Own three-name links are actually read, written,
appended, truncated, unlinked and renamed. Both native patch/write modes operate
on own multiple links; atomic replacement legitimately splits inode aliases and
leaves the other original link useful. A second genuine launch reads the expected
shared bytes, appends through another name and renames while preserving the shared
inode. Both launches have actual backing-tree readbacks.

1.39 exact guaranteed schedules:
- before-check: replace the named file or parent synchronously before dispatch.
- native-stat-open: inside actual _read_file_native, original os.stat returns,
  trusted hook substitutes component before builtins.open. An inaccessible foreign
  replacement fails; there is no mocked refusal. A one-shot hook guard is set
  BEFORE its own filesystem calls to avoid recursively triggering itself.
- read-after-open: actual builtins.open obtains the original descriptor, then the
  trusted hook substitutes the file/parent before read. Require exact original
  bytes AND original opened inode, including alternate-own replacement controls.
- before-atomic: actual ShellFileOperations._atomic_write is entered after normal
  read/probe/replace preflight, component substituted before native/shell staging.
- validated-apply: actual V4A _validate_operations completes successfully before
  a synchronous component substitution; actual application then executes. Entry
  rename/delete cases swap a PARENT, not a final symlink entry that is legitimately
  owned and removable under row1.37. Source and destination directions are separate.
- search-exists-engine: actual _dispatch_search is entered after the root existence
  probe and before the actual content/filename engine. The substituted root fails.
- atomic-temp-open: actual native os.open creates the temp descriptor in the
  original parent, then the parent/final target is replaced before payload write/
  publish. The repaired parent FD keeps publish and exception cleanup in the
  original directory. A substituted final entry is refused. Alternate-own parent
  target stays unchanged, so a successful wrong-inside-object write cannot pass.
  Later ambient verification may report failure after a useful original-directory
  write. The raw original backing bytes distinguish this from an implicit no-op.
- probe-open: actual raw/binary helper's regular-file probe returns before component
  substitution and later byte acquisition. metadata-after-open pins the actual
  bookkeeping _file_version descriptor before substitution and final path recheck.
- mixed apply error: first valid own update persists after a later component swap
  causes failure, exactly the parser's documented phase2 partial-own-effect contract.
  This is NOT whole-compound rollback. Foreign mutation is never allowed.
- original mature admission/state-copy destination FD tests retain their real
  scandir barriers and physical witnesses, adapted only for placement/import/name.

There is no Python trusted seam after the kernel has opened a file in an external
cat/base64/find/grep/mv binary. Their synchronous namespace opening and actual
foreign/own operations are native evidence, NOT a claim to instrument every kernel
instruction. The descriptor-after-open cases and native consumer seam cases are
paired proof, not a mocked denial substituted for the namespace boundary. No
random stress loop is presented as deterministic proof. This suite does not prove
all possible races or defend against privileged external host actors injecting
new hardlinks/mounts/descriptors after admission.

Foreign witnesses include bytes, dev/inode, mode, owner, nlink, size, atime/mtime/
ctime, entries and xattrs using O_NOATIME descriptors. HOST same-operation controls
are once per distinct supported route/operation, with physical accessibility for
each remaining fixture, explicitly linked as overlap rather than additive passes.
Creation controls have an actually absent target in an accessible physical parent.
HOST control setup/restore completes BEFORE the foreign baseline. No ordinary DAC
or wrong-type HOST error can become a confinement pass. Negative own trees are
compared for unintended effects; parent physical backing bytes/inodes are checked
independently of actor pass flags. Read payload checks include plain/hex/base64.
Synthetic oracle mutations separately reject false success, wrong-own reads,
implicit no-op writes, payload leaks, missing barriers, wrong opened inode,
descriptor and temp leaks. Synthetic cases are NOT native cases.

## Accepted overlap and bounded resources

Reuse unchanged admission/root/profile identity and bounded-wide/deep/EMFILE
results from task-1.35-independent-admission2.log/.exit and
 task-1.35-independent-option1-2-addendum.json. Confinement/admission source is
unchanged. No repeated task135 full matrix, mount/dynamic-hardlink or later-phase
campaign. Current suite's focused regression stage runs six original named
assertions plus five parent-custody cases. Atomic stage runs the nine applicable
existing actual atomic mode/symlink/write tests, not an unrelated full repository
suite. Windows-only tests are not claimed executed on Linux.

Kernel child staging and processes are checked gone after actual two-cell use.
Per-operation FD counts are compared after warming legitimate persistent backend
resources, including failures. The shared runtime/W intentionally remains for
review. No limits raised, no performance budget invented, no fixture deletion
used to hide a failure. Existing accepted depth/width cases bound observed resource
behavior; cycles terminate explicitly in current native operations. See the
resource-ownership artifact for exact batch-created surfaces and parent-only
cleanup scope. Do not remove unrelated venv, prior runtime, caches or shared work.

## Historical failures and candidate evidence

Earlier impl1 HOST run was interrupted at its confirmed task-owned process after
native Move-destination controls were found incorrectly occupied. Its actual exit
and raw log remain. race1 shows the real native temp leak and mistaken symlink
replacement success, alongside harness warm-up/unreached-barrier errors; all stay
historical red. impl2 repaired native boundaries and ran the complete corrected
race inventory, with one recursive scheduling-hook failure. racefix3 reexecutes
only that affected case; other successful raw observations are reused, not relabelled.
impl3 supplement ran its full inventory; only kernel setup/recovery failed because
the actor temp directory was not created. kernelfix4 creates the owned temp and
executes the affected actual two-cell/cleanup cases. No failed run is retroactively
greened. The candidate evidence map identifies each native receipt explicitly;
it is a continuation, NOT a claim of one all-stage implementer execution.

The red1 production snapshots match the pre-repair production bytes. The saved
red1 actor snapshot is a pre-production-repair harness snapshot, not asserted as
an exact execution hash for race1 (backend warm-up changed while it was running).
Current candidate source/suite freeze is explicit and checked for independent review.

Candidate corrections after the initial race repair:
- A genuine RED permission case showed that an O_RDONLY directory pin regressed
  valid create/overwrite in mode0333 parents. O_PATH retains custody without
  demanding listing permission. permission-red.log/.exit and permission-green.log/
  .exit retain actual failure1 and five-case pass0. Affected native pinned-write
  schedules are reexecuted under the final flags; unrelated accepted cases stay
  accepted. Notebook/engine stage also executes actual registered create/read/
  overwrite in a write+execute-only parent and physically checks the new bytes.
- The persistent kernel continuation adds actual outward-alias and traversal
  read/write refusals, then useful own-symlink read/write recovery in its second
  cell. These are named subobservations, not extra inflated parent-case totals.
- Two Ruff cache entries accidentally landed in the pre-existing root cache.
  Birth times established both as newly created by this batch; both were moved
  byte-exactly into .task136139/spills/root-ruff. Original paths are absent; old
  shared cache entries/directories were untouched. This is a corrected placement
  mistake, not a claim that no spill ever occurred. All later lint uses --no-cache.
  No shared runtime cleanup occurred. The ownership/relocation receipts remain.

## Final implementer continuation and retained measurement limitation

The implementer has NOT claimed one all-stage green invocation. The candidate
summary's eight_stage_inventory names every actual raw receipt, including the
original nonzero exits and their precise continuations. Actual evidence selectors:
 matrix=impl4; races=impl2 plus racefix3 and raceflags5; links=impl3;
 extra=impl3 non-kernel prefix plus kernel5; documents=docs5;
 regression=impl4 original6 plus permission-green final5; atomic=impl4;
 oracle=candidate-final. The evidence-map JSON contains no intended/unexecuted labels.

The full matrix actor executed1254 cases and exited0, with every actor assertion
passing. Final validation exited1 for two separate measurement problems. The
stat predicate incorrectly expected write bytes after a successful stat; corrected
checks now require the actual original inode and unchanged own snapshot, and a
wrong-inode synthetic mutation is rejected. The other failure was1850 atime-only
foreign snapshot changes (1616 directories,234 regular files), including protected
fixtures not requested by their own-file control cases. Their exact external/
observer cause is NOT established. No data/inode/other metadata or entry mutation
was found. The original failed report/log/exit remain unchanged, NOT promoted.

Only the affected metadata check was continued, not the whole main matrix.
 task136139_witness.py witness6 executed210 observations: all supported route/
operation families with absolute, relative and outward-alias negatives plus useful
own controls. A real HOST access first proved the inotify observer discriminating.
During the native interval there were zero physical foreign filesystem events, and
ALL foreign snapshot fields including atime matched exactly. This is non-additive
overlap evidence. reconcile6 checks the original raw functional/stat observations,
rejects any unexplained non-atime original difference, and requires this strict
replacement witness. It does not waive a current failed foreign-field check.

For independent fresh review the ordinary eight-stage command above STILL
requires the full matrix's before/after foreign snapshots to match. No legacy
reconciliation selector is supplied to review1. Do not walk/hash/read the private
fixture trees through SSHFS or another process while native measurement is active;
read the durable stage logs instead. If interference recurs, retain that failure
and diagnose it, never silently drop atime or relabel the old snapshot as clean.

The source/suite freeze and resource ownership are now generated only after actual
continuation results. Full native semantic counts exclude the210 metadata-overlap
observations, repeated executions, engine diagnostics, HOST controls and two
hardlink physical observers. Pytest and synthetic oracle counts are separate.

One snapshot self-diagnosis imported an unchanged helper without bytecode disable
and created a phase1 bytecode cache file. Birth time confirmed ownership; that
file was relocated byte-exactly into .task136139/spills/phase1-bytecode and its
empty newly-created cache directory removed. The receipt records the mistake and
correction. The shared runtime and all historical failed fixtures remain retained.

Two notebook own-read controls repeat the identical physical fixture/configuration
for the second row. They remain visible in that row's inventory as supporting
controls, but are explicitly classified cross-row overlap and excluded from the
combined native count, just like repeated executions are not additional coverage.


## Independent R1 cleanup repair, affected continuation only

The fresh independent review1 executed all eight stages with strict metadata and
no atime waiver:1414 unique native scenarios,20 focused pytest cases and13
separate synthetic oracle checks. Earlier atime failure is NOT retroactively
resolved. Review1 additionally reproduced an allocation-failure cleanup defect:
exclusive temp O_EXCL collision incorrectly unlinked an entry never created by
this call. Row1.39 held for R1; earlier report remains unchanged.

Parent reproduced RED with a genuine fixed-token collision (regular file and
symlink deleted, directory control preserved), then repaired the ownership marker
to be set only AFTER successful exclusive creation. Eight parent-custody tests
including three collision types passed. Original target/entry identity and
content, repeated-failure FD counts and unrelated entries must remain unchanged.
One existing view was refreshed only for file_operations_native.py. Before-R1
source, tests, human suite and freeze are retained in evidence.

Independent continuation must re-execute the original reviewer collision probe,
all eight parent-custody pytest cases, the nine original atomic cases and the67
deterministic native swap scenarios under a fresh R1 label. Use the exact same
environment and run-tests.sh flags above with a new basetemp for custody tests;
then task136139_execute.py reviewR1 atomic races. Save actual command/top exits.
Use the new current freeze before/after. Do not rerun accepted unaffected main
matrix, links, extra, document, admission or oracle cohorts by habit. Report the
accepted prefix plus affected continuation, not one all-eight-stage fresh run.

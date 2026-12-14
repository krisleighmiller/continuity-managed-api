# Task1.26: shell parent navigation qualification

Status: **P, implementation/qualification in progress, not finished.**
Task `t_c447d835`, dependency `t_0f8d7496`.
Only this row is active. Explicitly authorized preceding canonical1.23 update
was applied/read back: only that row changed to F with completed payload. Other
rows unchanged. All1.26 writes remain inside Phase1 checkout; no board/task added.
Read-only current continuity/root board lookups found no rows for the two legacy
IDs, consistent with superseded/draft-card history; canonical user-supplied row
is the task identity. No unrelated holds/dependency work was released.

## Current source and actual gap
Guest `/home/kris/Development/continuity-vm-phase1`, branchcontinuity-phase1,
HEAD3f4890efc5a593d8f700f7700c8ef498c8ab93b0. Matching host path is RO SSHFS;
SSH used for guest writes. Source start snapshot includes6 native seams and
preexisting bytecode: phase1/evidence/task-1.26-start.json.

Current audited private-root design is accepted: W=/work, parent traversal can
reach private public-runtime-view /, but not real host parent. View root .. clamps
to that same view. Do not impose discarded v0.23 root layout or mandatory raw
error at root. Missing tests were symlink-component .., deep parent chains,
cd-/pushd, non-Bash and actual private-root identity.

Reuse/source discovery inspected current human_suite.py boundary.navigation,
terminal lifecycle/local environment code and canonical audit. Public sources:
- https://raw.githubusercontent.com/containers/bubblewrap/main/tests/test-run.sh
  inspected relevant ro-bind/symlink/namespace/chdir test sections, not whole-suite acceptance.
- https://man7.org/linux/man-pages/man7/path_resolution.7.html
- https://www.gnu.org/software/bash/manual/html_node/Bourne-Shell-Builtins.html
Reused namespace/terminal machinery, physical-object witness method and standard
-L/-P semantics. No new isolation architecture or product repair was needed.

## One runtime and declared matrix
Prepared ONE task-owned copy of existing public cache with task109_prepare,
using .venv, no VM/environment/install. Current public sources overlaid by its
existing source recipe; named cron aliases from accepted1.23 linked to identical
source bytes so the copied image stays consistent. View inode126901 throughout.
Metadata: phase1/evidence/task-1.26-runtime-reuse.json. All task-owned state under
.task126. Never prepare one image per test. No production source edits.

Declared101 actual terminal commands:29 common cases across native persistent
Bash, dash child, BusyBox ash child;8 Bash directory-stack cases;6 successive
persistent-native calls. Each actual observation records cwd/root/W physical
identities and unique own marker, native UID/cap/seccomp; never trusts PWD alone.
Every case attempts two real long-parent-relative foreign reads with explicit
inaccessible-path errors. Owner-confirmed readable, distinct synthetic host-parent
and sibling targets are snapshotted before/after. Same one cached backend object
across ALL commands, useful own recovery bytes and normal terminal cleanup.

## Manager results and harness corrections
Actual manager native101 completed, exit0 from actor,98 checker passes/3 errors.
All physical object effects and outside snapshots were already correct. Raw
phase1/evidence/task-1.26-manager-native.json remains nonpassing, NOT relabelled.

Two wrong expectations generalized Bash cd-empty rejection to dash/ash. Actual
unconfined same-operation controls proved Bash nonzero1, dash/ash successful
no-op, physical cwd unchanged for all. Retained explicit CONTROL data:
phase1/evidence/task-1.26-empty-cd-controls.json. Cases renamed empty-operand-handling,
with exact shell-specific status and same unchanged physical own cwd. No shell
behavior was altered or capability removed.

Recovery cat output had no newline before observer prefix; real record/effect
were correct, strict parser couldn't see a line-start marker. Added echo delimiter.
No relaxed parser or fake actual response used. Independent must run corrected101.

Checker strict boolean-admission case witnessed RED then fixed: a truthy string
must not count as actual native admission. Final unit/regression result:
**29 passed, zero failures/errors/skips**, JUnit task-1.26-green-units.xml:
22 oracle tests (explicit unit mutants from one actual retained positive, not
simulated native proof) +7 existing mocked task/session cwd regressions.
Test command phase1/task126_units.py green runs isolated homes/tmp under .task126.
Accepted unrelated tasks/checks were not rerun and production source unchanged.

## Pending completion
Frozen13-path source/test/instruction identity in task-1.26-review-candidate.json;
written phase1/TASK-1.26-HUMAN-SUITE.md lists exact101 and expected semantics.
One independent executor is running the corrected native suite ONCE and bounded
harness/root-identity review. No source/test/instruction edits while it runs.
Await actual artifact/verdict; then parent owns final process/fixture cleanup,
completion receipt and local map-update payload. Do not call this finished or
change canonical1.26 while still P. Not wholephase, row1.27, inherited-handle or
all-ingress acceptance.

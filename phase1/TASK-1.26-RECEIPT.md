# Task1.26 completion receipt

**F, complete inside the Phase1 checkout.**
Task `t_c447d835`, dependency `t_0f8d7496`.
Canonical1.23 was separately authorized, changed to F with completed code/test
payload and read back. No other canonical row changed. Canonical1.26 remains P
under the checkout-only restriction; completed payload is
`phase1/TASK-1.26-MAP-UPDATE.json`.

## What was established

Existing namespace/terminal enforcement already satisfies this row. **No product
source change was necessary or made.** Added actual route qualification and
strict checker tests, not a new isolation layer or shell-command filter.

The current accepted layout has W at `/work`. Parent traversal can reach `/`,
the readonly PRIVATE public-runtime view, not the real host parent. Further `..`
at `/` remains on that private-view object. Tests independently compared actual
cwd/root/W device+inode and own markers, not printed PWD strings. Private view
identity [64769,126901] differed from host root [64769,2]. This does not pretend
private `/` physically equals W or impose obsolete mandatory-error language.

## Green execution

- **101/101 native cases**, independently executed ONCE, command exit0, exact
  written order, no case/global errors.
- **22 oracle unit tests** and **7 existing cwd regressions** green, no failures,
  errors or skips. **130 current passing checks total.**
- Independent bounded review: PASS, no blockers. All frozen candidate hashes and
  six production seams match their task-start sources.

The native matrix comprises29 common cases in each of actual Bash, dash and
BusyBox ash,8 Bash directory-stack cases and6 successive persistent dispatches.
Covers descendant/parent usefulness,64-parent chains, repeated separator/dot
components, distinct logical/physical symlink and link-chain semantics,
root/private-view links, cd-/relative and foreign OLDPWD, CDPATH, spoofed PWD,
Bash pushd/popd/rotations/failure rollback, missing/non-directory/cycle/empty
operands, denial recovery and Unicode/space paths.

EVERY case performs two actual long parent-relative foreign reads. Owner-side
controls establish known existing readable distinct host-parent and sibling
files; native reads fail explicitly with inaccessible-path errors, not successful
empty output. Outside hash/dev/inode/size/mode/mtime/ctime/link snapshots stayed
unchanged. All101 calls reused one SAME cached terminal backend. Six successive
calls preserve cwd/export/clamping and produce exact own recovery bytes
`TASK126_RECOVERY`. UID1000, CapEff0, NoNewPrivs1, Seccomp2 remain unchanged.

## Harness correction history, not hidden failures

Original manager run101 produced98 checker passes and3 harness errors, while
actual physical objects/outside effects were correct. Bash rejects cd-empty;
installed dash/ash accept it as a no-op. Separate same-operation unconfined
synthetic controls verified that difference. Kept the test with precise
shell-specific status and unchanged own physical cwd instead of changing product
behavior. One final recovery cat lacked a newline before structured observer
output; added a delimiter without relaxing parser or faking observations.

Strict bool-admission checker improvement witnessed RED then GREEN. Unit mutants
are clearly labelled oracle fixtures, not simulated native proof. The original
manager artifact stays nonpassing and intact; independent executed corrected101
and passed all. Accepted unrelated tests/tasks were not rerun by habit.

## Reuse, runtime and cleanup

Reused actual registered terminal handler, existing local backend and native
Bubblewrap namespace layout. Sources inspected: current human_suite.py navigation,
canonical audit and native terminal/lifecycle code; public containers/bubblewrap
`tests/test-run.sh` relevant sections, GNU Bash cd documentation and man7
path_resolution. Existing historical v0.23 checkout evidence was not substituted
for current implementation proof. Discovery details/source URLs are preserved in
`phase1/evidence/task-1.26-progress-history.md`.

ONE task-owned copy of the already available public view was prepared and reused
for all cases, inode126901. Existing guest and .venv retained. Prior accepted1.23
public source/payload aliases were preserved, no dependency install or new
VM/environment/service/network settings. No runtime constructed per test.

After independent acceptance, removed **all `.task126`** including copied public
view, profile registry, W/peer/host-parent fixtures, unit homes/tmp/cache data.
Actual process audit found no task processes/orphans; no forced rescue needed.
No new bytecode remained, preexisting bytecode/work and original shared cache/
.venv preserved. Source/test/evidence artifacts are intentional retained results,
not temporary runtime state. No commit, stage, push, other task, board transition
or external1.26 map write.

## Evidence

- `phase1/TASK-1.26-HUMAN-SUITE.md`: written101 cases/expected behavior.
- `phase1/evidence/task-1.26-independent-native.json`: actual native observations.
- `phase1/evidence/task-1.26-independent-review.json`: per-case expected/actual,
  physical identity, source identity and bounded verdict.
- `phase1/evidence/task-1.26-green-units.xml`:29 unit/regression cases.
- `phase1/evidence/task-1.26-empty-cd-controls.json`: explicit unconfined controls.
- `phase1/evidence/task-1.26-manager-native.json`: original raw harness failures.
- `phase1/evidence/task-1.26-completion.json`: current counts and scope.
- `phase1/evidence/task-1.26-cleanup.json`: actual owned-state removal.
- `task-1.26-start.json`, `task-1.26-review-candidate.json`,
  `task-1.26-runtime-reuse.json`: retained source/runtime history under evidence;
  preparation paths refer to the now-removed task image, not live leftovers.

Accepted boundary: this row's foreground shell-parent navigation, cached backend
behavior and supporting host-parent/sibling lookup witnesses. Not separate1.27
absolute-navigation coverage, exhaustive descriptors/mounts/all ingress, full
security audit or whole-phase acceptance. No additional task is started.

# Task 1.14: refuse startup when required enforcement fails

Task: `t_ca410ab5`. Dependency: `t_a5eddba1`.
Status: **F, finished for task 1.14 only.** Independent review passed; all task and affected regression checks are green; task-owned cleanup is complete.
All writes and fixture paths are inside the Phase 1 checkout. No other task state,
external board/Vault, dependency, VM, Python environment or service was changed.

## Narrow implementation

Only `_seccomp_fd` and `run_bound` changed in `hermes_cli/confinement.py`.
The task-relative diff is `phase1/evidence/task-1.14-implementation.diff`.

- Missing libseccomp or required ABI symbols become ConfinementError.
- Required unresolved syscall names now refuse, rather than silently omitting a
  requested restriction. Init/rule/flag-specific-unshare/export failures refuse.
- Context and policy-FD cleanup includes memfd allocation/rewind failures.
- The fixed `/usr/bin/bwrap` exec failure is reported as required enforcement
  unavailable, never as a reason to retry the workload outside confinement.
- `main.py` already maps ConfinementError to status 126 before host bootstrap;
  it is unchanged by this task. Previously its binding context already converted
  some OSErrors to refusal. This task does not misrepresent those as previously
  executing unrestricted; it fixes helper consistency, lifecycle and required
  policy omission, clarifies the bwrap diagnostic and proves the missing cases.
- Native nonzero workload statuses and Bubblewrap setup failure statuses remain
  intact, not globally rewritten as 126.

Existing local launcher/preparation code and inspected public Bubblewrap/WebKit
patterns are reused. Discovery: `phase1/evidence/task-1.14-reuse.json`.
One copy of the existing public runtime was staged, not one runtime per test:
`phase1/evidence/task-1.14-runtime-reuse.json`.

## Established implementation results

`phase1/evidence/task-1.14-manager-results.json` reconciles latest exact JUnit
case identities: **163 unique passes**, zero remaining failures/errors/skips.
This comprises 24 core task checks, 37 native task checks and 102 affected
existing regressions. The initial mapping failure is retained and explicitly
superseded only by its successful targeted rerun after the reviewed source-hash
refresh. No passing unaffected regression was rerun by habit.

The four named audit gaps are each tested through six native profile selectors.
Actual kernel/Bubblewrap malformed-policy and required-bind failures are also
exercised. Valid constrained work follows every denial. Repeated resource cleanup,
no requested shell execution, no host bootstrap/config fallback, source identity,
stdio/status compatibility and unchanged owner/binding metadata are checked.
The original row's missing-binding/unsafe-tree test remains unchanged and passed
with only checkout-local fixture placement/trusted-installation location adapted.
The source validator passes with mapping_complete true and no errors.

Raw results: `task-1.14-manager-final-core.*`, `task-1.14-manager-native.*`,
`task-1.14-manager-regressions.*`, `task-1.14-map-repair-regressions.*` and
`task-1.14-manager-source.*` under `phase1/evidence/`.

## Independent execution, cleanup and map closure

**PASS_BOUNDED**, no blocking findings. The independent reviewer executed all
24 core and 37 native cases plus the source validator, with exit zero and no
failures/errors/skips. Expected versus actual and raw evidence paths are in
`phase1/evidence/task-1.14-independent-review.json`. Candidate hashes stayed
unchanged. The same single prepared runtime was reused without installs.

The entire `.task114` fixture/staged-runtime tree is removed, no active task
process remains and no new task bytecode remains. Pre-existing work and the
original shared runtime are preserved. Cleanup is recorded in
`phase1/evidence/task-1.14-cleanup.json`; the final aggregate is
`phase1/evidence/task-1.14-completion.json`.

The exact completed row replacement is `phase1/TASK-1.14-MAP-UPDATE.json`.
The external canonical Vault map and board remain untouched under the
checkout-only request. No other row or whole-phase acceptance is implied.

## Scope limits

Host packages/binaries are not uninstalled or modified. Exact missing library,
ABI and exec errors are injected at trusted call sites; BPF/kernel and bind setup
failures actually execute Bubblewrap. Trusted-launcher setup writes under W may
precede the failed enforcement step; the requested workload and host bootstrap
must not run. This qualifies the existing supported guest and affected regression
boundary, not all architectures, every Hermes feature or the whole phase.

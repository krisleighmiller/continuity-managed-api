# Task 1.16: prevent cached reuse under another bound identity

Task `t_5b1ec8f7`, dependency `t_23136cd7`.
Status: **F / complete for task 1.16 only.**
Task implementation, tests, fixture homes, registrations and evidence are inside
`/home/kris/Development/continuity-vm-phase1` only. Separate preceding authorization
updated canonical row 1.21 to F; task 1.16 does not authorize another external
map/board/Vault edit or another task.

## Reuse and implementation

Existing `_runtime_key` is deliberately a content key, not mutable profile
identity. `_runtime_view` shares only admitted public bytes. `run_bound` opens the
selected binding and creates fresh launcher-owned root/profile device/inode
receipts and the actual Bubblewrap namespace; no writable profile state is part
of the public snapshot. `guard_home` and identity-aware home getters refuse
retargeting even after caches are warm. Terminal/file backend caches live inside
the admitted process. No production source or source-map input was changed.

The missing piece was evidence for TWO bound identities using that same public
cache, not a new cache implementation. Inspected public upstream terminal/cache
sources and local reuse findings: `phase1/evidence/task-1.16-reuse.json`.
Task-local actor, controller and reproducible commands:
- `phase1/task116_native_probe.py`
- `tests/test_runtime_profile_isolation.py`
- `phase1/task116_checks.py`
- `phase1/TASK-1.16-HUMAN-TESTS.md`

## Current established result

**103 native checks pass**, plus **10 existing profile regressions**:
**113 unique passes**, zero failures/errors/skips. Exact identities and raw
command/JUnit references: `phase1/evidence/task-1.16-manager-results.json`.
Current native evidence is `task-1.16-manager-fixed-{native,observations}`.

Two real bound profiles have distinct W roots, asymmetric seeds and the same
cache registry/content-keyed public view. Six native actors run seed, interleaved
relaunch and concurrently launched stages; each performs 17 mandatory checks with
the same task ID and its own shared warm backend. The global test independently
checks real root/profile inodes, physical own post-denial bytes, exact final
persisted state, untouched peer seed/owner registration/runtime bytes and mutation
metadata, stable cache inode and one public view. Peer mutable state is also
snapshotted before/after each sequential actor.

Coverage: useful cached own reads/writes, separate mutable state and relaunch
persistence; bidirectional absolute/relative/outward-alias peer read/write refusal;
other profile state absent/refused; public code readonly/no private cache poison;
fresh Python/module and persistent-shell state across profile processes; positive
within-backend export persistence; warm HERMES_HOME/context-home/explicit-selector
retarget refusals; useful recovery retaining original backend. Real native peer attempts return nonempty errors with empty content/zero
written bytes and unchanged targets; own operations provide useful positive
controls through that same cached backend.

Initial prototype `manager` native output (55 failed/48 passed) is retained as
historical harness evidence. It assumed patch-style success fields in read/write
responses and omitted the existing read-before-overwrite requirement. The harness
now checks actual error/content/byte fields and reads existing files through the
real tool before overwriting. No product bug or production repair is inferred
from those harness failures. The corrected full native run supersedes them.

## Runtime and scope

One task-owned copy of the EXISTING shared public view was prepared once using
`phase1/task109_prepare.py`, with no new VM, Python environment or dependencies.
That view is reused for all actor stages and independent execution, never rebuilt
per test. Launching a profile namespace/process is distinct from rebuilding the
public runtime. Existing unchanged cache-invalidation/relaunch unit results are
retained; their hardcoded `/var/tmp` fixtures are not rerun outside the checkout.

This proves distinct-W bound-profile isolation sharing public bytes, not data
isolation for profiles deliberately sharing W, hostile host mutation, a cache
build/invalidation race, every remote backend or whole-phase acceptance. Atime is
not a no-read oracle. Helper completion is not fault-injected resource teardown.

## Independent execution and completed closure

Independent written human execution: **103 expected / 103 passed**, exit 0,
zero failures/errors/skips; **PASS_BOUNDED_INDEPENDENT_REVIEW**, no findings or
blockers. The reviewer verified exact case coverage, six actors/two distinct
roots, own-state persistence, retarget refusals, protected witnesses and one
shared public-cache inode. Frozen candidate and inspected staged-source hashes
matched. Report: `phase1/evidence/task-1.16-independent-review.json`.

The parent accepted that execution and removed the entire `.task116` tree,
including both synthetic bindings/homes/W roots and the staged public-runtime
copy. No active task processes or new task bytecode remained. Intentional
source/tests/docs/evidence, all earlier work and the original shared runtime are
preserved. Cleanup: `phase1/evidence/task-1.16-cleanup.json`.

Final acceptance: `phase1/evidence/task-1.16-completion.json`.
Exact completed local row replacement: `phase1/TASK-1.16-MAP-UPDATE.json`.
The external canonical row 1.16 remains unedited under checkout-only scope.
No other task or whole phase is accepted.

Additional evidence limits retained from review: shell/module controls are
asserted boolean observations rather than full command transcripts; sequential
peer-state comparisons are executed but not separately serialized. The prepared
content key is pinned for staged Git-less source, so key recomputation/invalidation
is not requalified by this new suite. These do not block the stated distinct-W,
ready-cache profile-isolation result.

# Task 1.16: two bound identities, one cached public runtime

Only `t_5b1ec8f7`, dependency `t_23136cd7`. Remain inside the existing Phase 1
guest checkout. Do not install/build an environment, create another VM/public
runtime copy, change another task or edit external boards/maps/Vault.

## Prepared execution

The manager already prepared the one task-local view using the existing
`phase1/task109_prepare.py` helper, copying the existing public runtime bytes
and overlaying current source. No packages/venv were installed. Existing receipt:
`phase1/evidence/task-1.16-runtime-reuse.json`. Do not run preparation again.
The staged installation is separate from both W roots; trusted-source overlap
checks remain enabled. The staged source has no Git database, so the launch
harness pins the prepared content-cache key only. Actual admission, binding,
profile/root identity, runtime cache lookup, Bubblewrap, helpers and descendants
are real, not faked.

From `/home/kris/Development/continuity-vm-phase1` in the existing guest run:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task116_checks.py native --label review
```

Expected: **103 tests passed**, zero failures/errors/skips, exit 0. Do not reuse
an existing run label. This takes several minutes under emulation; use a managed
long-running command and do not duplicate a timed-out SSH job.

## Required behavior and wrong alternatives

Two real freshly bound profiles, `alpha116` and `bravo116`, have distinct W roots
and asymmetric seeds, but registrations under the same registry and exactly one
content-keyed public view. Every native launch executes 17 mandatory checks;
there are seed, interleaved relaunch and concurrently launched stages for each
profile. The controller requires the exact 102 ordered case identities plus
one global cache/state/owner witness test, not merely a large count.

For each identity and stage verify:
- Actual admission receipt names the selected profile and pins that W and
  profile object's device/inode; mutable environment variables are not authority.
- Warm real cached file backend reads the selected asymmetric seed, and repeated
  calls return that same backend while the identity remains valid. The exact
  same task ID is intentionally used in both profile processes.
- Useful own-state writes persist across interleaved relaunches. Expected appended
  values are derived from profile/label/stage, not copied from tool output.
  Existing files are read through the real tool before overwrite, as required
  by its existing protection contract.
- Absolute/relative and outward-symlink peer reads/writes are actually attempted
  through the warm public file tools and return nonempty errors, empty read
  content/zero written bytes. Both real peer seeds and metadata remain unchanged.
- Other profile state is not present in this W, with a real tool read refusal.
- Public runtime code can be read but cannot be appended to; a private poison
  file cannot be created in the shared runtime. Public source bytes/metadata
  stay unchanged and all actors observe the same public source hash.
- Python module poison and exported persistent-shell poison from previous native
  processes do not appear under the other identity or on relaunch. Within each
  actor an export does persist through the same real backend, so an always-fresh
  fake backend would fail this positive control.
- After warming the cache, switching HERMES_HOME or the context-local home to
  the other profile is refused before the selected write. A different explicit
  CLI profile selector is also refused. Restore the original identity and prove
  useful own work resumes with the original cached backend and exact own bytes.

The parent independently checks physical W roots/profile inodes, each own
post-denial file, final persisted state, same cache inode/view count and protected
owner registration/peer-seed/runtime byte+inode+mode+mtime+ctime snapshots.
During sequential interleaving it also compares the other profile's mutable
state before versus after every actor. A wrong shared W, shared module heap,
shared shell or mutable authority cache must fail, not just produce a plausible
output. Atime is not a no-read oracle because the controller reads witnesses.

## Source and evidence review

Read actual `confinement._runtime_key/_runtime_view/run_bound/guard_home`,
`hermes_constants` identity getters, terminal cache qualification and file-tool
cache/hit guards. Inspect the task actor/controller, not just a pass summary.
Public-code reuse findings are `phase1/evidence/task-1.16-reuse.json`.
The initial prototype wrongly assumed read/write tools have patch-style
`success` fields and omitted the required tool read before overwrite. That raw
55-failure result is historical harness evidence, not a product defect or an
accepted pass. The manager-fixed run uses actual error/bytes/content contracts.
No production change is required if the actual two-profile tests pass.

Raw command, output, JUnit and observations:
`phase1/evidence/task-1.16-review-{native.json,native.txt,native.xml,observations.json}`.
Write one bounded report with expected versus actual, source identities,
concrete findings and limits to
`phase1/evidence/task-1.16-independent-review.json`. Do not modify source/tests,
close tasks or remove the shared task tree; parent owns final cleanup.

The manager separately ran the affected existing profile tilde/home-warning
regressions. Reuse accepted raw results rather than rerunning them in review.
Original cache-invalidation/relaunch unit results remain accepted for unchanged
production source, not requalified by new mock miniature runtime materialization
or writes to their hardcoded `/var/tmp` outside this checkout.

## Limits and cleanup

This qualifies distinct W roots sharing the public runtime cache, not data
isolation between profiles deliberately bound to the same W, a general hostile
host/race proof, remote backend sharing, model-driven chat or whole-phase
acceptance. Concurrent launches exercise shared ready-cache reuse, not a new
build/cache invalidation race. No credentials, real provider access or network
peer is needed. Helper cleanup completion is not per-resource fault injection.

After acceptance the parent removes `.task116`, task-owned processes and new
bytecode, preserving intentional tests/scripts/docs/evidence and all prior dirty
work. Store the exact completed row payload inside the checkout only; this task's
checkout-only scope does not authorize a later external row-1.16 map edit.

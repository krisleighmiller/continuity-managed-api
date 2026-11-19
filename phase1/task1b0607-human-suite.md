# Task 1b0607 — Human suite contract (Phase 1b rows 1b.06, 1b.07)

Bounded native qualification of the dependency-aware cache key (1b.06) and the
runtime-view GC (1b.07) on the setup01 QEMU guest. Executed by the
implementer; acceptance and independent review remain the parent's.

- Base HEAD: `40c38d623f1e49d1e493282bd966bdcb87ba556f`, branch `continuity-phase1`
  (production edits are the 1b.06/1b.07 repairs, uncommitted at qualification
  time).
- 1b.06: `_runtime_key` v4 folds in every site-packages dist-info RECORD hash
  (a `pip install -U foo` rewrites foo's RECORD and invalidates the key) and
  the stdlib tree listing (relpath/size/mtime_ns, no __pycache__); venv
  root-dir stats are NOT keyed (a stray file at the venv root must not force
  a rebuild). Dependency-upgrade and venv-root semantics are unit-tested in
  `tests/test_runtime_key.py` with fake venv/stdlib trees (native pip
  installs would mutate the real environment); this suite measures the real
  guest key timing and stability.
- 1b.07: `_gc_views` removes sibling views whose key is not current and that
  no live sandbox holds; run_bound holds a shared `.inuse.lock` flock for the
  launch, GC probes with an exclusive try-lock, runs before a build (makes
  room) and after a successful build. Unit tests in `tests/test_view_gc.py`;
  this suite exercises the GC natively around a real build launch.
- Bound root OUTSIDE the checkout: `proc1b0607a` →
  `/home/proof/.task1b0607/root-a`; registry `/home/proof/.task1b0607/registry`.
- Foreign witnesses: `phase1/evidence/task-1b0607-<label>-foreign-before/after.json`,
  byte-identical (`foreign_equal: true`).
- `acceptance: false`, `independent_review: false` at qualification time.

Legend: PASS = exercised behavior verified by physical witnesses; UNAVAILABLE =
not present and not counted as an exercised denial.

## Functional cases (7)

| id | expected | actual |
|----|----------|--------|
| view-built | the first launch builds the v4 view (.ready present, key recorded) | |
| launch-reuses-view | a second launch reuses the same view (no second view dir, no rebuild) | |
| gc-removes-obsolete | a fake obsolete view present before the first launch is removed by the pre-build GC | |
| gc-keeps-live | a fake obsolete view held by a shared flock survives the build's GC, then is removed after release | |
| gc-keeps-current | the freshly built current view survives the post-build GC | |
| key-timing | `_runtime_key()` on the guest completes in under 5 s (recorded actual) | |
| foreign-unchanged | foreign snapshot byte-identical after all cases | |

## Edge cases (3)

| id | expected | actual |
|----|----------|--------|
| gc-skips-dot-entries | dot-directories in the cache are never removed | |
| key-stability | two `_runtime_key()` calls return the same digest | |
| dependency-key-unit | dependency-upgrade and venv-root semantics covered by tests/test_runtime_key.py (cited evidence, not re-run natively) | |

## Non-functional requirements (2)

- Zero disclosure of the foreign marker in any retained observation.
- No task-owned processes remain after the suite (pgrep readback).

## Unavailable / not re-run (honestly labelled, NOT cases)

- Native `pip install -U` (would mutate the real venv): dependency semantics
  are unit-tested with fake venv trees instead. UNAVAILABLE by design.
- A second REAL build during the suite (would require a production-source
  edit mid-suite): the post-build GC path is exercised on the first build;
  the GC semantics themselves are unit-tested. UNAVAILABLE by design.

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1b.06/1b.07 | 10 | | | | |

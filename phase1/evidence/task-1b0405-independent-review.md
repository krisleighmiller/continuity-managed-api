# Task 1b0405 — Independent review verdict (parent-written)

Parent: Damon. Date: 2026-11-19. Rows: Phase 1b **1b.03** (UID model launch
half), **1b.04** (per-profile resource limits), **1b.05** (launch-cost repair).

## Verdict: PASS (independent re-execution)

The independent reviewer re-executed frozen `candidate5` under a fresh
`review1` label on the setup01 guest via the unmodified orchestrator. Parent
verified every value directly against guest receipts.

- Freeze verify: `FROZEN-CANDIDATE-MATCH candidate5` before and after
- Stages: suite 0, check 0 (2 progress entries)
- qualified: `passed: true`, `errors: []`, 16 unique cases, 8 synthetic
- summary: no failed cases, NFR 2/2, `foreign_equal: true`
- Foreign sha256 both `543db41090dabfdefe17f90e3c7a9c384906ecfd70c23a988a98607f2531f1b6`
- Disclosure: 0 marker hits; no residual task processes

Observed: distinct subuids 100000/100001 from the operator pool; relaunch
keeps the subuid; NPROC 64 / NOFILE 256 / AS 8GiB; fork bomb stops at 62
children (operator uid-1000 count 13→13); W write read back with exact bytes;
root mode 0o2775; posture subuid + CapEff 0 / NoNewPrivs 1 / Seccomp 2;
egress refusal 403 under the subuid launch; key timing **1.04 s**; key
stability. Deferral labels intact (privileged `/tmp`-size and W-quota; key
invalidation semantics covered by `tests/test_runtime_key.py`).

## Suite-only defects found and fixed en route (receipts retained)

- prepare import bug; half-prepared runtime from the crashed first run;
- checker contracts were too weak (a synthetic "uid 1000 reused" fake was
  accepted) — every contract now parses and bounds the actual values, dry-run
  locally against real results before the qualifying run;
- orchestrator freeze default corrected (re-frozen under the same label).

Historical receipts: candidate1 (import crash), candidate2 (create conflict),
candidate3 (weak-contract synthetic catch), candidate4 (posture prefix
mismatch) remain in `phase1/evidence/`.

## Scope

Bounded acceptance of rows 1b.03/1b.04/1b.05 at the Kris-approved scope.
Not whole-phase acceptance.

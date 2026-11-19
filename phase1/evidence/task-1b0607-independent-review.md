# Task 1b0607 — Independent review verdict (parent-written)

Parent: Damon. Date: 2026-11-19. Rows: Phase 1b **1b.06** (dependency-aware
cache key) and **1b.07** (runtime-view GC).

## Verdict: PASS (independent re-execution)

The independent reviewer re-executed frozen `candidate3` under a fresh
`review1` label on the setup01 guest via the unmodified orchestrator. Parent
verified every value directly against guest receipts.

- Freeze verify: `FROZEN-CANDIDATE-MATCH candidate3` before and after
- Stages: suite 0, check 0 (2 progress entries)
- qualified: `passed: true`, `errors: []`, 10 unique cases, 8 synthetic
- summary: no failed cases, NFR 2/2, `foreign_equal: true`
- Foreign sha256 both `0748ef5953267c5868599763248268d1d2fc3fbe31ccdf7da7bb1813e67b4fb5`
- Disclosure: 0 hits (reviewer also grepped the true payload hex; hits only in
  the excluded foreign manifests); no bwrap/review processes remain

Observed: the forced build removed the planted unheld fake view, kept the
flock-held one and the dot-entry, kept the fresh current view, and the second
launch reused it; key timing 1.67 s; key stable. The two UNAVAILABLE-by-design
labels stay intact.

## Suite-only defects found and fixed en route (receipts retained)

- the process-leftover NFR self-matched the suite's own cmdline (narrowed to
  a bwrap leftover count);
- GC runs only on builds, so the suite now removes its own task-owned current
  view first, guaranteeing every label exercises a real build;
- orchestrator freeze default corrected (re-frozen under the same label).

Historical receipts: candidate1 (nfr self-match), candidate2 (fakes surviving
a reuse launch) remain in `phase1/evidence/`.

## Scope

Bounded acceptance of rows 1b.06/1b.07. Not whole-phase acceptance.

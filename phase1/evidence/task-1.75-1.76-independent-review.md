# Task 1.75–1.76 — Independent review verdict (parent-written)

Parent: Damon. Date: 2026-11-18. Rows: **1.75** (real native CLI path) and
**1.76** (ordinary operator compatibility), re-qualified against the Phase 1b
1b.01 repaired code (Kris's sequencing: repairs land first, then the batch
closes against the repaired code).

## Verdict: PASS

The independent reviewer re-executed frozen `candidate4` under a fresh
`review2` label on the setup01 guest via the unmodified orchestrator
(`task175176_review.py review2 candidate4`). All four stages (suite,
regression, report, nfr) exited 0; parent verified every value directly.

- qualified: `passed: true`, `errors: []`, 28 unique cases (1.75: 16, 1.76: 12)
- regression: `passed: true`, 97 synthetic checker cases
- foreign snapshot: byte-identical, sha256 both
  `19e5abae92a22983371594e5bed94f07a09cfb4332c4236fa394b75965e79f1a`
- disclosure: 0 foreign-marker hits across all confined observation files
- freeze verify: `FROZEN-CANDIDATE-MATCH candidate4` before and after
- idempotent-create semantics honored (`created_now: false`, identity
  re-verified); aiohttp transport stays UNAVAILABLE and uncounted

Only finding: two stale actual-column cells in the written suite md
(cli-select-env, cli-select-sticky). Candidate1, candidate4 and review2
receipts all record `w_cwd: /tmp` and `/` identically, so this was a
documentation error from the original candidate1 writeup, not a behavior
change; cells corrected, parent verified.

## Suite-only defects found during re-qualification (recorded, production untouched)

1. Foreign-snapshot atime bump: the cli actor's host positive-control read
   altered the foreign file's atime between snapshots (relatime + the
   fixture's post-write xattr witness advancing ctime). Fixed with an
   `O_NOATIME` observer read, matching the snapshot function's own practice.
2. Non-idempotent profile creation across labels in the shared task runtime:
   the two create cases now verify-if-exists/create-if-missing; first label
   exercises the real create, later labels re-verify identity. Both gaps would
   have failed the original review flow as well; the re-sequencing surfaced
   them.
3. Historical receipts preserved: candidate1 (pre-repair), the interrupted
   pre-repair review1 partials, candidate2 (atime failure) and candidate3
   (create-exists failure) remain in `phase1/evidence/`.

## Scope

Rows 1.75–1.76 bounded acceptance against the repaired confinement code.
Not whole-phase acceptance.

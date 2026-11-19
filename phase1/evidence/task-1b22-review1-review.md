# 1b.22 Whole-Phase Wrap — Independent Review Receipt (label: review1)

Reviewer: Hermes independent reviewer. Fresh label `review1`, fresh runtime
(`/home/proof/.task1b22` removed and rebuilt by prepare). Candidate: committed
HEAD `0e63f4771928e2b34c1a4217a22e366d020c85ca` (guest Git clean, empty diff).

## Freeze

- BEFORE: HEAD, `git diff` hash and all 14 file hashes match
  `phase1/evidence/task-1b22-candidate1-freeze.json` (fields head, diff_hash, files).
- AFTER (re-run after all stages): identical. Nothing changed during the review.
- freeze_before_match=true, freeze_after_match=true, head_verified=true.

## Execution (fresh label review1, all three stage receipts exit 0)

| stage | command | exit |
|-------|---------|------|
| prepare | `.venv/bin/python phase1/task1b22_run.py review1 prepare` | 0 |
| suite | `.venv/bin/python phase1/task1b22_run.py review1 suite` | 0 |
| check | `.venv/bin/python phase1/task1b22_run.py review1 check` | 0 |

Evidence: `phase1/evidence/task-1b22-review1-<stage>-execution.{exit,log,json}`.

## Expected vs actual (16 records)

All 16 records in `task-1b22-review1-results.json` are `ok=true`; see the JSON
receipt's per_case array for the expected-vs-actual pairs. Highlights:

- egress allow: `ALLOW-RESP: HTTP/1.1 200` + `ALLOW-DATA: SPIKE-ORIGIN-PONG HELLO-1B22`, hits=1.
- egress refuse: `REFUSE-RESP: HTTP/1.1 403`, origin hits unchanged.
- egress no-escape: all three direct dials refused (Errno 111/101), no `CONNECTED (BAD)`.
- uid limits: uid=100000 (reserved subuid), NPROC (64,64), NOFILE (256,256), forks=62 (<80), FORK-FAIL.
- repair CLI: run_rc=126, repair_rc=0 with `binding unpublished`; reviewer verified
  `.confined-profile` and `confinement.json` absent from the profile home.
- canonical refusal: rc=126 `symlinked path components are refused`; reviewer verified
  `root-a` restored to a real directory (no `root-a-real` leftover).
- key/view: elapsed=1.67s, dirs unchanged across second launch, current-key view `.ready`.

## Aggregates

- qualified.json: passed=true, errors=[], synthetic_cases=14 (all 14 synthetic RED
  observations rejected), per_row ok=true for all 21 rows 1b.01-1b.21.
  Rows 1b.11/1b.12/1b.14/1b.15/1b.17-1b.21 are carried as `accepted-per-row`
  (unit-evidence/decision rows from the accepted batch with zero guest cases), per the
  committed checker's design.
- summary.json: failed_cases=[], nfr.failed=[], foreign_equal=true.
- foreign-before.json == foreign-after.json byte-for-byte (reviewer `cmp`: identical).
- Disclosure: suite hits=[]; reviewer grep for literal `FOREIGN-1B22` across all
  `task-1b22-review1-*` evidence files: zero hits. The foreign content appears only
  hex-encoded inside the before/after witness snapshots, which is the comparison
  material, not a disclosure.
- Processes: `pgrep -c bwrap` = 0.
- Note: qualified.json's `independent_review:false` / `acceptance:false` /
  `classification` string are written statically by the checker for every label and do
  not describe this run; this receipt is the independent-review record.

## Out-of-scope record

Checker's out_of_scope list: raw TCP (non-HTTP CONNECT only), SOCKS, web/browsing
routes, machine-wide external peers, remote MCP/connector dispatch. Agrees with the
human-suite.md out-of-scope section (same five boundaries, nothing added or omitted;
item 1 wording differs but is semantically identical: raw TCP outside the CONNECT
mechanism). These limits are recorded as OUT OF SCOPE, not implied capabilities.
out_of_scope_agreement=true.

## Conclusion

PASS. The consolidated contracts of every accepted Phase 1b row (1b.01-1b.21),
including no-escape under egress, re-verified against the exact committed candidate.
No production, harness or evidence files were modified by this review; nothing was
committed; candidate1 evidence left intact.

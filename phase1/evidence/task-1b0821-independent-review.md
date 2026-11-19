# Phase 1b — Task 1b.08–1b.21 Independent Review (2026-11-19)

- **Reviewer:** independent delegate `deleg_45132e69` (fresh context, own SSH session).
- **Verdict:** PASS, zero mismatches.
- **Method:** freeze-verify (14 file hashes + `git diff` hash, expected
  `401360678b…`), then a fresh task runtime and a fresh label `review1`:
  prepare → suite → check all exited 0. The reviewer executed the written
  human suite in `phase1/task1b0821-human-suite.md` and recorded
  expected-versus-actual for all 14 records (11 case ids + 3 NFRs), all
  matching.
- **Qualified receipt:** `passed:true`, `errors:[]`, `synthetic_cases:9`
  (all 9 planted RED regressions rejected by the corrected checker).
- **Foreign witness:** before/after byte-identical
  (sha256 `b581ceda781a30c50fc45ee77f8b7f3cc9bfaa249ec8a10044d77cef366ceb36`),
  0 disclosure hits across all 16 review1 evidence files.
- **Process hygiene:** 0 leftover bwrap processes.
- **Freeze after review:** diff hash still `401360678b…` (nothing moved
  during review).
- **Decision rows:** 1b.17, 1b.19, 1b.20, 1b.21 all agreed after
  spot-checking the code claims (seccomp deny list incl. recvmsg/mknod;
  `_PROFILE_NAME_RE` mirrors at `main.py:448` and `_profile_selection.py:11`).
- **Parent verification:** all values above re-read over SSH by the parent
  (not taken from the delegate's summary) before commit.

Review receipts: `phase1/evidence/task-1b0821-review1-review.json` /
`-review.md`. Implementer pass retained as historical evidence
(`candidate1` first pass with the registry defect, `candidate2` green).

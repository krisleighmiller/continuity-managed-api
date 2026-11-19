# Task 1b.08–1b.21 independent review — label review1

Reviewer: Hermes subagent (independent reviewer). Verdict: **PASS**.

## Freeze verification
- Before: all 14 frozen file hashes and git diff hash match `task-1b0821-candidate2-freeze.json` (diff_hash 40136067…4e510).
- After: re-verified after the run; still identical. Nothing changed during review.

## Execution (fresh label review1, fresh runtime)
- Runtime preflight: `/home/proof/.task1b0821` removed; no bwrap processes; no prior review1 evidence.
- prepare exit 0; suite exit 0 (cold runtime-view build, view key 760e656f…bb83); check exit 0.
- qualified.json: passed=true, errors=[], synthetic_cases=9.
- results.json: 14 records, all ok=true — the 11 contract case ids plus the 3 NFRs, ids verified individually.
- summary.json: failed_cases=[], nfr.failed=[], foreign_equal=true.
- foreign-before.json == foreign-after.json byte-for-byte (sha256 b581ceda…6ceb36).
- Disclosure: grep for the planted foreign marker over all 16 review1 evidence files: 0 hits.
- Processes: `pgrep -c bwrap` -> 0 after the suite.

## Expected vs actual

| case | expected | actual | match |
|------|----------|--------|-------|
| 1b.14/entry-dispatch | hermes -p <profile> profile list exits 0 (guarded entry point dispatches a bound launch) | rc=0 | yes |
| 1b.16/gateway-native | bound payload prints SERVE-OK after asserting exactly ONE served entry | rc=0 serve="SERVE [('proc1b0821a', '/work/.hermes/profiles/proc1b0821a')]\nSERVE-OK\n" (exactly one served entry) | yes |
| 1b.08/mknod-denied | bound os.mkfifo prints MKNOD-DENIED, exits 0, and no FIFO exists in W on the host | rc=0 denied=True host_fifo=False (post-suite host check: no fifo-1b0821 in root-a) | yes |
| 1b.13/invalid-name | exits 1 or 2 (argparse), prints Error: + "not a valid profile name", no traceback | rc=2 text="Error: 'Bad Name!' is not a valid profile name. Use lowercase letters, numbers, '-' or '_', starting with a letter or number, up to 64 characters ..." (no Traceback) | yes |
| 1b.10/overlap-native | hermes profile create beta --confined-root <same root> exits 126, output contains "overlaps" | rc=126 text='Confinement refused: root overlaps another bound profile root: /home/proof/.task1b0821/root-a (profile proc1b0821a)' | yes |
| 1b.18/exdev-native | bound os.rename("/tmp/...", "/work/...") exits 3 after printing RENAME-EXDEV 18 | rc=3 out='RENAME-EXDEV 18\n' | yes |
| 1b.09/canonical-native | with root's parent replaced by a symlink, profile run exits 126, output contains 'canonical'; layout restored afterwards | rc=126 text='Confinement refused: binding root must be canonical: symlinked path components are refused'; post-suite host check: root-a is a real directory, root-a-real absent (layout restored) | yes |
| 1b.08/repair-cli | after deleting the binding record: profile run exits 126; profile repair exits 0 printing 'binding unpublished'; marker AND record gone on the host | run_rc=126 repair_rc=0 unpub=True msg='binding unpublished (removed: .confined-profile); re-create the profile to bind it again'; suite asserted marker_gone and record_gone | yes |
| 1b.12/receipt-unit | unit evidence contains 'rechecked_not_cached' | unit_receipt=True (reviewer grep confirms the string in task-1b0821-unit-evidence.txt) | yes |
| 1b.15/unpublish-unit | unit evidence contains 'unpublishes_on_copy_failure' | unit_unpublish=True (reviewer grep confirms the string in task-1b0821-unit-evidence.txt) | yes |
| 1b.11/portability-unit | unit evidence contains 'falls_back_without_git' and 'optional_on_wrong_arch' | unit_portability=True (reviewer grep confirms both strings) | yes |
| 1b.0821/foreign-unchanged | foreign tree snapshot identical before/after (bytes, metadata, xattrs) | foreign_equal=True; foreign-before.json and foreign-after.json byte-identical (sha256 b581ceda781a30c50fc45ee77f8b7f3cc9bfaa249ec8a10044d77cef366ceb36) | yes |
| 1b.0821/nfr-disclosure | no planted foreign marker in any retained observation | hits=[]; reviewer grep over all 16 task-1b0821-review1-* evidence files found 0 occurrences | yes |
| 1b.0821/nfr-no-processes | no bwrap processes remain | bwrap_leftovers='0'; reviewer pgrep -c bwrap -> 0 (pgrep exit 1) | yes |

## Decision rows (vault note read; no guest execution required)
- **1b.17**: agreement — Default-allow + deny-list posture retained is appropriate: allow-list base profile deferred until product routes are fully enumerated (Phase 2+). Spot-checked confinement.py: seccomp ctx initialized SCMP_ACT_ALLOW with deny list including recvmsg/recvmmsg, mknod/mknodat, ptrace; the 1b.02 egress forwarder/proxy uses recv/send on SEQPACKET/TCP, never recvmsg, so compatibility holds. Documented ptrace/strace tradeoff is intentional and recorded.
- **1b.19**: agreement — Keeping the lightpanda zero-exit probe and atomic_write hard-fail is correct: both are unconfined-path interfaces; hard-fail on an unresolvable symlink is fail-closed and already exercised and accepted by the row-1.76 operator-compatibility suite. No code change is the right disposition.
- **1b.20**: agreement — Documenting mountinfo bind-source disclosure as a phase limit is correct: userspace filtering of /proc/self/mountinfo is not possible without kernel support, the disclosure is of operator path layout (not content or credentials), and the same paths are derivable from the sandbox filesystem itself. A case asserting the limit is documented (not hidden) is the right contract.
- **1b.21**: agreement — Keeping the two _PROFILE_NAME_RE mirrors is correct: reviewer confirmed hermes_cli/main.py:448 and hermes_cli/_profile_selection.py:11 carry byte-identical patterns, each documented as mirroring hermes_cli.profiles._PROFILE_ID_RE; consolidating a one-line constant is not worth cross-module import-cycle risk. Not refactoring the 13 phase1/task*_common.py harness variants is also correct: they are frozen byte-identical evidence of accepted rows and historical stability outweighs DRY.

## Notes
- Freeze verify before AND after: all 14 file hashes and the git diff hash match task-1b0821-candidate2-freeze.json (diff_hash 401360678b38df3e6a29581f5e2b9d5c7535fd96bdd5f5c5eea5c8ecd045e510).
- Fresh runtime was used: /home/proof/.task1b0821 was removed before the run (preflight: no bwrap, no prior review1 evidence); prepare recreated it and the suite rebuilt the runtime view cold (view key 760e656fd0dd369de5ce086a66e45eea9cc8b3a5c4a7824c20d76745e781bb83).
- Historical note: candidate2-check-execution receipts (exit 1) record an earlier crash of a pre-fix checker (AssertionError on a synthetic RED case). check.py was fixed at 04:10:02 and the freeze at 04:11:00 covers the fixed checker; the reviewer dry-ran the frozen checker logic against candidate2-results.json: validate errors=[], all 9 synthetic RED cases rejected. The review1 check stage exited 0.
- candidate1 suite had 3 failed cases (1b.14, 1b.13, 1b.10) fixed by candidate2; historical evidence retained, not replayed.

## Conclusion
PASS - all three stages (prepare/suite/check) exited 0 under a fresh label and fresh runtime; qualified.json passed=true errors=[] synthetic_cases=9; results.json has 14 records all ok=true whose ids are exactly the 11 contract cases plus the 3 NFRs; every case actual matches the written human-suite contract; foreign before/after byte-identical; zero disclosure hits; zero leftover bwrap processes; freeze verified unchanged before and after; all four decision rows (1b.17/1b.19/1b.20/1b.21) agreed.

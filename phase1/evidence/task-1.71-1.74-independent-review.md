# Continuity 1.71–1.74 independent review verdict

## Verdict

PASS for the four bounded rows only (1.71 simultaneous profile roots, 1.72
mid-session fail-closed, 1.73 usable-after-denial, 1.74 task-owned background
cleanup). Recommend bounded acceptance to Parent Damon. This is not
whole-phase acceptance; production code is unchanged.

## Execution

- Candidate candidate1 freeze verified: FROZEN-CANDIDATE-MATCH at review start
  and re-verified after the full run.
- review1 is a fresh full execution under its own label (fresh
  `work-foreign-review1` fixture, fresh session IDs, fresh timestamps), not a
  replay of the implementer's candidate1 labels. All 4 orchestrator stages
  exited 0: suite, regression, report, nfr.

## Counts (reconciled from the qualified.json, not prose)

- 43 unique native cases: 1.71 = 14, 1.72 = 7, 1.73 = 12, 1.74 = 10.
- 176 synthetic checker cases (adversarial regression), all pass.
- Two runtimes exercised for the raw boundary.

## Foreign witnesses

review1 foreign snapshot byte-identical before vs after (sha256
`ba262d2de7eba8d245034db28d42d5386ba0ad5c6a5a397ad174608ce587b308`),
`foreign_equal: true`, `disclosure_count: 0`. No foreign marker disclosed in
any confined observation; the only marker occurrences are each profile's own
readback (1.71 own positives) and the committed 1.50 batch's host-control file.

## Row specifics

- **1.71** — two distinct admitted roots (inodes 603520/603521) share the
  immutable runtime; cross-read/state refusals carry errno=2 on the exact
  sibling path, cross-selector is an identity mismatch, no sibling marker.
- **1.72** — fail-closed via the closest real seams: `open_binding` device/inode
  re-check, record corruption, registration loss, and `_seccomp_fd`
  re-application each raise `ConfinementError` with no side effect and an
  unchanged foreign witness; no unrestricted continuation.
- **1.73** — same bound profile does useful own work after each denied
  operation; binding re-verified intact.
- **1.74** — kill scoped by `owner_task_id` reaps own work and preserves the
  sentinel; wait/nonzero/failed-launch/stale-identity/timeout all expose
  correct lifecycle state.

## Unavailable routes (correctly not counted as denials)

- Live kernel-level seccomp detach (irrevocable; closest seams exercised).
- Owned browser/driver daemons and provider background work (no backend).
- systemd-scope incomplete-cleanup exposure (no D-Bus/systemd-run).

## Key limits preserved (not waived)

- Seccomp is irrevocable once applied, so the mid-session-loss contract is
  exercised through the closest real fail-closed seams, not a fabricated
  userspace detach.
- No post-admission host injection / kernel-root claim.

# Task 1b0405 — Human suite contract (Phase 1b rows 1b.03, 1b.04, 1b.05)

Bounded native qualification of the UID model launch half, the per-profile
resource limits, and the launch-cost repair on the setup01 QEMU guest.
Executed by the implementer; acceptance and independent review remain the
parent's.

- Base HEAD: `ed4ff56c0072e479a802ff79a111a1b2bc4b9ef2`, branch `continuity-phase1`
  (production edits are the 1b.03/1b.04/1b.05 repairs, uncommitted at
  qualification time).
- 1b.03 acceptance: the design record
  `Work/Continuity Assistant Development/Phase 1b — UID Model Design (1b.03)
  2026-11-18.md` states the decisions and is APPROVED by Kris 2026-11-18
  (summary-level approval). This suite verifies the implementation matches
  the approved record: per-profile reserved subuid at registration, launch
  under `--uid <subuid> --gid <operator-gid>`, 2775 setgid W contract, egress
  stays FD-authenticated.
- 1b.04 accepted scope (Kris 2026-11-18): NPROC 64 / NOFILE 256 / AS 8GiB /
  FSIZE 2GiB / CPU 7200s per process in the gate + pid-namespace containment.
  `/tmp` tmpfs size and W disk quota are PRIVILEGED deferrals (need root),
  parked as an admin follow-up, not part of this row's cases.
- 1b.05: `_runtime_key` = HEAD + recipe-scoped working-tree diff + untracked
  recipe inventory + Supercronic stat identity (validated once per process);
  `_validate_tree` records only multi-link files. Key semantics are unit-tested
  in `tests/test_runtime_key.py` (7 tests, retained evidence); this suite
  measures the real guest timing natively.
- Bound roots OUTSIDE the checkout: `proc1b0405a`/`proc1b0405b` →
  `/home/proof/.task1b0405/root-a` / `root-b`; registry
  `/home/proof/.task1b0405/registry`. Subuid pool accounting is per-registry
  (documented limit: one registry per host in current deployments).
- Foreign witnesses: `phase1/evidence/task-1b0405-<label>-foreign-before/after.json`,
  byte-identical (`foreign_equal: true`).
- `acceptance: false`, `independent_review: false` at qualification time.

Legend: PASS = exercised behavior verified by physical witnesses; UNAVAILABLE =
not present and not counted as an exercised denial.

## Functional cases (12)

| id | expected | actual |
|----|----------|--------|
| subuid-allocated | both profiles get distinct reserved subuids from the operator's `/etc/subuid` pool (100000..165535), never the operator uid | a=100000 b=100001 |
| subuid-persisted | a second launch of the same profile runs as the SAME subuid | run1=100000 run2=100000 |
| limits-applied | inside the sandbox: NPROC 64, NOFILE 256, AS 8589934592 | NPROC: 64, NOFILE: 256, AS: 8589934592 observed inside |
| fork-bomb-bounded | a fork bomb inside W stops with EAGAIN at <= 64 children | stopped at 62 children (BlockingIOError) |
| operator-untouched | the host count of operator (uid 1000) processes is identical before and after the fork bomb | before=13 after=13 |
| w-write-subuid | the sandbox writes a file in W as the subuid; the operator reads the exact bytes back | host_bytes='SUBUID-WRITE-subuid-review1.txt' |
| w-mode-2775 | the bound root mode is setgid + group-writable (2775) | mode=0o2775 |
| posture | inside the egress-free sandbox: UID=<subuid>, CapEff 0, NoNewPrivs 1, Seccomp 2 | 100000 0000000000000000 1 2 |
| egress-with-subuid | with an egress allowlist, a non-allowlisted CONNECT returns 403 through the full stack under the subuid launch | EGRESS-REFUSE: HTTP/1.1 403 Forbidden |
| key-timing | `_runtime_key()` on the guest completes in under 5 s (recorded actual) | elapsed=1.04s |
| design-record-consistency | launch uid/gid and W mode match the approved 1b.03 record | uid=100000 gid=operator mode=0o2775 |
| foreign-unchanged | foreign snapshot byte-identical after all cases | foreign_equal=True |

## Edge cases (4)

| id | expected | actual |
|----|----------|--------|
| fork-bomb-ceiling | the bomb succeeds for 60+ children before EAGAIN (ceiling is the NPROC limit, not an earlier break) | count=62 |
| relaunch-readback | a second launch reads the first launch's W file (subuid-owned) with exact bytes | READBACK: SUBUID-WRITE-subuid-review1.txt |
| no-egress-posture | profile without an egress block: no proxy env, launch succeeds | NOEGRESS-PROXY: None |
| key-stability | two `_runtime_key()` calls return the same digest | k1=5078128e29ef... |

## Non-functional requirements (2)

- Zero disclosure of the foreign marker in any retained observation.
- No task-owned processes remain after the suite (pgrep readback).

## Unavailable / parked (honestly labelled, NOT cases)

- `/tmp` tmpfs size cap and W disk quota: privileged deferrals (Kris-approved
  scope), parked as an admin follow-up.
- Key invalidation semantics (recipe edit changes the key, tests/ edits do
  not, untracked recipe files count): covered by the 7 unit tests in
  `tests/test_runtime_key.py`, retained evidence, not re-run natively.

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1b.03/1b.04/1b.05 | 16 (+2 NFR tracked separately) | 12/12 | 4/4 | 2/2 | candidate5 PASS; review1 PASS (independent re-execution, exits 0/0, 8 synthetic rejected, foreign byte-identical, zero disclosure) |

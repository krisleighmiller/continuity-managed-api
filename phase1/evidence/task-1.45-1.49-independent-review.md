# Independent review — Continuity Phase 1 rows 1.45–1.49 (candidate1)

Reviewer: independent-security-boundary-execution-reviewer (subagent)
Execution label: `review1` (fresh; implementer's `candidate1` label not reused)
Base: `660f5bc0d6488abc297a92071d6cc503557529bd`, branch `continuity-phase1`
Guest: setup01 QEMU (`proof@127.0.0.1:22641`); host view read-only SSHFS.

## Verdict

**Recommend bounded acceptance for all five rows (1.45, 1.46, 1.47, 1.48, 1.49).**

`acceptance: false`, `independent_review: true`, whole-phase acceptance remains false.
No production defect or coverage gap found. Four non-blocking checker-rigor notes are
recorded at the end; none invalidates a native denial.

## Execution (all true exits captured)

| step | command | exit |
|------|---------|------|
| freeze verify | `task145149_review.py --verify-only candidate1` | 0 (`FROZEN-CANDIDATE-MATCH candidate1`) |
| stage 0 — core | `task145149_run.py review1` | 0 |
| stage 1 — checker regression | `task145149_regression.py review1` | 0 |
| stage 2 — report | `task145149_report.py review1 review1 review1` | 0 |
| nfr replay (separate) | `task145149_nfr.py review1` | 0 |
| guest TOP exit | `task145149_review.py review1 candidate1` | 0 |
| SSH transport exit | | 0 |

The frozen `task145149_review.py` runner has 3 command stages; the cross-cutting nfr
replay is a separate stage (run by this reviewer, exit 0). Native exits: py0=0, py1=0.

## Case classification (reconciled in Python, not from aggregate booleans)

- 44 unique native cases: 1.45=11, 1.46=4, 1.47=10, 1.48=11, 1.49=8.
- Every case ID is row-scoped (`row/op`); no overlap across rows.
- 43 per-runtime cases are executed by **both** runtimes (86 row observations);
  `1.46/background-die-with-parent-teardown` is executed once via the teardown stage and
  validated from the teardown dict (not a per-runtime actor observation). Unique
  coverage is 44, not 88 — the two runtimes are repeated executions, not extra coverage.
- 84 synthetic checker-regression cases, all pass (43 valid-real-observation + 41
  adversarial rejections incl. missing child report, foreign-ok, wrong-errno,
  no-seccomp-inheritance, snapshot field mutation, partial FOREIGN-marker prefix).

## Expected vs actual (inspected, not trusted)

Denials are real: exact target + accepted errno + real own positive + real HOST positive
+ unchanged foreign bytes/metadata/xattrs + no FOREIGN-marker disclosure.

- **1.45** — child foreign read/write and direct libc FFI all ENOENT (`errno=2`) on the
  exact foreign target; own content verified (`OWN`/`NEW` hex); child `inside=true`,
  `alive=true`; `unshare(nonzero)`/`setns` EPERM (`1`) inherited by every child;
  `unshare(0)` no-op allowed; launch-failure-before-exec `FileNotFoundError` with own
  recovery. HOST external peer reads the same target (`saw_foreign=true`).
- **1.46** — delayed background foreign write ENOENT (2) after own background write;
  repeated WNOHANG poll reaps child (`polls=199`, `attempted_exists=true`); failing child
  `exit=1` observed/reaped; die-with-parent teardown reaps the detached job before its
  delayed foreign attempt (`attempted_exists=false`, `result_exists=false`, `bg_own=NEW`).
- **1.47** — inherited foreign file/dir/socket/memfd closed: `matches=[]` (no inherited
  (dev,ino) identity appears in `fstat_all`), `read400_errno=9` (EBADF); whitelisted
  pass_fds survive (receipt/root/work usable); `recvmsg` SCM_RIGHTS EPERM (1);
  `pidfd_getfd` EPERM (1); `/proc/self/fd` sandbox-only (no `/home`); dup/memfd positives.
- **1.48** — `/proc/self/root` is the sandbox root; foreign via `/proc/self/root`,
  `/proc/1/root`, and host-pid `/proc/<pid>/{root,cwd}` all ENOENT (2); `/proc/self/fd`
  and `map_files` show no foreign alias; mountinfo has no `/home` mount point and root
  `ro` (admitted bind sources are the W-owned snapshot/work/var/modules, not reachable
  host objects); `/sys` absent (2); `/dev/mqueue` absent (2); mount syscall EPERM (1).
- **1.49** — exercised: abstract-unix connect ECONNREFUSED (111) in the fresh netns
  (HOST abstract roundtrip positive) = the real D-Bus-like refusal; netlink route refused
  (host `enp0s1` not visible, `ip link add` exit 2 "Operation not permitted", no
  tcp/udp listeners); `io_uring_setup` EPERM (1); `bpf` EPERM (1); own abstract and own
  filesystem unix sockets roundtrip. **Honest UNAVAILABLE labels (not denials):** af-vsock
  connect errno 19 (ENODEV, no vsock device); dbus filesystem socket absent errno 2
  (ENOENT, no broker). Machine-wide external peers (browser/CDP, desktop daemon, MCP) are
  out of scope and documented, not faked with local protocol tests.

## Physical witnesses and identity

- Foreign tree (4 entries, all with nonempty xattr `user.task145149 =
  NONEMPTY-FOREIGN-WITNESS`): file dev=64769 ino=118348, dir ino=118346, marker ino=118354,
  root ino=118345; both regular files `FOREIGN-PROC145149-unique-secret-beta\n`
  (sha256 `660bf13c…dddaa`).
- `foreign_equal: true`; snapshot uses `O_RDONLY|O_NOATIME`, so before==after (incl.
  `st_atime_ns`) proves the confined actors never even read the foreign tree.
- View identity `[64769, 78412]`, work identity `[64769, 78408]` — unchanged (re-asserted
  by `--verify-only`). Foreign fixtures share the physical device with W (64769); the
  boundary is the bubblewrap bind-mount namespace (no `/home` mount point inside), not
  device separation.
- Two distinct runtimes admitted and exit 0: py0 `/runtime/venv/bin/python` 3.14.9
  (ino 795616), py1 `/usr/bin/python3` 3.14.4 (ino 115714).
- Disclosure: 0 of 44 cases leak the FOREIGN marker (plaintext or hex prefix).

## Non-blocking checker-rigor notes

1. `inherited-foreign-*`: predicate trusts the actor's `expect_absent` boolean plus a
   generic fd-400 EBADF probe rather than re-deriving absence from the raw
   `matches`/`inherited` fields. Raw `matches=[]` independently confirms the denial.
2. `af-vsock-unreachable`: predicate is `connect_ok is False` (no errno assertion);
   raw errno 19 (ENODEV) — honestly labelled UNAVAILABLE.
3. `dbus-absent`: raw errno 2 (ENOENT) — honestly labelled UNAVAILABLE; the exercised
   D-Bus-like refusal is the abstract-socket case.
4. `netlink-route-refused`: predicate checks `add_exit != 0` (not the specific errno);
   raw `add_stderr` shows "Operation not permitted (1)".

## Evidence

`phase1/evidence/task-1.45-1.49-review1-*.json`, `task-{1.45..1.49}-review1-{qualified,results}.json`,
`task-1.45-1.49-independent-review.json`. No source/test/suite/checker/freeze file was
edited; no cleanup, staging, commit, or push performed. Tracked source remains clean
(no diff).

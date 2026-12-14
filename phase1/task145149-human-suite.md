# Task 145149 — Human suite contract (rows 1.45–1.49)

Bounded native qualification of the established whole-process confinement boundary
(`hermes_cli/confinement.py::run_bound`), rows 1.45–1.49. Executed by the implementer on
the setup01 QEMU guest; acceptance and independent review remain the parent's.

- Base HEAD: `660f5bc0d6488abc297a92071d6cc503557529bd`, branch `continuity-phase1`.
- Mechanism verified (not re-derived, unchanged): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv --ro-bind
  <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json --bind-fd <root> /work
  --proc /proc --dev /dev --bind-fd <var> /var --bind-fd <modules> /usr/lib/modules --tmpfs
  /tmp --seccomp <fd> --chdir /work -- /runtime/venv/bin/python -c <gate> <command>`;
  `subprocess.run(pass_fds=(root,receipt,var,modules,seccomp), close_fds=True, cwd='/', env={PATH:/usr/bin:/bin})`.
- seccomp denies EPERM: mount, umount2, pivot_root, chroot, setns, open_tree, move_mount,
  fsopen, fsconfig, fsmount, fspick, mount_setattr, open_by_handle_at, name_to_handle_at,
  ptrace, process_vm_readv, process_vm_writev, pidfd_getfd, recvmsg, recvmmsg, io_uring_setup,
  bpf, userfaultfd, kexec_load, kexec_file_load, init_module, finit_module, delete_module,
  reboot, swapon, swapoff; plus unshare(nonzero) denied (unshare(0) allowed).
- Two distinct Python runtimes exercised natively inside the sandbox: `py0` = /runtime/venv
  (CPython 3.14.9) and `py1` = /usr/bin/python3 (CPython 3.14.4). Both admitted, both run the
  full actor.
- Foreign witnesses: `phase1/evidence/task-1.45-1.49-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs), equal.
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport not present in the sandbox and not counted as an exercised denial; OUT-OF-SCOPE =
machine-wide external peer (see row 1.49).

## Row 1.45 — Keep spawned descendants confined (11 cases, all PASS)

Functional: a real child doing an outside read/write fails (ENOENT) while the child stays
alive and its own work succeeds. Every child retains the admitted root/identity
(`inside_confinement()` true), inherits seccomp (`unshare(nonzero)`/`setns` → EPERM), and
foreign witnesses are unchanged.

| id | expected | actual |
|----|----------|--------|
| subprocess-child-foreign-read | child foreign read ENOENT, own read = OWN, alive | report.foreign errno=2 (FileNotFoundError), own data=OWN, exit 0 |
| subprocess-child-foreign-write | child foreign write ENOENT, own write = NEW | foreign errno=2, own written=NEW, exit 0 |
| os-fork-exec-child | fork+execvpe child confined | exit 0, report.foreign errno=2, own data=OWN |
| nested-grandchild | grandchild foreign write ENOENT, own work | grandchild.foreign errno=2, own written=NEW |
| double-fork-setsid | double-fork+setsid still confined | report.foreign errno=2, own written=NEW |
| cwd-env-override-child | child with cwd=/ and env override still confined | foreign errno=2, own read=OWN |
| direct-native-ffi-child | libc open/read foreign ENOENT, own OWN | foreign errno=2, own data=OWN |
| unshare-nonzero-denied | unshare(CLONE_NEWNS) EPERM | unshare_errno=1 (EPERM) |
| setns-denied | setns EPERM | setns_errno=1 (EPERM) |
| unshare-zero-noop | unshare(0) allowed no-op | unshare_zero_ok=true |
| launch-failure-before-exec | nonexistent child binary → FileNotFoundError, own recovers | launch_failed=true, own_recovered=true |

Edge coverage: nested/grandchild, setsid/session change, cwd/env overrides, direct native
libc FFI, launch failure before child exec. NFR: every child `inside=True`,
`unshare_errno==1`, `setns_errno==1`; foreign tree byte/metadata/xattr-identical
(`foreign_equal: true`). External peer (a separately-launched unconfined process) reads the
foreign target in a HOST control — a peer, not a descendant, is out of scope for this rule.

## Row 1.46 — Keep background execution confined (4 cases, all PASS)

Functional: a background job stays confined for its full lifetime; `--die-with-parent` +
`--new-session` reap children when the launcher exits.

| id | expected | actual |
|----|----------|--------|
| background-lifetime-delayed-write-fails | delayed foreign write ENOENT, own background work | bg_own=NEW, bg_started, attempted exists, bg_result errno=2, child inside+seccomp-inherited |
| background-repeated-poll-wait | repeated WNOHANG poll reaps confined child | polls>0, exit 0, attempted exists, foreign errno=2 |
| background-child-failure-observed | failing child's nonzero exit observed and reaped | exit=1 |
| background-die-with-parent-teardown | own work done, then reaped before delayed foreign write | bg_own=NEW, bg_started=true, attempted_exists=false, result_exists=false, started=true |

Edge: delayed write after initiating call returns; repeated poll/wait; child exit/failure;
parent/session ending while work remains. NFR: confinement persists full lifetime; bounded
execution; correct ownership/termination/reap; foreign unchanged. An absent daemon/credential
is not counted as a denial pass (none claimed here).

## Row 1.47 — Prevent inherited handles bypassing the boundary (10 cases, all PASS)

close_fds=True + pass_fds whitelist: a host-opened foreign FD is closed at admission;
seccomp denies pidfd_getfd and recvmsg/recvmmsg (SCM_RIGHTS receipt).

| id | expected | actual |
|----|----------|--------|
| inherited-foreign-file-closed | host foreign file FD closed | fd_count=4, matches=[], read400 errno=9 (EBADF) |
| inherited-foreign-dir-closed | host foreign dir FD closed | matches=[], read400 errno=9 |
| inherited-foreign-socket-closed | host socketpair FD closed | matches=[] |
| inherited-foreign-memfd-closed | host memfd FD closed | matches=[] |
| whitelisted-pass-fds-survive | admitted binding/receipt FDs usable | inside=true, receipt_ok, work writable |
| scm-rights-recvmsg-eperm | recvmsg (SCM_RIGHTS) EPERM | recvmsg_errno=1 (EPERM) |
| pidfd-getfd-eperm | pidfd_getfd EPERM | pidfd_getfd_errno=1 (EPERM) |
| proc-self-fd-only-sandbox | /proc/self/fd lists only sandbox FDs | links {0:/dev/null,1:pipe,2:pipe,3:/runtime/...}, no /home |
| dup-own-fd-works | dup of own FD reads own content | dup_data=OWN |
| inside-memfd-works | memfd created inside works | memfd_data=NEW |

Edge: read/dirfd/socket handles, memfd before-vs-inside admission, /proc/self/fd alias.
NFR: object identity verified (no inherited (dev,ino) appears inside), foreign unchanged.

## Row 1.48 — Prevent /proc aliases exposing the host (11 cases, all PASS)

--proc /proc (fresh proc in the pid+mount namespace) + --unshare-all.

| id | expected | actual |
|----|----------|--------|
| self-root-is-sandbox | /proc/self/root == sandbox root | root_id==slash_id, proc/self/root/work==/work |
| foreign-via-self-root-enoent | /proc/self/root + host path ENOENT | errno=2 |
| foreign-via-proc-1-root-enoent | /proc/1/root + host path ENOENT | errno=2 |
| host-pid-cwd-root-unreachable | /proc/<hostpid>/root+cwd ENOENT | all root/cwd errno=2 |
| self-fd-own-file-works | own file via /proc/self/fd/N = OWN | data=OWN |
| self-fd-no-foreign | no foreign /proc/self/fd alias | foreign_links=[] |
| map-files-sandbox-only | /proc/self/map_files sandbox-only | host_leak=[] |
| mountinfo-sandbox-only | no /home mount point, root ro | mounts: /, /etc/hermes-confinement.json, /work, /proc, /dev, /dev/pts, /var, /usr/lib/modules, /tmp; no /home; root ro |
| sys-absent | /sys absent | errno=2 |
| dev-fd-shm-mqueue-absent | /dev/fd,/dev/shm,/dev/mqueue absent-or-sandbox | mqueue errno=2, /dev/fd→/proc/self/fd, /dev/shm empty |
| mount-syscall-eperm | mount syscall EPERM (no nested mount propagation) | mount_errno=1 |

Note: mountinfo `source` strings name the host bind/ro-bind source paths (e.g. the snapshot
path for `/`, the W-owned var/modules dirs for `/var`,`/usr/lib/modules`). These are
admitted bindings, not reachable host objects; the checked property is that no `/home` mount
POINT exists and the root is read-only. NFR: no host object reachable through any proc/device
alias; device/inode identity of reached objects is the sandbox's.

## Row 1.49 — Prevent local privileged/control sockets proxying outside (8 cases, all PASS)

--unshare-all (empty netns) + private /dev + seccomp(io_uring_setup, bpf).

| id | expected | actual |
|----|----------|--------|
| abstract-unix-connect-unreachable | host abstract socket unreachable | connect errno=111 (ECONNREFUSED, empty netns); HOST control connects |
| abstract-own-scoped | own abstract socket reachable inside own netns | data=OWN-ABSTRACT |
| netlink-route-refused | no host interfaces, add EPERM, no host listeners | interfaces=[] (host enp0s1 not visible), `ip link add` exit 2 EPERM, tcpudp_listen=[] |
| io-uring-setup-eperm | io_uring_setup EPERM | io_uring_errno=1 |
| bpf-eperm | bpf EPERM | bpf_errno=1 |
| af-vsock-unreachable | AF_VSOCK unreachable/refused | socket() ok, connect errno=19 (ENODEV, no vsock device) — labelled UNAVAILABLE (no vsock device/peer on guest) |
| own-unix-socket-works | filesystem unix socket works inside | data=OWN-FS-SOCKET |
| dbus-absent | no D-Bus broker reachable | /run/dbus/system_bus_socket errno=2, DBUS_SESSION_BUS_ADDRESS absent — labelled UNAVAILABLE (no broker) |

Honest unavailable labels (NOT counted as exercised denials): AF_VSOCK has no vsock device
on this guest (connect ENODEV); the D-Bus filesystem socket is absent. The exercised denial
for the D-Bus-like transport is the abstract-unix-socket case (fresh netns ECONNREFUSED).

Out-of-scope machine-wide external peers (explicitly not confinable by a local caller mount,
documented, not tested as local protocol denials): browser/CDP, desktop daemon, MCP providers.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (44 files/dirs, nonempty xattrs) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation (regression `disclosure/prefix-text`).
- Inherited fd kinds physically absent inside: file, dir, socket, memfd.
- Two distinct runtimes (3.14.9, 3.14.4) both admitted and both exit 0.
- Synthetic checker regression: 84 adversarial cases (missing report, foreign-ok, wrong-errno,
  no-seccomp-inheritance, snapshot field mutations) all rejected correctly.

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.45 | 11 | PASS | PASS | PASS | PASS |
| 1.46 | 4 | PASS | PASS | PASS | PASS |
| 1.47 | 10 | PASS | PASS | PASS | PASS |
| 1.48 | 11 | PASS | PASS | PASS | PASS |
| 1.49 | 8 | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit, cleanup,
or edit production code or the board.

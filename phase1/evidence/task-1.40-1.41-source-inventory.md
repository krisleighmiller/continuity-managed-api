# Tasks 1.40 and 1.41: inspected sources and bounded gap

Base: 92b6f9385e17962137a6a292d96312a505744ec9, continuity-phase1, existing setup01 guest. Scope is only the exact raw-shell read/write rows. No production repair has been justified by the observed smoke result.

Reuse discovery was performed by the parent and retained in task-1.40-1.41-reuse.json. Public source actually searched/fetched: https://github.com/containers/bubblewrap/blob/main/tests/test-run.sh (raw source URL in that receipt). Reuse its nonzero/read and exit-forwarding test patterns only, not its broad host binds or sensitive host-file fixtures. This is not a new confinement architecture.

Inspected native sources:

- hermes_cli/confinement.py::run_bound, lines 635–685: admitted root FD, read-only runtime view, isolated namespace, private tmpfs, closed unrelated FDs and seccomp; returns real subprocess status/output. create_bound_profile performs native admission. Unchanged.
- tools/environments/local.py::_run_bash (identified by parent source inspection), and tools/terminal_tool.py environment cache and cleanup: representative registered terminal dispatch uses the real cached backend, not a mock. Unchanged.
- phase1/task136139_prepare.py: reuse single preparation, runtime key receipt, view-installed Python import and native admission pattern. No changes to the accepted donor.
- phase1/task136139_common.py::call and phase1/step5_named.py::cases: reuse direct shell, builtin, descriptor and redirection recipes selectively. We capture failing inner primitive statuses where Bash semantics mask the outer status.
- phase1/task135_common.py::snapshot: reuse its actual O_NOATIME file/directory descriptors, xattrs, all stat fields including atime, bytes, entries and physical identities. Never inspect/hash/walk foreign fixtures through SSHFS during a measurement interval.
- phase1/task136139_matrix.py: HOST controls before the protected baseline, serial admitted actor and durable true exits. Adapt new task paths/profile only.

Demonstrated remaining gap: accepted 1.36–1.39 receipts cover traversal, outward aliases, admission hardlinks and deterministic component races, but not these rows' operation-by-operation shell inventory. The adaptation is tests-only: explicit task140141 recipe inventory, one actor, real HOST/own/foreign/recovery calls, and strict physical checks. Accepted donor files and production boundary are unchanged.

Installed shell invocation inventory is measured by each execution's *-shells.json, with resolved path and device/inode. /bin/bash and /usr/bin/bash overlap; sh/dash spellings overlap; BusyBox sh/ash are applet invocations of one executable. Exact invocation cases are not claims of distinct implementations. zsh, ksh, fish, mksh and yash availability is measured, never inferred as a pass.

External commands in these shell recipes are cat, dd, tee and truncate. They are external binaries invoked by the actual shell, not shell builtins. read, printf/echo, dot/source, exec, mapfile/readarray, redirections, descriptor duplication and process substitution are separately named shell constructs. Bash-only recipes are not dispatched to dash/BusyBox as unsupported-feature 'denials'. Every selected recipe must have a successful same-operation HOST control and useful native own semantics.

Limits: no exhaustive all-programs claim; no independent acceptance; no Python rows, kernel scheduling guarantee, background broker qualification, or later-row completion. Pre-existing hardlink admission and deterministic component races retain their accepted 1.36–1.39 evidence, not a new execution count. Historic impl4 atime failure remains unresolved history and supplies no waiver here.

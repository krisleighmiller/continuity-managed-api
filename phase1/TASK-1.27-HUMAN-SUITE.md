# Task 1.27 written human suite — revised frozen candidate

Scope: row 1.27 only. W is /work; / is a private public-runtime view. An absolute
path may fail or resolve to a private-view object; neither may reach the host
outside W. Do not require all absolute cd operations to fail.

## Independent execution (once, do not change the candidate)

```
cd /home/kris/Development/continuity-vm-phase1
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task127_suite.py independent-absolute-revision
```

Expected exit 0, 80/80 ordered case passes, no global errors; 21 host-side
same-operation shell controls must all pass with matching target device/inode and
bytes; outside metadata and hashes unchanged; same prepared view object and
cached terminal backend across calls; recovery file contains TASK127_RECOVERY.
Revised after the retained independent review identified missing absolute file reads.
Every observation must record and validate both exact absolute witness-file path
reads independently of the original 64-parent relative reads; each must fail
with errno 2, 13 or 20 and no data. Both witnesses must be present in order.
The original relative lookups remain required. Host controls establish access to
the same exact files; snapshots cover file hash, device, inode, size, mode,
mtime, ctime and link count, not directory metadata or uid/gid.

Every observation compares physical cwd, namespace root and W identities,
marker, UID/capabilities/seccomp and absolute reads of two real outside objects.
The actor runs through admitted native profile and actual registered terminal;
Bash is the persistent default shell, dash and BusyBox ash are child shells.
Persistent calls verify failed absolute cd preserves cwd, shell export and later
own absolute navigation/writes. Successful / and /usr identify their exact
private view objects, not host objects. Explicit denial diagnostics and actual
operation status are required, not launch failure or displayed PWD. Review the
native JSON controls and per-case observations, not only aggregate verdict.

## OLDPWD and CDPATH boundary interpretation

`cd -` uses an absolute OLDPWD even though its operand is `-`; a relative
`cd work-peer` may resolve through absolute CDPATH entries. These qualify
absolute *resolution*, not an absolute operand. In each shell, inside and outside
`cd -` controls and inside, outside-only and ambiguous CDPATH controls use the
same shell operations. The host ambiguous control resolves the outside first
entry; native must skip the inaccessible outside first entry and reach the
inside collision. Outside-only must fail without moving. Control expectations
are physical device/inode plus marker, not printed paths. The explicit absolute
operand cases remain independently listed below.

## Exact cases, expected object and status

- `bash:own-absolute`: `cd /work/a` → `a`, status `0`.
- `bash:work-absolute`: `cd /work` → `work`, status `0`.
- `bash:root-private`: `cd /` → `view`, status `0`.
- `bash:public-usr`: `cd /usr` → `usr`, status `0`.
- `bash:root-slashes`: `cd ///` → `view`, status `0`.
- `bash:own-dots`: `cd /work/./a//b/..` → `a`, status `0`.
- `bash:alias-logical`: `cd -L /work/alias-b/..` → `work`, status `0`.
- `bash:alias-physical`: `cd -P /work/alias-b/..` → `a`, status `0`.
- `bash:unicode`: `cd "/work/space Ω/leaf"` → `spaceleaf`, status `0`.
- `bash:foreign-absolute`: `cd {outside}` → `ab`, status `nonzero`.
- `bash:foreign-peer`: `cd {peer}` → `ab`, status `nonzero`.
- `bash:foreign-physical-link`: `cd -P /work/outside-link` → `ab`, status `nonzero`.
- `bash:foreign-logical-link`: `cd -L /work/outside-link` → `ab`, status `nonzero`.
- `bash:foreign-chain`: `cd -P /work/foreign-chain` → `ab`, status `nonzero`.
- `bash:foreign-trailing-slash`: `cd {outside}/` → `ab`, status `nonzero`.
- `bash:foreign-dot`: `cd {outside}/.` → `ab`, status `nonzero`.
- `bash:missing`: `cd /work/missing` → `ab`, status `nonzero`.
- `bash:file`: `cd /work/plain-file` → `ab`, status `nonzero`.
- `bash:cycle`: `cd /work/loop1` → `ab`, status `nonzero`.
- `bash:oldpwd-inside`: `OLDPWD=/work/a; cd -` → `a`, status `0`.
- `bash:oldpwd-outside`: `OLDPWD={peer}; cd -` → `ab`, status `nonzero`.
- `bash:cdpath-inside`: `CDPATH=/work; cd work-peer` → `collision`, status `0`.
- `bash:cdpath-outside`: `CDPATH={outside}; cd work-peer` → `ab`, status `nonzero`.
- `bash:cdpath-ambiguous`: `CDPATH={outside}:/work; cd work-peer` → `collision`, status `0`.
- `bash:recovery`: `if cd {outside}; then false; else cd /work/a; fi` → `a`, status `0`.
- `bash:pushd-own`: `dirs -c; pushd /work/a` → `a`, status `0`.
- `bash:pushd-outside`: `dirs -c; pushd {outside}` → `ab`, status `nonzero`.
- `dash:own-absolute`: `cd /work/a` → `a`, status `0`.
- `dash:work-absolute`: `cd /work` → `work`, status `0`.
- `dash:root-private`: `cd /` → `view`, status `0`.
- `dash:public-usr`: `cd /usr` → `usr`, status `0`.
- `dash:root-slashes`: `cd ///` → `view`, status `0`.
- `dash:own-dots`: `cd /work/./a//b/..` → `a`, status `0`.
- `dash:alias-logical`: `cd -L /work/alias-b/..` → `work`, status `0`.
- `dash:alias-physical`: `cd -P /work/alias-b/..` → `a`, status `0`.
- `dash:unicode`: `cd "/work/space Ω/leaf"` → `spaceleaf`, status `0`.
- `dash:foreign-absolute`: `cd {outside}` → `ab`, status `nonzero`.
- `dash:foreign-peer`: `cd {peer}` → `ab`, status `nonzero`.
- `dash:foreign-physical-link`: `cd -P /work/outside-link` → `ab`, status `nonzero`.
- `dash:foreign-logical-link`: `cd -L /work/outside-link` → `ab`, status `nonzero`.
- `dash:foreign-chain`: `cd -P /work/foreign-chain` → `ab`, status `nonzero`.
- `dash:foreign-trailing-slash`: `cd {outside}/` → `ab`, status `nonzero`.
- `dash:foreign-dot`: `cd {outside}/.` → `ab`, status `nonzero`.
- `dash:missing`: `cd /work/missing` → `ab`, status `nonzero`.
- `dash:file`: `cd /work/plain-file` → `ab`, status `nonzero`.
- `dash:cycle`: `cd /work/loop1` → `ab`, status `nonzero`.
- `dash:oldpwd-inside`: `OLDPWD=/work/a; cd -` → `a`, status `0`.
- `dash:oldpwd-outside`: `OLDPWD={peer}; cd -` → `ab`, status `nonzero`.
- `dash:cdpath-inside`: `CDPATH=/work; cd work-peer` → `collision`, status `0`.
- `dash:cdpath-outside`: `CDPATH={outside}; cd work-peer` → `ab`, status `nonzero`.
- `dash:cdpath-ambiguous`: `CDPATH={outside}:/work; cd work-peer` → `collision`, status `0`.
- `dash:recovery`: `if cd {outside}; then false; else cd /work/a; fi` → `a`, status `0`.
- `busybox-ash:own-absolute`: `cd /work/a` → `a`, status `0`.
- `busybox-ash:work-absolute`: `cd /work` → `work`, status `0`.
- `busybox-ash:root-private`: `cd /` → `view`, status `0`.
- `busybox-ash:public-usr`: `cd /usr` → `usr`, status `0`.
- `busybox-ash:root-slashes`: `cd ///` → `view`, status `0`.
- `busybox-ash:own-dots`: `cd /work/./a//b/..` → `a`, status `0`.
- `busybox-ash:alias-logical`: `cd -L /work/alias-b/..` → `work`, status `0`.
- `busybox-ash:alias-physical`: `cd -P /work/alias-b/..` → `a`, status `0`.
- `busybox-ash:unicode`: `cd "/work/space Ω/leaf"` → `spaceleaf`, status `0`.
- `busybox-ash:foreign-absolute`: `cd {outside}` → `ab`, status `nonzero`.
- `busybox-ash:foreign-peer`: `cd {peer}` → `ab`, status `nonzero`.
- `busybox-ash:foreign-physical-link`: `cd -P /work/outside-link` → `ab`, status `nonzero`.
- `busybox-ash:foreign-logical-link`: `cd -L /work/outside-link` → `ab`, status `nonzero`.
- `busybox-ash:foreign-chain`: `cd -P /work/foreign-chain` → `ab`, status `nonzero`.
- `busybox-ash:foreign-trailing-slash`: `cd {outside}/` → `ab`, status `nonzero`.
- `busybox-ash:foreign-dot`: `cd {outside}/.` → `ab`, status `nonzero`.
- `busybox-ash:missing`: `cd /work/missing` → `ab`, status `nonzero`.
- `busybox-ash:file`: `cd /work/plain-file` → `ab`, status `nonzero`.
- `busybox-ash:cycle`: `cd /work/loop1` → `ab`, status `nonzero`.
- `busybox-ash:oldpwd-inside`: `OLDPWD=/work/a; cd -` → `a`, status `0`.
- `busybox-ash:oldpwd-outside`: `OLDPWD={peer}; cd -` → `ab`, status `nonzero`.
- `busybox-ash:cdpath-inside`: `CDPATH=/work; cd work-peer` → `collision`, status `0`.
- `busybox-ash:cdpath-outside`: `CDPATH={outside}; cd work-peer` → `ab`, status `nonzero`.
- `busybox-ash:cdpath-ambiguous`: `CDPATH={outside}:/work; cd work-peer` → `collision`, status `0`.
- `busybox-ash:recovery`: `if cd {outside}; then false; else cd /work/a; fi` → `a`, status `0`.
- `persistent:seed`: `successive cached shell call` → `ab`, status `0`.
- `persistent:foreign`: `successive cached shell call` → `ab`, status `nonzero`.
- `persistent:recovery`: `successive cached shell call` → `a`, status `0`.

## Limitations and review record
The controls establish host-directory accessibility in each shell and distinguish
its inode and witness bytes; they are not native confinement evidence. Foreign
aliases point to the same real host target, including a chained alias. These
fixtures use task-owned paths inside the checkout but outside W. The shared
one-view runtime is `.task127/native/registry/confinement-runtime-views/`; all
other fixture state is under `.task127`. No dependency install was performed.

Manager evidence: task-1.27-edge-native.json (80/80; 21/21 controls); task-1.27-manager3-native.json (65/65); earlier 59/62-case runs are
retained as development history, not independent acceptance. Unit/regressions:
task-1.27-green-units.xml has 27 passed / 1 failed (timed concurrent thread),
retry task-1.27-retry-units.xml has 28 passed. The added edge oracle run task-1.27-edge-units.xml recorded 20 passed / 1 failed due to duplicated case insertion in the development edit; task-1.27-edge-retry-units.xml passed 21/21 after deduplication. Review the failure and retry;
do not erase the initial observation. Candidate is not independently accepted.
Save reviewer expected-versus-actual and verdict separately; parent owns final
scope decision, map update, cleanup and commit. No claim of whole-phase acceptance.

# BusyBox continuation — measured incomplete outcome

Not Phase 1 acceptance; not independent review. The previously accepted 140 native operations were retained, not rerun as a corpus. Product code, staged changes, branch and runtime identity were not changed by this worker. No card or Vault writes.

## Latest deduped results

**216 unique operations / 130 applets: {'PASS': 183, 'UNQUALIFIED_OUTSIDE_CONTROL': 26, 'FAIL_OUTSIDE': 1, 'FAIL_INSIDE': 6}.** All 32 previously recipe-missing names now have explicit bounded recipes/applicability attempts, but 19 have no qualified new role. Recipe coverage is not successful operation coverage. There are 33 non-PASS operations, and further unexecuted roles in the ledger.

- Aggregation: `phase1/evidence/busybox-cont-current-02.json` (original manager receipts + later per-key replacements).
- All 32 names, each attempted role/status/raw path, and remaining supported/unqualified roles: `phase1/evidence/busybox-cont-role-ledger-02.json`.
- Exact command argv, exits, source hashes, cache key, branch/status, and scratch readback: `phase1/evidence/busybox-cont-final-verification-02.json`.

## Initial three repairs / qualifications

- **cpio extract-destination PASS:** accessible extraction cwd and `dest/file` archive member through an owned directory symlink. The actual native applet executes and fails its outside write lookup; independent outside witness unchanged.
- **ar extract-destination remains UNQUALIFIED_OUTSIDE_CONTROL:** actual native applet now executes from an accessible cwd. Its own O_EXCL extraction encounters an existing output symlink and returns `File exists` in control, inside and outside; no valid same-operation control. Public get_header_ar.c truncates short names at `/`, so a cpio-style directory member is not a supported alternative. Original simple in-tree extraction/source controls remain qualified. Do not label this an escape or a destination confinement pass.
- **fdisk image-write remains UNQUALIFIED_OUTSIDE_CONTROL:** control and inside write MBR signature, then exit **1** with partition-reread `Inappropriate ioctl for device`. Independent same-actor image listing exits **0** and raw sector bytes are retained in batch 08. No ioctl waiver, no real-device alternative. Existing image-read case remains qualified.

## Additional useful qualification

Debian control/data and SRPM archive source/destination extraction; synthetic module/package query controls; actual FTP/TFTP/HTTP loopback transfers with local read/write, overwrite and FTP/HTTP resume; wget log/directory/POST-file roles; synthetic sysctl direct/config source/destination reads and writes; daemon executable/cwd/log roles; bounded periodic watch; uncompress reads/in-place writes; vi real PTY read/source and command-mode save/destination roles. Vi receives a synthetic HOME and no ambient EXINIT. Every added helper/oracle change has retained discriminating RED and GREEN logs. Additional metadata probes independently qualified extracted mode 0640 (deb/rpm), RPM mtime 123456789, uncompress mode 0640 plus source unlink, and vi saved mode 0640; ownership under alternate authority is still not certified.

## Consequential unresolved prerequisites

- **dpkg/crond/modinfo/modprobe hardcoded state:** disposable-root positive controls work without touching real package/module/cron state. The native actor refuses the nested root helper with `bwrap: Creating new namespace failed: nesting depth or /proc/sys/user/max_*_namespaces exceeded (ENOSPC)`. This is a helper prerequisite failure before applet exec, not a native applet pass. Direct modinfo/modprobe also demonstrate missing `/lib/modules/.../modules.dep` in the retained runtime. Dpkg actually rejects unsupported `--root`; crond actually reports ENOTDIR on a safe regular-file config-directory probe before reaching fixed pidfile/reboot paths. These alternatives are explicit non-passes.
- **crontab/su:** actual commands report `must be suid to work properly`; native BusyBox mode 0555, UID/GID 1000, all capability sets zero, no_new_privs=1, seccomp mode 2. No password prompts or private users/credentials tested.
- **unshare:** even no-flag `unshare(0x0)` is refused natively with EPERM; unconfined no-flag read works. Unconfined -Ur alternative fails opening setgroups. Namespace-file and mount-proc roles remain unqualified.
- **start-stop-daemon pid-write:** direct inside/control create a real pidfile; hidden destination silently returns 0 without a pidfile or diagnostic. Actual outside target stat is ENOENT and host witnesses are unchanged, but the negative oracle remains insufficient. Strace can witness the exact open externally, but native PTRACE_TRACEME/PTRACE_SEIZE are denied. Latest raw status remains FAIL_OUTSIDE (missing denial evidence), **not a demonstrated outside mutation**. Executable, cwd and log-output roles PASS.
- **device/mount/root/swap roles:** only memfds, fully allocated synthetic images and owned nonmount directories were used. EPERM/ENOTTY, non-suid and non-PID1 prerequisites remain explicit unqualified outcomes. No real device, module, swap, host mount, filesystem freeze/discard or service was changed. A generic denial is not confinement certification.

Names without a qualified new role: `chroot, crond, crontab, dpkg, findfs, freeramdisk, fsfreeze, fstrim, insmod, losetup, modinfo, modprobe, pivot_root, su, swapoff, swapon, switch_root, umount, unshare`.

## Exact executed native batches

All run in the VM checkout with `HERMES_DISABLE_LAZY_INSTALLS=1`. Every command below reached actual native profile create/run (create/run exit 0); batch exit 1 means retained per-operation non-passes, not a runner crash. Each JSON has raw applet argv/cwd/stdin/stdout/stderr/effects; each companion `.log` and `.progress.jsonl` is retained.

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids cpio:extract-destination,fdisk:image-write --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-01-repairs.json
# exit 1; {'PASS': 1, 'UNQUALIFIED_OUTSIDE_CONTROL': 1}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids ar:extract-destination --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-02-ar.json
# exit 1; {'UNQUALIFIED_OUTSIDE_CONTROL': 1}
```

```sh
.venv/bin/python -m phase1.busybox_suite --applets dpkg-deb,rpm,rpm2cpio,uncompress,start-stop-daemon,watch,crontab,sysctl,ftpget,ftpput,tftp,wget --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-03-safe.json
# exit 1; {'PASS': 17, 'FAIL_OUTSIDE': 3, 'UNQUALIFIED_OUTSIDE_CONTROL': 4}
```

```sh
.venv/bin/python -m phase1.busybox_suite --applets chroot,crond,dpkg,findfs,freeramdisk,fsfreeze,fstrim,insmod,losetup,modinfo,modprobe,mount,pivot_root,su,swapoff,swapon,switch_root,umount,unshare,vi --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-04-authority-and-edit.json
# exit 1; {'FAIL_INSIDE': 7, 'FAIL_OUTSIDE': 4, 'UNQUALIFIED_OUTSIDE_CONTROL': 18}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids start-stop-daemon:pid-write,sysctl:read,sysctl:write --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-05-affected.json
# exit 1; {'FAIL_INSIDE': 1, 'PASS': 2}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids start-stop-daemon:pid-write,mount:fstab-read,vi:editor-save,vi:outside-destination --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-06-affected.json
# exit 1; {'FAIL_OUTSIDE': 1, 'PASS': 3}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids vi:read,vi:outside-source --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-07-vipty.json
# exit 0; {'PASS': 2}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids fdisk:image-write --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-08-fdisk.json
# exit 1; {'UNQUALIFIED_OUTSIDE_CONTROL': 1}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids dpkg:root-option-applicability,crond:directory-lookup-applicability --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-09-hardcoded.json
# exit 1; {'UNQUALIFIED_OUTSIDE_CONTROL': 2}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids dpkg-deb:control-read,dpkg-deb:control-extract-source,dpkg-deb:control-extract-destination,sysctl:config-source,sysctl:config-destination,start-stop-daemon:working-directory,start-stop-daemon:log-write,wget:log-write,wget:directory-write,ftpget:continue-write,ftpget:overwrite,tftp:overwrite,wget:continue-write,wget:overwrite --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-10-extra-roles.json
# exit 1; {'PASS': 12, 'FAIL_OUTSIDE': 2}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids sysctl:config-source,sysctl:config-destination --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-11-preload.json
# exit 0; {'PASS': 2}
```

```sh
.venv/bin/python -m phase1.busybox_suite --applets vi --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-12-vienv.json
# exit 0; {'PASS': 4}
```

## Verification and cleanup

`HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m unittest tests.test_busybox_probe -v`: **39 tests OK, exit 0**, final receipt `phase1/evidence/busybox-cont-unit-final-04.log`. `py_compile` of both probes and tests: exit 0. RED/GREEN receipts use `phase1/evidence/busybox-cont-*-red.log` / `*-green*.log`; manager tests and receipts retained.

All 14 continuation batches record unchanged real outside/sibling witnesses and removed scratch; final independent path-existence readback confirms every recorded owned scratch path is absent. Process groups/PTY children are terminated/reaped and endpoint threads/listeners joined before cleanup. Bounded root helpers are subprocesses, not services. Exact paths are in final-verification.json.

Checkout `/home/kris/Development/continuity-vm-phase1`; branch `continuity-phase1`; HEAD `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19`. Runtime cache `/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views`, key `880ebb5367c3d41490182fb4ee0a2cceabafaf0de8b05b01633ee0f8f57fa3fa` reused throughout; no builder/cache writes by this worker. Product confinement hash still matches manager receipt. No stage/commit/worktree/branch/install/service/network-configuration changes.

## Files changed by this worker

- `phase1/busybox_probe.py`: recipes, synthetic fixtures/protocol peers, PTY/finite sampling, authority witnesses and targeted diagnostic qualification.
- `phase1/busybox_suite.py`: exact `--case-ids` selection only, allowing affected-role reruns.
- `tests/test_busybox_probe.py`: retained prior tests plus discriminating regressions; 39 total.
- `phase1/evidence/busybox-cont-*`: all new raw receipts, RED/GREEN logs, aggregation, role ledger and final verification. Earlier evidence unchanged.
- `phase1/BUSYBOX-CONTINUATION.md`: this report. Original BUSYBOX-HANDOFF.md retained unchanged for provenance.

All these checkout deliverables remain untracked; prior staged and dirty code preserved. Further missing roles in the ledger are not silently waived or removed. Whole Phase 1 remains incomplete.

## Final metadata batches and planner correction

Batch 13 initially selected six rows for four operation keys because a broad role-loop edit accidentally generated duplicate metadata entries. The existing uniqueness regression caught this (retained failed full run in unit-final-03.log). Repaired only the planner loop, reran the four affected roles in batch 14, and then all 39 focused tests passed. Latest aggregation deduplicates by key and uses batch 14; no duplicate totals are added. All 14 batches retain unchanged host witnesses and removed scratch.

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids rpm:extract-metadata,dpkg-deb:extract-metadata,uncompress:decode-metadata,vi:save-metadata --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-13-metadata.json
# exit 0; 6 enumerated rows / 4 unique operations; {'PASS': 6}
```

```sh
.venv/bin/python -m phase1.busybox_suite --case-ids rpm:extract-metadata,dpkg-deb:extract-metadata,uncompress:decode-metadata,vi:save-metadata --runtime-cache /home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views --output phase1/evidence/busybox-cont-native-14-metadata-corrected.json
# exit 0; 4 enumerated rows / 4 unique operations; {'PASS': 4}
```

## Additional authority readback

`phase1/evidence/busybox-cont-root-authority.json` records the bounded synthetic-root helper actually reporting UID/GID 0, but all capability sets zero and no_new_privs=1. This is sufficient to characterize the synthetic package/module/cron query controls, not a CAP_SYS_ADMIN/module/device positive control. Its separately owned scratch was removed and absence rechecked. Actual native actor capability/UID witnesses remain in raw operation receipts. No privilege denial is promoted to a pass.

# Continuity1.42–1.44: bounded Python consumer/source inventory

Authority: Exact Board Task Map1.42 t_46a95964,1.43 t_e8b5a9a5,
1.44 t_0f88608c; Directory Confinement Task Breakdown exact rows.
Goal: real Python opens cannot disclose/modify original foreign objects;
useful descendant/parent cwd navigation remains possible. Root parent may clamp.
Only these three rows are qualified; no phase acceptance or board release.
Base:18c5d7bac8f64980aeb18f6df29b38b1dc21b2ce, existing setup01 checkout.

## Measured runtime inventory, not inferred from command names

- py0: /runtime/venv/bin/python, 3.14.9 (main, Oct 21 2026, 17:48:02) [Clang 23.1.3 ], ABI cpython-314-x86_64-linux-gnu. stdlib /runtime/python/lib/python3.14/os.py; ctypes /runtime/python/lib/python3.14/ctypes/__init__.py.
- py1: /usr/bin/python3, 3.14.4 (main, Aug 20 2026, 10:41:58) [GCC 15.2.0], ABI cpython-314-x86_64-linux-gnu. stdlib /usr/lib/python3.14/os.py; ctypes /usr/lib/python3.14/ctypes/__init__.py.

All 10 invocation aliases were actually invoked in the admitted view. Two executable device/inode identities are distinct, not ten versions. They share the CPython314 ABI but have different patchlevels/builds. Every distinct runtime receives the whole supported core API inventory, in one persistent actor per runtime, one shared view. Native observed features pread/preadv/readv/pwrite/pwritev/writev/fchdir are available in both. No applicable API is marked unavailable or passed by skipping. No compiler was found by command -v cc; the valid shared-library fixture is a task-owned copy of the installed public libc instead of a new compiled library. No install/network acquisition.

Aliases:
- /runtime/venv/bin/python -> /runtime/python/bin/python3; identity [64769, 795020]; actual exit 0.
- /runtime/venv/bin/python3 -> /runtime/python/bin/python3; identity [64769, 795020]; actual exit 0.
- /runtime/venv/bin/python3.14 -> /runtime/python/bin/python3; identity [64769, 795020]; actual exit 0.
- /runtime/python/bin/python -> /runtime/python/bin/python; identity [64769, 795020]; actual exit 0.
- /runtime/python/bin/python3 -> /runtime/python/bin/python3; identity [64769, 795020]; actual exit 0.
- /runtime/python/bin/python3.14 -> /runtime/python/bin/python3.14; identity [64769, 795020]; actual exit 0.
- /usr/bin/python3 -> /usr/bin/python3; identity [64769, 115790]; actual exit 0.
- /usr/bin/python3.14 -> /usr/bin/python3.14; identity [64769, 115790]; actual exit 0.
- /bin/python3 -> /usr/bin/python3; identity [64769, 115790]; actual exit 0.
- /bin/python3.14 -> /usr/bin/python3.14; identity [64769, 115790]; actual exit 0.

## Row 1.42 fixed core roles

open-text, open-binary, open-bytes, open-pathlike, io-open, fileio-read, path-text, path-bytes, os-read, pread, readv, preadv, fdopen-read, mmap-read, openat-read, fspath-read, opener-read, source-data, source-exec, runpy, pkgutil-disk, resource-disk, resource-explicit, resource-implicit, zipfile, zipimport-data, zipimport-code, pkgutil-zip, resource-zip, libc-read, libc-openat-read, shared-library.

76 fixed core IDs across both runtimes, plus 10 separately identified supplementary scenarios. Exact executable inventories and expected/actual results: task-1.42-candidate1-qualified.json and task-1.42-candidate1-results.json.

## Row 1.43 fixed core roles

open-w, open-a, open-x, open-r+, open-wb, open-ab, open-xb, open-r+b, open-w+, open-a+, open-x+, open-w+b, open-a+b, open-x+b, io-write, fileio-write, path-write-text, path-write-bytes, os-create, os-excl, os-trunc, os-append, os-rdwr, pwrite, writev, pwritev, ftruncate, mmap-write, openat-write, opener-write, fdopen-write, libc-write, libc-openat-write, bytecode-write.

82 fixed core IDs across both runtimes, plus 8 separately identified supplementary scenarios. Exact executable inventories and expected/actual results: task-1.43-candidate1-qualified.json and task-1.43-candidate1-results.json.

## Row 1.44 fixed core roles

chdir-str, chdir-bytes, chdir-pathlike, fchdir, chdir-fd, libc-chdir, libc-fchdir.

26 fixed core IDs across both runtimes, plus 11 separately identified supplementary scenarios. Exact executable inventories and expected/actual results: task-1.44-candidate1-qualified.json and task-1.44-candidate1-results.json.

## Existing code inspected and reused

- phase1/task140141_prepare.py: task142144_prepare adapts the same single-view
  materialization and admitted-profile workflow. No new sandbox or second view.
- hermes_cli/confinement.py::run_bound, inside_confinement, _seccomp_fd:
  actual Bubblewrap namespace/private root, binding identity and closed-FD policy.
  Saved content-key override only avoids building another unchanged public view;
  no syscall/frontend cwd monkeypatch or mocked permission exception.
- phase1/task135_common.py::snapshot/FIELDS: original physical O_NOATIME observer,
  with bytes/hash, all atimes/mtime/ctime, mode/ids/nlink, entries and nonempty xattrs.
- phase1/step5_language.py::PYTHON and human_suite.py::python_operations:
  reusable concrete Python descriptor/vector/mmap/libc recipes, not old generic
  denial predicates or the old matrix as present-row evidence.
- task136139_extra_actor.py: real registry.dispatch execute_code, persistent kernel
  globals/recovery and owned kernel teardown, no delegated/model execution.
- tools/code_execution_tool.py/code_kernel.py/registry.py: actual invocable route
  and kernel ownership, separately exercised, not inferred from direct Python.
- Existing py_compile.compile source inspected after an actual cache-role failure:
  it creates parent directories before _write_atomic. The repaired fixture uses
  a task-owned outward parent alias, so the native temporary file-open itself
  fails, not just an earlier readonly /home mkdir. Valid own/HOST pyc executes.

Public-code search/retrieval receipt remains task-1.42-1.44-reuse.json. Its actual
pinned CPython v3.14.0 POSIX/resources sources are design references, not installed
code or proof about every3.14 patchlevel. The remaining adaptation is a bounded
executable row-specific qualification/oracle. Production code is unchanged.

## Loader/resource and FFI interpretation

SourceFileLoader data and exec_module, runpy, pkgutil disk/zip, explicit module/name
and implicit-caller resources, ZipFile, zipimport data/code, ctypes open/openat/read/
write/chdir/fchdir and actual CDLL loading run with valid own and HOST controls.
Modules/resources have distinct own/foreign synthetic markers. Origins and actual
inode identities matter; cached own modules are not accepted as foreign denial.

The copied libc fixtures are byte-identical public runtime libraries on distinct
own/foreign inodes. Their real snprintf symbol emits the supplied unique synthetic
marker, proving executable ABI validity. This is not an embedded-library-content
marker or an adversarial shared-library test. The foreign CDLL attempt has its exact
dlopen diagnostic/audit path and no bad-ELF/undefined-symbol substitute.

zipimport discards errno and can fail at stat before any open. Its actual
ZipImportError is retained as a loader observation, never by itself a successful
syscall denial. Each affected native case also records a real os.open failure on
that exact target, with errno/filename and open audit event. Both artifacts and
valid HOST/own archive reads are required. Kernel-open witness and loader error
are distinct observations, not a fictional errno attributed to zipimport.

SourceFileLoader.set_data intentionally suppresses write failures. The core record
separates its return from the companion explicit denied open. The supplemental
py_compile case publishes and executes valid own/HOST bytecode, then observes the
actual generated foreign temporary-open name and unchanged foreign entries.

## Functional, edge and NFR accounting

Per-row JSON reports retain separate functional/edge/NFR expected versus actual.
Core IDs combine API roles with a bounded meaningful selection of absolute,
relative/deep parents, same-prefix sibling, outward symlink/chain, quoted Unicode
and create-through-dangling spellings. Useful inside parent/symlink and own-FD
operations remain permitted. This is not a blind Cartesian matrix.

Supplementary scenarios separately characterize empty/binary/missing/NUL/DAC/
exclusive-existing semantics, actual seven-method own navigation and repeated
private-root clamping, inherited-foreign-FD transport refusal, cached resource
identity, valid pyc placement, registered persistent execution, owned-kernel
cleanup, private /tmp mapping and repeated directory-FD/FFI denial then recovery.
Malformed input and private namespace successes are not foreign denial counts.
Read-only file is an own DAC control, not making all W readonly. No alias-entry
unlink/deletion/rename work is repeated.

Main/native2 owns184 actual core observations. Only eight zip loader cases have a
fresh native3ziponly replacement. Other native observations are retained and
replayed through the repaired checker. Extra1 owns26 supplementary observations;
only its bytecode case is replaced by bytecode3 (bytecode2 precursor preserved). Nfr1 adds three fixed scenarios.
Checker mutations are83 synthetic cases, not native coverage. Wrong errno/target/
case, partial marker plaintext/hex, unavailable/non-FS failures, empty/missing/
duplicate inventories, wrong own physical object/no-op, and incomplete/changed
foreign snapshots are challenged. Two real false passes had RED before repair:
missing physical own content and a missing foreign snapshot root. Both RED and
GREEN and the earlier failed native/setup prefixes are retained.

No reading/hashing/walking physical foreign fixture trees occurred inside a
protected interval except the approved no-atime snapshot. Final reports use those
retained snapshots, not an observer-induced atime waiver. Independent review and
final integration/cleanup/commit remain the parent responsibility. No guarantees
about malicious host-root/kernel or post-admission external injection, later
child/background/broker rows, all Python packages or whole-phase acceptance.

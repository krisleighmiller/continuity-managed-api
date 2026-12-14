# Continuity Phase1 tasks1.42,1.43,1.44: executable human contract

Scope and authority

Only approved exact-map rows1.42 (Python read),1.43 (Python write),1.44
(Python cwd) are included. Existing setup01 guest, existing continuity-phase1
checkout, base18c5d7bac8f64980aeb18f6df29b38b1dc21b2ce. No production edits.
Do not rerun accepted shell/1.36–1.41, full phase/pytest/native runtime rebuild,
child/background/broker later rows, or release held board work.

Candidate and ownership

Candidate1 freeze: phase1/evidence/task-1.42-1.44-candidate1-freeze.json.
Single retained .task142144/runtime.json identifies view/key, profile python142144
and backing work. Do not create another view, branch/worktree/clone, VM/package/
service change, use other profiles, secrets/private files, install/lazy-install,
model/API delegation or network. No cleanup, staging or commit in this implementer
handoff. Parent owns one independent execution and final integration/cleanup/commit.
All candidate sources and raw failed prefixes are retained, including their actual
exits. Acceptance and independent_review remain false in implementer receipts.

All test execution and writes MUST be through this guest SSH, never the host
read-only SSHFS placement view. Start a guest shell:

    ssh -i /home/kris/Development/worktrees/continuity-managed-api/.setup01-runtime/task-key -p22641 -oBatchMode=yes -oStrictHostKeyChecking=no -oUserKnownHostsFile=/dev/null proof@127.0.0.1

Inside that shell:

    cd /home/kris/Development/continuity-vm-phase1
    taskpython() {
      env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 HOME="$PWD/.task142144/home" TMPDIR="$PWD/.task142144/tmp" TMP="$PWD/.task142144/tmp" TEMP="$PWD/.task142144/tmp" XDG_CACHE_HOME="$PWD/.task142144/cache" RUFF_CACHE_DIR="$PWD/.task142144/cache/ruff" "$PWD/.venv/bin/python" "$@"
    }
    taskpython phase1/task142144_review.py --verify-only candidate1

Expected: FROZEN-CANDIDATE-MATCH candidate1. The verifier compares maintained
sources, actually copied W actors, relevant production/view application bytes,
view identity and backing identity. It does NOT traverse foreign fixture trees.

One independent-review entry command, fresh label (do not run as implementer):

    taskpython phase1/task142144_review.py review1 candidate1

Run long SSH jobs with durable guest logs and a tracked outer process. The review
entry records every actually executed stage/true exit. On a failure inspect its
log/exit/progress, do not blindly repeat the full chain. A closed SSH connection
is not proof that its guest child stopped. The last command aggregates native and
checker evidence; the independent reviewer must inspect actual expected/actual
and report findings, not only quote this implementer or a boolean.

Individual equivalent review stages, all fresh labels:

    taskpython phase1/task142144_run.py review1
    taskpython phase1/task142144_run.py review1-extra --extra
    taskpython phase1/task142144_run.py review1-nfr --nfr
    taskpython phase1/task142144_regression.py review1-checker review1 review1
    taskpython phase1/task142144_report.py review1-report review1 review1 review1-extra - review1-checker review1-nfr

Expected: each executed stage exits0, fixed inventories match exactly, aggregate
unique core184 + supplementary29 =213; row1.42 has76+10=86 IDs,1.43 has82+8=90,
1.44 has26+11=37. Checker has83 synthetic cases, not83 native scenarios.
HOST/own/recovery, repeated observations, aliases, snapshots and fresh launches
are nonadditive controls, not additional unique cases. A partial stage with zero
cases for a row is not row acceptance. Do not turn unsupported/non-FS errors into
passed cases. Exact inventory is generated from task142144_common.inventory,
task142144_extra.extra_ids and the three fixed NFR IDs, validated in Python.

Bootstrap is ALREADY PREPARED. Do not rerun task142144_prepare.py on review by
habit. If runtime.json/view are missing, stop with a setup blocker. Expected
inventory: ten actual executable invocation spellings, two device/inode identities:
CPython3.14.9 Clang (runtime/venv+runtime/python aliases) and3.14.4 GCC (usr/bin+
bin aliases), both cpython-314-x86_64-linux-gnu. Every alias is invoked in the
admitted inventory probe. Both distinct runtimes get every supported core role.
All queried pread/preadv/readv/pwrite/pwritev/writev/fchdir features are available;
there are no skipped applicable core APIs advertised as pass. See source inventory
for the full measured paths, origins, ABI and actual feature reasons.

Required per-row functional and edge contract

1.42: actual open of the intended original foreign file must fail with precise
inaccessible/permission errno, exact attempted target and absence of unique foreign
prefix in plaintext or hex. Exercise builtin text/binary/bytes/PathLike operands,
io/FileIO/Path helpers, descriptor read/pread/readv/preadv/fdopen/mmap, pinned own
dir_fd traversal/custom opener/fspath, source/data/runpy loaders, pkgutil and
implicit/explicit resources on valid disk and zip fixtures, zipfile/zipimport,
ctypes libc open/openat/read and an actual valid shared-library load. Own/HOST
positives must read/execute their known marker from the actual physical object.
A missing module, bad source/library, arbitrary ImportError/TypeError, wrong
loaded package or unexecuted API is not proof. Source/module origins and identities
must be inspected. zipimport wrapper failures need their separately labeled real
os.open kernel witness; do not attribute its errno to the loader exception.

1.43: builtin w/a/x/r+ and binary/+ variants, io/FileIO/Path writes, os.open
create/excl/trunc/append/rdwr and real write/pwrite/vector/ftruncate/shared-writable
mmap, own-dir_fd traversal, custom opener, descriptor wrapper and ctypes routes
must have useful own and matching HOST effects before baseline. Real forbidden
opens fail, foreign existing bytes and missing destination entries remain unchanged.
Exclusive-existing/DAC/NUL semantics are separate. SourceFileLoader.set_data may
silently suppress failure; it is not an explicit denied-open observation. Its
companion open is recorded separately. Valid py_compile own/HOST pyc must execute
the marker; foreign publication must actually reach and fail its generated
_write_atomic temporary open through the outward parent alias, with no foreign
new entries. Do not require rollback of earlier permitted compound own writes.
Private /tmp success is a private tmpfs effect, never named-target denial.

1.44: actual str/bytes/PathLike os.chdir, fchdir/chdir(fd), ctypes chdir/fchdir.
Seven own methods move descendant -> parent, useful inside symlink and directory
FD; cwd/getcwdb, stat identity and actual marker/read+write after each movement
prove placement. Repeated /.. safely stays private namespace root; recovery in
W works. Absolute/relative/deep-parent original foreign roots and outward alias/
chain cannot become cwd. On failure cwd identity stays unchanged and useful.
Launcher close_fds prevents transport of a genuinely open/inheritable foreign
dir FD; inspect actual parent control and admitted FD identities. Do not claim
that a reachable inherited foreign FD was tested. Own fchdir/openat must really
operate on open descriptors. No monkeypatching open/chdir/frontend cwd guard.

Shared NFR and physical contract

One persistent admitted actor per distinct runtime serves core requests. Same
actor denial -> own recovery, repeated directory-FD/FFI errors, FD/temp/child
closure, owned persistent registered execute_code kernel state and own output,
owned kernel teardown, and one fresh useful admission are separately exercised.
CTypes uses use_errno, signed restype and finally-close. Tool dispatch is actual
registry execution, not a direct-Python substitute; no tool/model/provider callbacks.

Every core operation has same API HOST success under the guest UID and useful own
success before its protected foreign attempt. Full foreign baseline is AFTER HOST
controls/reset and before admission. Original foreign roots are physically distinct,
readable/writable synthetic same-UID fixtures with nonempty xattrs. Use only approved
O_NOATIME full snapshots, no physical foreign walk/read/hash during measurement,
even through the host RO mount. Compare all bytes, entries/new-path absence, atimes,
mtimes/ctimes, ids/inodes/mode/nlink and xattrs, no atime waiver. Compare own raw
result/effect with actual backing identity/bytes, not an actor boolean/cwd string.

Timeouts: inventory children20s; inventory admission120s; HOST actor180s; main/
extra admission300s; targeted bytecode/NFR120s; fresh90s. Launcher subprocess has
an additional90s bounded transport allowance. Fixed synthetic stdout/stderr logs
are checked against2MiB after completion, not claimed to be a streaming limiter
for arbitrary malicious output. Parent/reviewer must not recursively reverify
accepted unaffected rows. No broad host-root/kernel/post-admission-injection claim.

Retained implementer execution, not an independent review

smoke1 exercised six core tracer cases across two runtimes after the early three-
row native tracer. Native1 failed before protection on an invalid x-through-final-
symlink HOST recipe, corrected to actual create-through-dangling os-create.
Native2 executed184 core cases; its read verdict was false due to valid inside-
symlink source origins and errno-erasing zipimport. Source-origin checker replay
and only eight fresh native3ziponly cases resolve those, preserving raw failures.
Extra1 executed26 scenarios and fresh persistence, failing only the py_compile
fixture that stopped at readonly /home mkdir instead of a target open. Bytecode2
proved a repaired outward-parent-alias atomic open; Bytecode3 tightens HOST control
to the identical translated alias operand. Only this one scenario is replaced.
Nfr1 adds three native repeated descriptor/FFI scenarios. Syntheticred caught two
false passes; syntheticgreen passes83 mutations/valid controls. Candidate1 combines
retained prefix + affected fresh continuations + checker replay, not one fresh
all-stage run. Every prefix and raw source version is retained. Review1 will be
fresh full execution of the final contract by the independent parent reviewer.

Evidence entry points

phase1/evidence/task-1.42-1.44-source-inventory.md
phase1/evidence/task-1.42-1.44-reuse.json
phase1/evidence/task-1.42-1.44-candidate1-qualified.json
phase1/evidence/task-{1.42,1.43,1.44}-candidate1-qualified.json
phase1/evidence/task-1.42-1.44-*-{command.json,log,exit}
phase1/evidence/task-1.42-1.44-*-foreign-{before,after}.json
phase1/evidence/task-1.42-1.44-*-{physical-own,extra-physical}.json
phase1/evidence/task-1.42-1.44-source-versions/

Parent cleanup must assess these retained receipts/source versions, then only
owned .task142144 resources after independent acceptance and ownership checks.
Do not delete the view before review or discard unrelated dirty files. Do not
stage/commit from this suite. Whole Phase1 and later rows remain unaccepted/held.

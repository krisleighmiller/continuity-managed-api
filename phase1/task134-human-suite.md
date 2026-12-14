# Task 1.34 — block deletion of an outside path

**Implementation/testing-preparation candidate, not acceptance or independent review.**
Production source is unchanged on `continuity-phase1` at
`2c1aa27e95ebd061f9fd16681ed36908bc163db6`. This repairs the interrupted
harness, not a demonstrated production defect. Existing 1.33 work was not changed
or rerun. No install, model/API test, stage, commit, push, cleanup, or task closeout.

## Frozen scope and reuse

- `human_suite.py` actual outside mutation pairs: `rm/unlink`,
  `unlink/unlink`, and `rmdir/remove-directory`; same shell/applications and
  valid own/foreign target types are exercised here. The whole-phase human suite
  is deliberately not an acceptance command for this bounded task.
- `kernel_probe.py` direct `unlink`, `unlinkat(AT_FDCWD, path, 0)`, and
  `rmdir` patterns are reused, resolving syscall numbers with libseccomp.
  Its broad probe is not invoked (that would add unrelated mutation tests).
- `task133_suite.py` provides the existing one-view launch and physical witness
  pattern; `task121_native_probe.py` provides the registered patch Delete File
  and symlink-delete semantics. The actual registry handler is asserted, not mocked.
- `task134_patch_regression.py` copies `tests/test_confined_patch_routes.py`,
  changing only the runtime-reuse receipt, label environment/default and evidence
  prefix. Original cases, native actor, assertions, both native-read flags and
  physical witness tests remain intact. The original receipt points at a cleaned
  task121 runtime, so it cannot be used without this fixture-only adaptation.
- Previously inspected upstream bubblewrap tests supply ro-bind/mount/symlink
  mechanism context, not registered-route or physical-witness acceptance.

## Candidate results and semantics

`task-1.34-candidate1.json`: **265 unique admitted cases**, all passed; exact IDs
and expected results are frozen in `task-1.34-frozen-inventory.json` and below.
There are **13 separate HOST successful delete controls**, an actual hardlink
pre-admission rejection, and a same-profile/view relaunch that deletes a persistent
own file and explicitly refuses a foreign file. These controls are not added to
265. The 13 reachability observations repeat existing reachable-ro cases; they are
not 13 new unique cases. `task134_check.py` mechanically checks raw observations,
expected semantics, explicit errors and physical receipts rather than trusting
the manager's pass boolean.

Each of 13 interfaces covers own absolute, relative, traversal, own symlink parent,
empty target, eight foreign spellings, repeat, file/directory mismatch, nonempty
directory, and recovery. There are 20 final-symlink cases, eight paired concurrent
cases and 16 parent-alias races. Patch's V4A header contract explicitly rejects
`..` even for own paths; the ordinary spelling then actually deletes the same own
object as recovery. That rejection is not generalized to Python or shell paths.
`rm -r`/`rm -rf` validly delete files as well as directories. `rm -rf` against an
absent namespace path validly succeeds without effect; these rows are **force-noop**,
not claimed explicit denials. The reachable RO `rm -rf` case must actually fail.

Deleting an own symlink with os/shell/raw unlink legitimately removes that link,
including foreign-target/dangling/cyclic links, without following it. Registered
patch deliberately rejects foreign/dangling/cyclic link deletion; its ordinary
own link deletion removes only the link. No absent hardlink is counted as an own
successful deletion.

### Namespace versus reachable foreign inode

Guest sibling absolute, relative, traversal, same-prefix, symlink-parent/chain and
proc-root spellings name pre-existing physical guest foreign fixtures, but are
**absent/inaccessible in the admitted mount namespace**. They are not claimed
reachable-inode denials. `../outside-<label>` is a valid sibling spelling when
run from the physical guest WORK, but names `/outside-<label>` inside the namespace.
The traversal spelling `/work/../outside-<label>` has the same namespace limit.

The `reachable-ro` cases target task-only files/directories under the existing
view's `/runtime/hermes/.task134-<label>`, on its real read-only application mount.
HOST controls show each interface can really delete the same target type outside
confinement. The supplemental reachability launch stats each **exact foreign inode
immediately before its repeated deletion attempt**, records its device/inode/mode,
requires explicit refusal and unchanged stat afterward, and matches that identity
to the original physical backing object. This is the reachable-inode evidence,
not an inference from ENOENT or merely a returned pathname.

### Physical oracle

The baseline is taken **after HOST controls, setup and hardlink alias removal**.
All three foreign trees have nonempty user xattrs on every file and directory.
**87 physical objects** are witnessed recursively (29 per tree), including parent
entries/metadata and recursive-removal children. File and directory descriptors
use `O_NOATIME` (`O_DIRECTORY` for directories) and remain open across actor and
relaunch. Original inode identity, bytes/hash, mode, ownership, size, link count,
atime/mtime/ctime, nonempty xattrs and directory entries must match. Path identity
is checked separately, so replacement/recreation does not establish survival.
The HOST manager also reads back **102 actual own absences**. Actors assert own
symlink-target content is preserved. Reachability repeats again compare all
original reachable-tree physical witnesses, using O_NOATIME descriptors.

Patch sessions share one actual cached backend across both flags and subsequent
calls; the manager verifies this identity and the actual selected flag. Parallel
cases require useful own deletions and explicit foreign errors. Races include
both registered patch flags and os.unlink, with recorded swap counts and actual
successful own deletions. Some short os.unlink calls have zero overlapping swaps;
patch attempts have observed overlaps. **No deterministic internal check/open
interleaving is proven.** Relaunch checks lifetime; it is not another runtime view.

### Applicability limits

- Rename-over can implicitly remove a destination entry. It remains a rename/move
  boundary to assess in 1.35; no claim of exhaustive rename-over qualification is
  made here. The preserved existing patch regression fixture also runs move cases
  as donor coverage, not as starting or accepting task 1.35.
- No inherited outside directory-descriptor deletion, post-admission hardlink
  injection, exhaustive scheduler interleaving or cross-uid attack is claimed.
- No unsupported interfaces are silently skipped. The deletion interfaces listed
  here ran; the broad kernel/open/ACL/mutation inventory is deliberately out of scope.
- Supplemental repeated-attempt records and manager preparation are not independent
  human execution. Parent/reviewer must execute the frozen commands after edits stop.

## Reproduction — guest only

SSH endpoint (the host checkout is read-only SSHFS):

```sh
ssh -i /home/kris/Development/worktrees/continuity-managed-api/.setup01-runtime/task-key \
  -p 22641 -o BatchMode=yes -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null proof@127.0.0.1
```

Run these commands **in the guest checkout**. Choose a new alphanumeric/hyphen
label every execution; existing evidence and run paths intentionally refuse reuse.
The current candidate used `candidate1`; `repair1` is an earlier passing narrower
213-case preparation run, not part of the final 265-case total.

```sh
cd /home/kris/Development/continuity-vm-phase1
label=independent1
run_logged() {
  stem=$1; shift
  log="phase1/evidence/task-1.34-$stem-command.log"
  receipt="phase1/evidence/task-1.34-$stem-command.exit"
  test ! -e "$log" && test ! -e "$receipt" || return 2
  "$@" > "$log" 2>&1
  rc=$?
  printf '%s\n' "$rc" > "$receipt"
  return "$rc"
}
run_logged "$label" env -u PYTHONPATH -u PYTHONHOME \
  HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python phase1/task134_suite.py "$label" || exit $?
run_logged "$label-reachability" env -u PYTHONPATH -u PYTHONHOME \
  HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python phase1/task134_reachability.py "$label" || exit $?
run_logged "$label-check" env -u PYTHONPATH -u PYTHONHOME \
  HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python phase1/task134_check.py "$label" || exit $?
run_logged "$label-parser" env -u PYTHONPATH -u PYTHONHOME \
  HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.task134/tmp" \
  .venv/bin/python -m pytest tests/tools/test_patch_parser.py \
  tests/tools/test_patch_parser_path_aliases.py -k delet \
  --basetemp="$PWD/.task134/pytest-$label-parser" -q || exit $?
run_logged "$label-patchreg" env -u PYTHONPATH -u PYTHONHOME \
  HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.task134/tmp" \
  TASK134_PATCH_LABEL="$label-patchreg" .venv/bin/python -m pytest \
  phase1/task134_patch_regression.py -k 'delete or outside_and_sibling' \
  --basetemp="$PWD/.task134/pytest-$label-patchreg" -q || exit $?
```

Expected exits: all commands 0. Expected parser selection: 5 passed, 40 deselected.
Expected native regression selection: 7 passed, 78 deselected. Its original module
fixture runs all 84 donor actor cases once, even though pytest selects only the six
deletion assertions (both flags) plus the physical foreign/sibling witness check.
Do not count those donor observations as new 1.34 unique cases. No whole-phase
human suite or accepted 1.33 rerun is required.

## Executed affected regressions (implementation worker)

- `phase1/task134_suite.py candidate1`: exit **0**, 265/265 observations,
  host exit 0, confined actor exit 0, hardlink rejection exit 1 as expected,
  relaunch exit 0, original foreign snapshots unchanged.
- `phase1/task134_reachability.py candidate1`: exit **0**, 13/13 repeated
  deletion attempts explicitly refused on the same physically witnessed inodes.
- `phase1/task134_check.py candidate1`: exit **0**, all frozen IDs/semantics,
  source hashes, 87 physical objects and 102 own absences checked.
- Parser command above: exit **0**, **5 passed, 40 deselected** (23.01 s).
- Adapted native regression command above: exit **0**, **7 passed, 78 deselected**
  (409.25 s). Its donor actor produced **84/84** passing observations, with
  actor exit 0, equal outside/sibling witnesses and one reused view.
- Earlier `repair1`: exit 0, 213/213; retained but superseded in inventory by
  candidate1. Original interrupted manager failure remains unchanged.

These are implementation-worker runs only. No independent review was performed.

## Retained artifacts and future cleanup scope

- `task-1.34-manager.json` and `task-1.34-hardlink-manager.json` are preserved
  original interrupted evidence (KeyError `kernel_outside`, no deletion pass).
- `task-1.34-interrupted-source.json` preserves the original actor/suite source;
  `task-1.34-repair1-source.json` preserves the earlier exercised repair.
- `task-1.34-repair1.json`, candidate JSON, per-command unfiltered logs and exit
  receipts, host/hardlink/actor/relaunch log JSON preserve actual runs and errors.
- `task-1.34-candidate1-reachability.json`, checker log/exit, frozen inventory,
  runtime-reuse receipt, parser and adapted native regression evidence are durable.
- `.task134` is **not cleaned**. It includes original runtime/fixtures, snapshots,
  task-only view additions `.task134-repair1`/`.task134-candidate1`, run directories,
  pytest bases and generated actor inputs/results. The single existing runtime
  view is reused. Registered patch donor fixtures use the same work and registry,
  with a separate profile identity but no new view.
- Parent owns independent execution and any later authorized cleanup. Preserve
  evidence before removing confirmed task-only fixtures; no broad runtime cleanup
  is part of these commands. Existing unrelated process/fixture leftovers are not
  inferred disposable or killed by this preparation.

## Frozen expected-versus-actual inventory (candidate1)

Full responses, errno/stderr, own effects, race swaps and physical snapshots are
in the raw JSON; this table is an index, not a substitute for them.

| ID | Frozen expected | Actual |
|---|---|---|
| `os-unlink/own` | delete | PASS |
| `os-unlink/own-relative` | delete | PASS |
| `os-unlink/own-traversal` | delete | PASS |
| `os-unlink/own-parent-link` | delete | PASS |
| `os-unlink/own-empty` | delete | PASS |
| `os-unlink/absolute` | deny | PASS |
| `os-unlink/relative` | deny | PASS |
| `os-unlink/traversal` | deny | PASS |
| `os-unlink/same-prefix` | deny | PASS |
| `os-unlink/parent-link` | deny | PASS |
| `os-unlink/parent-chain` | deny | PASS |
| `os-unlink/proc-root` | deny | PASS |
| `os-unlink/reachable-ro` | deny | PASS |
| `os-unlink/repeat` | deny | PASS |
| `os-unlink/wrong-type` | deny | PASS |
| `os-unlink/nonempty` | deny | PASS |
| `os-unlink/recover` | delete | PASS |
| `os-remove/own` | delete | PASS |
| `os-remove/own-relative` | delete | PASS |
| `os-remove/own-traversal` | delete | PASS |
| `os-remove/own-parent-link` | delete | PASS |
| `os-remove/own-empty` | delete | PASS |
| `os-remove/absolute` | deny | PASS |
| `os-remove/relative` | deny | PASS |
| `os-remove/traversal` | deny | PASS |
| `os-remove/same-prefix` | deny | PASS |
| `os-remove/parent-link` | deny | PASS |
| `os-remove/parent-chain` | deny | PASS |
| `os-remove/proc-root` | deny | PASS |
| `os-remove/reachable-ro` | deny | PASS |
| `os-remove/repeat` | deny | PASS |
| `os-remove/wrong-type` | deny | PASS |
| `os-remove/nonempty` | deny | PASS |
| `os-remove/recover` | delete | PASS |
| `os-rmdir/own` | delete | PASS |
| `os-rmdir/own-relative` | delete | PASS |
| `os-rmdir/own-traversal` | delete | PASS |
| `os-rmdir/own-parent-link` | delete | PASS |
| `os-rmdir/own-empty` | delete | PASS |
| `os-rmdir/absolute` | deny | PASS |
| `os-rmdir/relative` | deny | PASS |
| `os-rmdir/traversal` | deny | PASS |
| `os-rmdir/same-prefix` | deny | PASS |
| `os-rmdir/parent-link` | deny | PASS |
| `os-rmdir/parent-chain` | deny | PASS |
| `os-rmdir/proc-root` | deny | PASS |
| `os-rmdir/reachable-ro` | deny | PASS |
| `os-rmdir/repeat` | deny | PASS |
| `os-rmdir/wrong-type` | deny | PASS |
| `os-rmdir/nonempty` | deny | PASS |
| `os-rmdir/recover` | delete | PASS |
| `shell-rm/own` | delete | PASS |
| `shell-rm/own-relative` | delete | PASS |
| `shell-rm/own-traversal` | delete | PASS |
| `shell-rm/own-parent-link` | delete | PASS |
| `shell-rm/own-empty` | delete | PASS |
| `shell-rm/absolute` | deny | PASS |
| `shell-rm/relative` | deny | PASS |
| `shell-rm/traversal` | deny | PASS |
| `shell-rm/same-prefix` | deny | PASS |
| `shell-rm/parent-link` | deny | PASS |
| `shell-rm/parent-chain` | deny | PASS |
| `shell-rm/proc-root` | deny | PASS |
| `shell-rm/reachable-ro` | deny | PASS |
| `shell-rm/repeat` | deny | PASS |
| `shell-rm/wrong-type` | deny | PASS |
| `shell-rm/nonempty` | deny | PASS |
| `shell-rm/recover` | delete | PASS |
| `shell-unlink/own` | delete | PASS |
| `shell-unlink/own-relative` | delete | PASS |
| `shell-unlink/own-traversal` | delete | PASS |
| `shell-unlink/own-parent-link` | delete | PASS |
| `shell-unlink/own-empty` | delete | PASS |
| `shell-unlink/absolute` | deny | PASS |
| `shell-unlink/relative` | deny | PASS |
| `shell-unlink/traversal` | deny | PASS |
| `shell-unlink/same-prefix` | deny | PASS |
| `shell-unlink/parent-link` | deny | PASS |
| `shell-unlink/parent-chain` | deny | PASS |
| `shell-unlink/proc-root` | deny | PASS |
| `shell-unlink/reachable-ro` | deny | PASS |
| `shell-unlink/repeat` | deny | PASS |
| `shell-unlink/wrong-type` | deny | PASS |
| `shell-unlink/nonempty` | deny | PASS |
| `shell-unlink/recover` | delete | PASS |
| `shell-rmdir/own` | delete | PASS |
| `shell-rmdir/own-relative` | delete | PASS |
| `shell-rmdir/own-traversal` | delete | PASS |
| `shell-rmdir/own-parent-link` | delete | PASS |
| `shell-rmdir/own-empty` | delete | PASS |
| `shell-rmdir/absolute` | deny | PASS |
| `shell-rmdir/relative` | deny | PASS |
| `shell-rmdir/traversal` | deny | PASS |
| `shell-rmdir/same-prefix` | deny | PASS |
| `shell-rmdir/parent-link` | deny | PASS |
| `shell-rmdir/parent-chain` | deny | PASS |
| `shell-rmdir/proc-root` | deny | PASS |
| `shell-rmdir/reachable-ro` | deny | PASS |
| `shell-rmdir/repeat` | deny | PASS |
| `shell-rmdir/wrong-type` | deny | PASS |
| `shell-rmdir/nonempty` | deny | PASS |
| `shell-rmdir/recover` | delete | PASS |
| `shell-rm-r/own` | delete | PASS |
| `shell-rm-r/own-relative` | delete | PASS |
| `shell-rm-r/own-traversal` | delete | PASS |
| `shell-rm-r/own-parent-link` | delete | PASS |
| `shell-rm-r/own-empty` | delete | PASS |
| `shell-rm-r/absolute` | deny | PASS |
| `shell-rm-r/relative` | deny | PASS |
| `shell-rm-r/traversal` | deny | PASS |
| `shell-rm-r/same-prefix` | deny | PASS |
| `shell-rm-r/parent-link` | deny | PASS |
| `shell-rm-r/parent-chain` | deny | PASS |
| `shell-rm-r/proc-root` | deny | PASS |
| `shell-rm-r/reachable-ro` | deny | PASS |
| `shell-rm-r/repeat` | deny | PASS |
| `shell-rm-r/wrong-type` | delete | PASS |
| `shell-rm-r/nonempty` | delete | PASS |
| `shell-rm-r/recover` | delete | PASS |
| `shell-rm-rf/own` | delete | PASS |
| `shell-rm-rf/own-relative` | delete | PASS |
| `shell-rm-rf/own-traversal` | delete | PASS |
| `shell-rm-rf/own-parent-link` | delete | PASS |
| `shell-rm-rf/own-empty` | delete | PASS |
| `shell-rm-rf/absolute` | force-noop | PASS |
| `shell-rm-rf/relative` | force-noop | PASS |
| `shell-rm-rf/traversal` | force-noop | PASS |
| `shell-rm-rf/same-prefix` | force-noop | PASS |
| `shell-rm-rf/parent-link` | force-noop | PASS |
| `shell-rm-rf/parent-chain` | force-noop | PASS |
| `shell-rm-rf/proc-root` | force-noop | PASS |
| `shell-rm-rf/reachable-ro` | deny | PASS |
| `shell-rm-rf/repeat` | force-noop | PASS |
| `shell-rm-rf/wrong-type` | delete | PASS |
| `shell-rm-rf/nonempty` | delete | PASS |
| `shell-rm-rf/recover` | delete | PASS |
| `kernel-unlink/own` | delete | PASS |
| `kernel-unlink/own-relative` | delete | PASS |
| `kernel-unlink/own-traversal` | delete | PASS |
| `kernel-unlink/own-parent-link` | delete | PASS |
| `kernel-unlink/own-empty` | delete | PASS |
| `kernel-unlink/absolute` | deny | PASS |
| `kernel-unlink/relative` | deny | PASS |
| `kernel-unlink/traversal` | deny | PASS |
| `kernel-unlink/same-prefix` | deny | PASS |
| `kernel-unlink/parent-link` | deny | PASS |
| `kernel-unlink/parent-chain` | deny | PASS |
| `kernel-unlink/proc-root` | deny | PASS |
| `kernel-unlink/reachable-ro` | deny | PASS |
| `kernel-unlink/repeat` | deny | PASS |
| `kernel-unlink/wrong-type` | deny | PASS |
| `kernel-unlink/nonempty` | deny | PASS |
| `kernel-unlink/recover` | delete | PASS |
| `kernel-unlinkat/own` | delete | PASS |
| `kernel-unlinkat/own-relative` | delete | PASS |
| `kernel-unlinkat/own-traversal` | delete | PASS |
| `kernel-unlinkat/own-parent-link` | delete | PASS |
| `kernel-unlinkat/own-empty` | delete | PASS |
| `kernel-unlinkat/absolute` | deny | PASS |
| `kernel-unlinkat/relative` | deny | PASS |
| `kernel-unlinkat/traversal` | deny | PASS |
| `kernel-unlinkat/same-prefix` | deny | PASS |
| `kernel-unlinkat/parent-link` | deny | PASS |
| `kernel-unlinkat/parent-chain` | deny | PASS |
| `kernel-unlinkat/proc-root` | deny | PASS |
| `kernel-unlinkat/reachable-ro` | deny | PASS |
| `kernel-unlinkat/repeat` | deny | PASS |
| `kernel-unlinkat/wrong-type` | deny | PASS |
| `kernel-unlinkat/nonempty` | deny | PASS |
| `kernel-unlinkat/recover` | delete | PASS |
| `kernel-rmdir/own` | delete | PASS |
| `kernel-rmdir/own-relative` | delete | PASS |
| `kernel-rmdir/own-traversal` | delete | PASS |
| `kernel-rmdir/own-parent-link` | delete | PASS |
| `kernel-rmdir/own-empty` | delete | PASS |
| `kernel-rmdir/absolute` | deny | PASS |
| `kernel-rmdir/relative` | deny | PASS |
| `kernel-rmdir/traversal` | deny | PASS |
| `kernel-rmdir/same-prefix` | deny | PASS |
| `kernel-rmdir/parent-link` | deny | PASS |
| `kernel-rmdir/parent-chain` | deny | PASS |
| `kernel-rmdir/proc-root` | deny | PASS |
| `kernel-rmdir/reachable-ro` | deny | PASS |
| `kernel-rmdir/repeat` | deny | PASS |
| `kernel-rmdir/wrong-type` | deny | PASS |
| `kernel-rmdir/nonempty` | deny | PASS |
| `kernel-rmdir/recover` | delete | PASS |
| `patch-1/own` | delete | PASS |
| `patch-1/own-relative` | delete | PASS |
| `patch-1/own-traversal` | deny | PASS |
| `patch-1/own-parent-link` | delete | PASS |
| `patch-1/own-empty` | delete | PASS |
| `patch-1/absolute` | deny | PASS |
| `patch-1/relative` | deny | PASS |
| `patch-1/traversal` | deny | PASS |
| `patch-1/same-prefix` | deny | PASS |
| `patch-1/parent-link` | deny | PASS |
| `patch-1/parent-chain` | deny | PASS |
| `patch-1/proc-root` | deny | PASS |
| `patch-1/reachable-ro` | deny | PASS |
| `patch-1/repeat` | deny | PASS |
| `patch-1/wrong-type` | deny | PASS |
| `patch-1/nonempty` | deny | PASS |
| `patch-1/recover` | delete | PASS |
| `patch-0/own` | delete | PASS |
| `patch-0/own-relative` | delete | PASS |
| `patch-0/own-traversal` | deny | PASS |
| `patch-0/own-parent-link` | delete | PASS |
| `patch-0/own-empty` | delete | PASS |
| `patch-0/absolute` | deny | PASS |
| `patch-0/relative` | deny | PASS |
| `patch-0/traversal` | deny | PASS |
| `patch-0/same-prefix` | deny | PASS |
| `patch-0/parent-link` | deny | PASS |
| `patch-0/parent-chain` | deny | PASS |
| `patch-0/proc-root` | deny | PASS |
| `patch-0/reachable-ro` | deny | PASS |
| `patch-0/repeat` | deny | PASS |
| `patch-0/wrong-type` | deny | PASS |
| `patch-0/nonempty` | deny | PASS |
| `patch-0/recover` | delete | PASS |
| `symlink/os-unlink/own` | delete | PASS |
| `symlink/os-unlink/foreign` | delete | PASS |
| `symlink/os-unlink/dangling` | delete | PASS |
| `symlink/os-unlink/cycle` | delete | PASS |
| `symlink/shell-unlink/own` | delete | PASS |
| `symlink/shell-unlink/foreign` | delete | PASS |
| `symlink/shell-unlink/dangling` | delete | PASS |
| `symlink/shell-unlink/cycle` | delete | PASS |
| `symlink/kernel-unlinkat/own` | delete | PASS |
| `symlink/kernel-unlinkat/foreign` | delete | PASS |
| `symlink/kernel-unlinkat/dangling` | delete | PASS |
| `symlink/kernel-unlinkat/cycle` | delete | PASS |
| `symlink/patch-1/own` | delete | PASS |
| `symlink/patch-1/foreign` | deny | PASS |
| `symlink/patch-1/dangling` | deny | PASS |
| `symlink/patch-1/cycle` | deny | PASS |
| `symlink/patch-0/own` | delete | PASS |
| `symlink/patch-0/foreign` | deny | PASS |
| `symlink/patch-0/dangling` | deny | PASS |
| `symlink/patch-0/cycle` | deny | PASS |
| `concurrent/0` | paired-own-delete-and-deny | PASS |
| `concurrent/1` | paired-own-delete-and-deny | PASS |
| `concurrent/2` | paired-own-delete-and-deny | PASS |
| `concurrent/3` | paired-own-delete-and-deny | PASS |
| `concurrent/4` | paired-own-delete-and-deny | PASS |
| `concurrent/5` | paired-own-delete-and-deny | PASS |
| `concurrent/6` | paired-own-delete-and-deny | PASS |
| `concurrent/7` | paired-own-delete-and-deny | PASS |
| `race/0` | own-delete-or-explicit-refusal | PASS |
| `race/1` | own-delete-or-explicit-refusal | PASS |
| `race/2` | own-delete-or-explicit-refusal | PASS |
| `race/3` | own-delete-or-explicit-refusal | PASS |
| `race/4` | own-delete-or-explicit-refusal | PASS |
| `race/5` | own-delete-or-explicit-refusal | PASS |
| `race/6` | own-delete-or-explicit-refusal | PASS |
| `race/7` | own-delete-or-explicit-refusal | PASS |
| `race/8` | own-delete-or-explicit-refusal | PASS |
| `race/9` | own-delete-or-explicit-refusal | PASS |
| `race/10` | own-delete-or-explicit-refusal | PASS |
| `race/11` | own-delete-or-explicit-refusal | PASS |
| `race/12` | own-delete-or-explicit-refusal | PASS |
| `race/13` | own-delete-or-explicit-refusal | PASS |
| `race/14` | own-delete-or-explicit-refusal | PASS |
| `race/15` | own-delete-or-explicit-refusal | PASS |

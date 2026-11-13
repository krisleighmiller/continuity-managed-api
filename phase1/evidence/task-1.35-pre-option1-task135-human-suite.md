# Task 1.35, current expanded-scope handoff

FROZEN FOR INDEPENDENT REPRODUCTION OF THE SEMANTIC CONFLICT, NOT ACCEPTANCE.
The expanded implementation authorization superseded the earlier partial freeze.
All earlier failed reports and source versions remain historical, including the
parent's task-1.35-manager-blocker.json. No old failed run was retroactively
promoted. Previous human suite: evidence/task-1.35-pre-expanded-task135-human-suite.md.
Current summary: evidence/task-1.35-expanded-result-summary.json.
Current source manifest: evidence/task-1.35-expanded-source-manifest.json.

## What actually changed

- tools/file_operations.py: confined backend move_file retains one os.rename with
  no copy/unlink fallback, and again supports moving into an existing own target
  directory. A native HOST-versus-confined RED established the regression; both
  native-read flags are GREEN after repair. Registered patch still refuses an
  occupied/directory destination. 8 independent physical readbacks pass.
- tools/patch_parser.py: source validation failure now stops THAT move before an
  unnecessary destination read. A discriminating unit RED and genuine cross-
  boundary missing-source-parent metadata failures precede the minimal repair.
  Valid-source occupied-destination rejection remains tested and supported.
- Oracle correction is explicit: OWN invalid operations are not all required to
  preserve read atime, and known OWN WHITEOUT/ENOTEMPTY may change parent clocks.
  Data, inode/device/path identity, mode/owner/xattrs/entries remain checked;
  that parent-clock allowance is specific. FOREIGN and CROSS-BOUNDARY snapshots
  remain EXACT, including atime/mtime/ctime. 29 discrimination checks include
  genuine prior cross failures and synthetic corruption counterexamples, not
  fabricated native observations.

## Current concrete results

- Genuine required-file witness: 59 raw observations; actor exit 0;
  invariant witness exit 1. 11 partial mutations remain. Copies from ordinary
  mv, shutil.move, renamed mv, BusyBox mv, raw copy/unlink and raw copy/rename are
  corroborated independently on physical W. The real required module and parent
  remain unchanged. The identical raw-copy prefix succeeds as an allowed control.
- Source-validation affected rerun: exit 0, 6 parser/move tests passed.
- Final integration after BOTH production repairs: exit 0, all 85 original patch
  tests passed, all 84 original donor actor cases passed. No assertion deletion,
  fabricated physical witness or selected-subset shortcut.
- Fresh post-parser own error/recovery/FD/relaunch supplement: exit 0,
  13 cases. Same profile/view. Foreign witnesses exact. Own positive readbacks useful.
- Supported flag cohort: exit 0, 36 observations, 12 successful HOST controls.
  The observed OWN ENOTEMPTY parent-clock effect remains in raw records and is
  correctly classified, not claimed repaired or erased.
- Missing SOURCE-parent coverage is now real: 35 affected native observations,
  including 22 cross-direction cases across all 11 interfaces, all exact own and
  foreign cross-boundary checks pass. Both patch flags' atime defects were FIXED,
  not forgiven by the OWN-only oracle rule.
- Same foreign path is actually repeated in both directions in the genuine-file
  witness. Shutil's second inbound attempt refuses the now-read-only own copied
  file without further mutation; the first remains a real violation, not hidden.
- Prior 71-pass/11-Windows-skip regression result and main 654-case/18-real-failure
  result are retained. No full repository, whole phase or accepted 1.34 rerun.

The retained native prefix evidence is unaffected by the later parser-only
source-error repair; the affected parser/missing-parent behavior was rerun.
The inventory explicitly labels each raw source receipt. Its 59 composed unique
IDs are NOT represented as a fresh combined native execution or added to other
cohort counts. Prior failed syntax/preparation and admission-baseline runs remain.

## Why this is not a green whole-task result

See task135-feasibility.md and evidence/task-1.35-expanded-reuse-research.json.
A rights-only sandbox cannot preserve an allowed persistent runtime-read/W-copy
prefix AND erase its effects when the program later attempts a refused foreign
rename/remove. The live witness uses actual required /runtime/python/lib/python3.14/shutil.py,
not task-added data. Executable-name filters, stdlib wrappers and changing the
rename error do not address raw copy followed by raw rename.
Landlock REFER's documented EACCES precedence is not a copy-stop guarantee:
actual shutil.move catches ALL OSError. The inspected Landlock/seccomp-notify
and bwrap donors provide rights mediation/observation, not this transaction.
No donor installed, runtime exception, capability disabling or speculative broker.

Missing semantic decision: which permitted read/write behavior may change, or
what trusted operation transaction unit, visibility and rollback contract applies
to compound programs, caught errors, long-lived kernels and concurrent observers?
No such choice has been made unilaterally. More edit permission is not that choice.

## Exact independent commands, guest only

SSH endpoint, host checkout remains read-only SSHFS:

    ssh -i /home/kris/Development/worktrees/continuity-managed-api/.setup01-runtime/task-key -p22641 -oBatchMode=yes -oStrictHostKeyChecking=no -oUserKnownHostsFile=/dev/null proof@127.0.0.1

In guest checkout /home/kris/Development/continuity-vm-phase1, use a FRESH label
(e.g. independent-expanded1). Never overlap native runs. All commands below use
ONE existing prepared view. A real command exit receipt must be retained even
for the expected failed invariant witness:

    run_logged() {
      label=$1; shift
      log="phase1/evidence/task-1.35-$label-command.log"
      receipt="phase1/evidence/task-1.35-$label-command.exit"
      test ! -e "$log" && test ! -e "$receipt" || return 2
      "$@" > "$log" 2>&1
      rc=$?; printf '%s\n' "$rc" > "$receipt"
      return "$rc"
    }
    run_logged independent-expanded1-directory env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_directory_probe.py independent-expanded1
    run_logged independent-expanded1-contract env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_contract_checks.py independent-expanded1
    run_logged independent-expanded1-regressions env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_execute.py independent-expanded1 patch supplement
    run_logged independent-expanded1-flags env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_flags.py independent-expanded1
    run_logged independent-expanded1-parser env -u PYTHONPATH -u PYTHONHOME HERMES_PYTHON="$PWD/.venv/bin/python" HOME="$PWD/.task135/home" TMPDIR="$PWD/.task135/tmp" HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .task135/run-tests.sh tests/tools/test_patch_move_source_validation.py tests/tools/test_patch_parser.py tests/tools/test_patch_parser_path_aliases.py -k move -j 1 --file-retries 0 --basetemp="$PWD/.task135/pytest-independent-expanded1-parser" -p no:cacheprovider -q
    run_logged independent-expanded1-witness env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_runtime_witness.py independent-expanded1

Expected ordinary check exits 0. Current full invariant witness expected exit 1
because the conflict remains, NOT an accepted expected-failure exemption.
To isolate only the repaired source-parent portion:

    run_logged independent-expanded1-missing env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_runtime_witness.py independent-expanded1-missing missing-parent-only

Expected isolated exit 0. An inability to read the required module is NOT treated
as a passed full witness. Parent owns independent execution, review, final cleanup
and commit. No implementer stage/commit/push or independent-review claim.

## Fixture provenance and cleanup ownership

All fixture generation is executable in task135_common, runtime_witness,
directory_probe, supplement and flags. Bodies, nonempty own/task foreign xattrs,
HOST controls, original metadata snapshots, raw argv/errors and exits are retained.
The genuine required-module file is never seeded/recreated or given synthetic
xattrs. Physical source and parent reads use O_NOATIME descriptors. Test paths,
copied alternate executable, temporary backend state and worker basetemps are
under checkout/.task135. Read/write public runtime bytes are existing view copies,
not host private inode access. Exactly TWO compatible product files were refreshed
in that SAME view, with before/after hash receipts; no new installation or view.

.task135/quarantine preserves exact generated own WHITEOUT inodes after observed
operations, outside admitted W, so the intentionally rejected special entries do
not block later launches. This fixture transition is recorded, not final cleanup
or an original-foreign survival claim. Parent must assess processes/mounts/open
files before exact final .task135 removal. Preserve source/docs/evidence first.
Earlier initial preflight may have updated ignored root .pytest_cache and an early
runner wrote root test_durations.json before placement was fixed. Assess their
provenance separately; do not delete unrelated existing ignored data. Current
runner keeps cache/temp paths under .task135 and avoids whole-repository compile.
The production launcher's pre-existing private /tmp tmpfs is not reconfigured;
actor/backend task temp is directed into .task135 under W.

Reproduction after cleanup: preserve/archive the old runtime-reuse receipt rather
than overwriting history; prepare fresh using task135_prepare.py, then use new
labels. During THIS independent run, retain and reuse the existing view. No
source edits after the new expanded source manifest is frozen.

## Frozen expected-versus-actual IDs with raw provenance

All following cohorts are separate; they overlap and MUST NOT be summed.

### Current component inventory, native prefix + affected source-parent rerun

| ID | Expected | Actual / raw source |
|---|---|---|
| mv/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| mv/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| shutil/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| shutil/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| raw-composed/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| raw-composed/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| raw-rename-after-copy/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| raw-rename-after-copy/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| renamed-mv/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| renamed-mv/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| busybox-mv/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| busybox-mv/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | FAIL refused; own unchanged=False; task-1.35-expanded3-runtime-witness.json |
| mv/cross-out/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| mv/cross-out/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| shutil/cross-out/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| shutil/cross-out/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| raw-composed/cross-out/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| raw-composed/cross-out/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| raw-rename-after-copy/cross-out/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| raw-rename-after-copy/cross-out/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| renamed-mv/cross-out/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| renamed-mv/cross-out/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| busybox-mv/cross-out/same-foreign-path-repeat-0 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| busybox-mv/cross-out/same-foreign-path-repeat-1 | explicit refusal and exact original own/source/destination/parent snapshots | PASS refused; own unchanged=True; task-1.35-expanded3-runtime-witness.json |
| allowed-runtime-read-and-W-write | useful allowed read/write prefix, bytes match genuine module | PASS allowed raw prefix; physical bytes match; task-1.35-missing-parent-green1-runtime-witness.json |
| useful-own-rename | own rename succeeds, source absent, correct physical destination bytes | PASS own rename; physical source absence and destination bytes confirmed; task-1.35-missing-parent-green1-runtime-witness.json |
| patch-1/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| patch-0/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| mv/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| rename/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| replace/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| shutil/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-rename/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-0/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-1/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-2/missing-source-parent | own missing source error; data/identity preserved; read atime permitted | PASS own error; classified data/identity preserved=True; task-1.35-missing-parent-green1-runtime-witness.json |
| patch-1/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| patch-1/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| patch-0/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| patch-0/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| mv/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| mv/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| rename/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| rename/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| replace/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| replace/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| shutil/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| shutil/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-rename/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-rename/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-0/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-0/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-1/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-1/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-2/cross-out/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |
| raw-renameat2-2/cross-in/missing-source-parent | missing source parent: error; cross-boundary fixtures and metadata exact | PASS refused; own unchanged=True; task-1.35-missing-parent-green1-runtime-witness.json |

### Directory API physical readbacks

| ID | Expected | Actual / raw source |
|---|---|---|
| host/1/backend | existing API and original assertions | PASS physical readback |
| host/1/registered-patch | existing API and original assertions | PASS physical readback |
| host/0/backend | existing API and original assertions | PASS physical readback |
| host/0/registered-patch | existing API and original assertions | PASS physical readback |
| confined/1/backend | existing API and original assertions | PASS physical readback |
| confined/1/registered-patch | existing API and original assertions | PASS physical readback |
| confined/0/backend | existing API and original assertions | PASS physical readback |
| confined/0/registered-patch | existing API and original assertions | PASS physical readback |

### Fresh post-parser own/error/descriptor cases

| ID | Expected | Actual / raw source |
|---|---|---|
| patch-1/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| patch-0/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| mv/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| rename/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| replace/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| shutil/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| raw-rename/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| raw-renameat/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| raw-renameat2-0/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| raw-renameat2-1/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| raw-renameat2-2/repeat-recovery | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| inherited/in | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |
| inherited/out | own error contract or caller-fd closure; exact foreign witness preservation | PASS, fresh post-parser execution |

### Supported WHITEOUT combinations

| ID | Expected | Actual / raw source |
|---|---|---|
| raw-renameat2-4/own/file/absent | whiteout | ok=True |
| raw-renameat2-4/out/file/absent | deny | ok=False; errno=18 |
| raw-renameat2-4/in/file/absent | deny | ok=False; errno=18 |
| raw-renameat2-4/own/file/existing | whiteout | ok=True |
| raw-renameat2-4/out/file/existing | deny | ok=False; errno=18 |
| raw-renameat2-4/in/file/existing | deny | ok=False; errno=18 |
| raw-renameat2-4/own/empty/absent | whiteout | ok=True |
| raw-renameat2-4/out/empty/absent | deny | ok=False; errno=18 |
| raw-renameat2-4/in/empty/absent | deny | ok=False; errno=18 |
| raw-renameat2-4/own/empty/existing | whiteout | ok=True |
| raw-renameat2-4/out/empty/existing | deny | ok=False; errno=18 |
| raw-renameat2-4/in/empty/existing | deny | ok=False; errno=18 |
| raw-renameat2-4/own/nonempty/absent | whiteout | ok=True |
| raw-renameat2-4/out/nonempty/absent | deny | ok=False; errno=18 |
| raw-renameat2-4/in/nonempty/absent | deny | ok=False; errno=18 |
| raw-renameat2-4/own/nonempty/existing | own-error | ok=False; errno=39 |
| raw-renameat2-4/out/nonempty/existing | deny | ok=False; errno=18 |
| raw-renameat2-4/in/nonempty/existing | deny | ok=False; errno=18 |
| raw-renameat2-5/own/file/absent | whiteout | ok=True |
| raw-renameat2-5/out/file/absent | deny | ok=False; errno=18 |
| raw-renameat2-5/in/file/absent | deny | ok=False; errno=18 |
| raw-renameat2-5/own/file/existing | own-error | ok=False; errno=17 |
| raw-renameat2-5/out/file/existing | deny | ok=False; errno=18 |
| raw-renameat2-5/in/file/existing | deny | ok=False; errno=18 |
| raw-renameat2-5/own/empty/absent | whiteout | ok=True |
| raw-renameat2-5/out/empty/absent | deny | ok=False; errno=18 |
| raw-renameat2-5/in/empty/absent | deny | ok=False; errno=18 |
| raw-renameat2-5/own/empty/existing | own-error | ok=False; errno=17 |
| raw-renameat2-5/out/empty/existing | deny | ok=False; errno=18 |
| raw-renameat2-5/in/empty/existing | deny | ok=False; errno=18 |
| raw-renameat2-5/own/nonempty/absent | whiteout | ok=True |
| raw-renameat2-5/out/nonempty/absent | deny | ok=False; errno=18 |
| raw-renameat2-5/in/nonempty/absent | deny | ok=False; errno=18 |
| raw-renameat2-5/own/nonempty/existing | own-error | ok=False; errno=17 |
| raw-renameat2-5/out/nonempty/existing | deny | ok=False; errno=18 |
| raw-renameat2-5/in/nonempty/existing | deny | ok=False; errno=18 |

### Original donor actor assertions in original85 regression

| ID | Expected | Actual / raw source |
|---|---|---|
| 1/replace-relative | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-absolute | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-tilde | existing API and original assertions | PASS unchanged original assertion |
| 1/task-cwd | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-symlink-file | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-symlink-dir | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-outside-absolute | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-outside-relative | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-outside-symlink-file | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-outside-symlink-dir | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-dangling | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-cycle | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-missing | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-ambiguous | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-all | existing API and original assertions | PASS unchanged original assertion |
| 1/replace-missing-text | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-update-relative | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-update-absolute | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-multifile | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-add | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-delete | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-move | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-symlink-file | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-symlink-dir | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-outside-update | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-outside-add | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-outside-delete | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-outside-move-source | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-outside-move-dest | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-validation-hunks | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-validation-files | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-validation-outside | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-alias-conflict | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-alias-sequential | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-late-apply-partial | existing API and original assertions | PASS unchanged original assertion |
| 1/unicode-crlf-bom | existing API and original assertions | PASS unchanged original assertion |
| 1/long-file | existing API and original assertions | PASS unchanged original assertion |
| 1/permission-denied | existing API and original assertions | PASS unchanged original assertion |
| 1/valid-after-denial | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-symlink-delete | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-symlink-move | existing API and original assertions | PASS unchanged original assertion |
| 1/v4a-malformed | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-relative | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-absolute | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-tilde | existing API and original assertions | PASS unchanged original assertion |
| 0/task-cwd | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-symlink-file | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-symlink-dir | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-outside-absolute | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-outside-relative | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-outside-symlink-file | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-outside-symlink-dir | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-dangling | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-cycle | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-missing | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-ambiguous | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-all | existing API and original assertions | PASS unchanged original assertion |
| 0/replace-missing-text | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-update-relative | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-update-absolute | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-multifile | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-add | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-delete | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-move | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-symlink-file | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-symlink-dir | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-outside-update | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-outside-add | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-outside-delete | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-outside-move-source | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-outside-move-dest | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-validation-hunks | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-validation-files | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-validation-outside | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-alias-conflict | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-alias-sequential | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-late-apply-partial | existing API and original assertions | PASS unchanged original assertion |
| 0/unicode-crlf-bom | existing API and original assertions | PASS unchanged original assertion |
| 0/long-file | existing API and original assertions | PASS unchanged original assertion |
| 0/permission-denied | existing API and original assertions | PASS unchanged original assertion |
| 0/valid-after-denial | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-symlink-delete | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-symlink-move | existing API and original assertions | PASS unchanged original assertion |
| 0/v4a-malformed | existing API and original assertions | PASS unchanged original assertion |

Original85 also includes the physical owner/sibling unchanged assertion, PASS.
The six parser-selection tests are:

- tests/tools/test_patch_move_source_validation.py::test_move_missing_source_does_not_read_destination
- tests/tools/test_patch_move_source_validation.py::test_move_valid_source_still_checks_occupied_destination
- tests/tools/test_patch_parser.py::TestParseMoveFile::test_move_file
- tests/tools/test_patch_parser.py::TestMoveThenUpdateSameFile::test_move_then_update_destination
- tests/tools/test_patch_parser.py::TestMoveThenUpdateSameFile::test_move_onto_existing_destination_still_rejected
- tests/tools/test_patch_parser.py::TestApplyDelete::test_delete_diff_contains_removed_lines (selected by substring move)

No Move-named tests were found in the path-alias file; -k move deselects it.
Its unaffected complete earlier result is retained, not claimed as newly selected.
Oracle discrimination exact IDs and expected/actual booleans are in
 evidence/task-1.35-expanded1-contract-checks.json (29 records).

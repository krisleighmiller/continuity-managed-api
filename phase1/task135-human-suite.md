# Current task1.35 OPTION1: narrow admission FD repair candidate

READY FOR INDEPENDENT EXECUTION OF THE REPAIRED BOUNDARY AND CONTINUATION ONLY.
NOT ACCEPTED. This section supersedes the prior full-implementer handoff below.
The old source manifest, summary and human suite are preserved as pre-fd-repair
snapshots. The independent-option1 report and failed supplement/repeat-fd/relaunch
logs remain untouched. No frozen earlier failure has been retroactively greened.

## Accepted prefix, remaining work and scope

Reviewer independently completed main986 (exact semantic comparison), HOST80,
unsupported-directory8, private-read2, and original85 patch tests/all84 actor cases.
Source28/view identity matched. Those accepted rename/patch results stay accepted.
Supplement then failed admission BEFORE actor rows: breadth-open traversal hit
EMFILE in the accumulated one shared W. The nine subsequent stages did not run.
This repair changes only _validate_tree admission resource usage, not rename or
patch code. Do NOT rerun main986 or original85 by habit. No all14-independent-green
claim is made. Parent still owns acceptance, exact final cleanup and clean commit.

DFS keeps pinned ancestors active and opens one child on descent. It snapshots
names and closes each scandir before descent, rather than retaining open sibling
FDs. No-follow/open/fstat identity, special files, hardlinks, mountinfo and error
propagation stay fail closed. Root fstat now falls inside owned-FD cleanup. No
limit raise, deleted accumulated fixtures, second runtime, global broker or skipped
admission checks. FD use is O(depth), not O(width); names still use width-dependent
memory. Excessive depth is explicitly tested to fail closed without leaks.

Source reuse actually inspected: current local _validate_tree and original named
admission tests in tests/test_profile_confinement.py; parent-retrieved CPython3.14
https://raw.githubusercontent.com/python/cpython/3.14/Lib/os.py fwalk439-563.
That supplies lstat/open/fstat and depth-bounded FD traversal, not a safe drop-in:
fwalk onerror skips are unsuitable here. Existing production checks were preserved.

## Real RED/GREEN and expected/actual evidence

RED: task-1.35-admission-red1.log/.exit, exit1: genuine errno24 under child-only
RLIMIT_NOFILE64 on128 sibling trees, before production edit. GREEN1 exit0.
Current unique affected boundary cases:21 (15 focused +6 original named tests).
These are the union of explicitly passing case receipts below, not promotion of
failed whole batches. GREEN2/3 harness failures remain raw: too-long UNIX socket
path, trusted-import overlap, then old fixture label test being reserved. Corrections
use an FD-anchored short socket path, real prepared imports, task-local temp and a
valid fixture profile label. Original mature assertions and validators stay intact.
No mature test source was edited. GREEN4/5 passed their affected cases only.
Deep12 with16 siblings/level peaked at18 FDs under64; original wide control closed
back to5. Real over-depth80 EMFILE cleanup/recovery is also checked. Mount refusal
uses explicit synthetic mountinfo, never a real mount/system change.

Actual failed-stage recheck: task135_final.py admission-impl1 supplement, exit0,
13 actor records and real relaunch exit0. Existing one view was refreshed ONLY for
hermes_cli/confinement.py, original mode restored; exact old/new bytes are recorded
in task-1.35-admission-view-refresh.json. Existing rename/patch bytes are unchanged.
Ruff own _validate_tree complexity17 and git diff --check0. No broad suite rerun.

## Exact independent guest commands after this freeze

Use the existing approved SSH endpoint and guest checkout root. All temp remains
under .task135; do not overlap heavy native commands. First execute the affected
boundary tests with a fresh basetemp/log label and retain the real command exit:

    env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 HERMES_PYTHON="$PWD/.venv/bin/python" HOME="$PWD/.task135/home" TMPDIR="$PWD/.task135/tmp" .task135/run-tests.sh tests/hermes_cli/test_confinement_admission_fds.py phase1/task135_admission_regression.py -j 1 --file-retries 0 --file-timeout 180 --basetemp="$PWD/.task135/pytest-independent-admission2" -p no:cacheprovider -rP -q > phase1/evidence/task-1.35-independent-admission2.log 2>&1
    rc=$?; printf '%s\n' "$rc" > phase1/evidence/task-1.35-independent-admission2.exit
    test "$rc" -eq 0 || exit "$rc"

Expected21 passed, exit0. Stop on a nonzero exit, retain its evidence. Then execute
failed supplement plus the remaining nine stages, with a FRESH native output label:

    env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 TASK135_MAIN_EVIDENCE_LABEL=independent-option1-1 .venv/bin/python phase1/task135_final.py independent-option1-2 supplement flags directory runtime probe parser aliases atomic oracle overlay

Expected ten stage exits0. The explicit accepted-main selector is NECESSARY:
a continuation has a fresh probe but deliberately no same-label main run. The
oracle reuses only the accepted independent-option1-1 main data; its mutation
assertions are unchanged. A synthetic-only selector check passed using old actual
probe plus accepted main, with a distinct output label, no copied/relabelled native
data. Native selectors/default full runs remain unchanged. No model/API call or
additional model route. Do not call these ten stages executed until the reviewer
actually runs them. Parent records independent expected/actual and acceptance.

## Exact current case receipt inventory

    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_wide_tree_with_small_descriptor_budget
        Expected: valid tree admitted, original root identity, no descriptor leaks; child-only 64 FD budget where applicable
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_deep_and_wide_uses_depth_bounded_fds
        Expected: valid tree admitted, original root identity, no descriptor leaks; child-only 64 FD budget where applicable
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_internal_links_and_opaque_symlinks_remain_valid
        Expected: valid tree admitted, original root identity, no descriptor leaks; child-only 64 FD budget where applicable
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_refusal_repeats_do_not_leak_fds[outside-hardlink]
        Expected: explicit refusal for twelve repeats; borrowed root FD stays valid; no FD leak
        Actual: PASS, task-1.35-admission-green5.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_refusal_repeats_do_not_leak_fds[fifo]
        Expected: explicit refusal for twelve repeats; borrowed root FD stays valid; no FD leak
        Actual: PASS, task-1.35-admission-green5.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_refusal_repeats_do_not_leak_fds[socket]
        Expected: explicit refusal for twelve repeats; borrowed root FD stays valid; no FD leak
        Actual: PASS, task-1.35-admission-green5.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_io_errors_fail_closed_and_close_all_fds[root-fstat]
        Expected: injected EIO propagates, all owned FDs close, repeated calls leak none
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_io_errors_fail_closed_and_close_all_fds[child-fstat]
        Expected: injected EIO propagates, all owned FDs close, repeated calls leak none
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_io_errors_fail_closed_and_close_all_fds[scandir]
        Expected: injected EIO propagates, all owned FDs close, repeated calls leak none
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_io_errors_fail_closed_and_close_all_fds[stat]
        Expected: injected EIO propagates, all owned FDs close, repeated calls leak none
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_replaced_child_is_not_followed_or_accepted[symlink]
        Expected: actual parent fd pinned; NOFOLLOW/DIRECTORY/CLOEXEC supplied; replacement refused; no outside scan or FD leak
        Actual: PASS, task-1.35-admission-green5.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_replaced_child_is_not_followed_or_accepted[directory]
        Expected: actual parent fd pinned; NOFOLLOW/DIRECTORY/CLOEXEC supplied; replacement refused; no outside scan or FD leak
        Actual: PASS, task-1.35-admission-green5.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_mountinfo_refusal_preserved_without_mount_changes[False]
        Expected: root/nested mountinfo entry rejected, escaped space decoded, FD closed; synthetic metadata, no mount configured
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_mountinfo_refusal_preserved_without_mount_changes[True]
        Expected: root/nested mountinfo entry rejected, escaped space decoded, FD closed; synthetic metadata, no mount configured
        Actual: PASS, task-1.35-admission-green2.log
    tests/hermes_cli/test_confinement_admission_fds.py::test_admission_over_depth_budget_fails_closed_without_leaking
        Expected: genuine EMFILE on depth80 under child64, three repeats close all FDs and admit valid recovery control
        Actual: PASS, task-1.35-admission-green4.log
    original-admission/test_binding_is_pinned_and_replacement_fails
        Expected: all original named assertions retained; only task temp, actual public import and valid fixture profile label adapted
        Actual: PASS, task-1.35-admission-green4.log
    original-admission/test_missing_binding_and_unsafe_tree_fail_closed
        Expected: all original named assertions retained; only task temp, actual public import and valid fixture profile label adapted
        Actual: PASS, task-1.35-admission-green3.log
    original-admission/test_entirely_inside_hardlinks_remain_useful_on_relaunch
        Expected: all original named assertions retained; only task temp, actual public import and valid fixture profile label adapted
        Actual: PASS, task-1.35-admission-green4.log
    original-admission/test_admission_pins_directory_before_replacement
        Expected: all original named assertions retained; only task temp, actual public import and valid fixture profile label adapted
        Actual: PASS, task-1.35-admission-green3.log
    original-admission/test_writable_root_cannot_overlap_trusted_inputs
        Expected: all original named assertions retained; only task temp, actual public import and valid fixture profile label adapted
        Actual: PASS, task-1.35-admission-green3.log
    original-admission/test_retarget_refuses_before_candidate_tree_lookup
        Expected: all original named assertions retained; only task temp, actual public import and valid fixture profile label adapted
        Actual: PASS, task-1.35-admission-green3.log

Current machine summary: evidence/task-1.35-admission-repair-summary.json.
Current manifest: evidence/task-1.35-option1-source-manifest.json.
No final runtime cleanup, staging, commit/push, Vault/board or system changes.
All prior ownership limits and exact root-duration-spill cleanup conditions remain.

---

# Historical pre-repair implementer inventory (opt1final3, NOT current independent completion)

# Task 1.35: OPTION1 candidate, implementation ready for independent execution only

NOT ACCEPTED. Parent owns independent execution, exact final cleanup and clean commit.
Kris explicitly chose OPTION1 after discussing tradeoffs. This is the SEMANTIC
DECISION, not merely broader edit permission. evidence/task-1.35-option1-decision.json
supersedes the previous blocker/feasibility conclusion as current authority. Old
failed verdicts remain unchanged, including historical main654/18, expanded3's
59-row conflict, the new962-case RED, final1's report-publication failure and
final2's two real cycle-parent atime failures. None was retroactively promoted.

## Exact approved contract and ordinary repairs

The actual forbidden rename syscall/API leaves original source AND destination
unchanged. Earlier successful copies/writes in arbitrary compound mv/shutil
programs are separate operations, NOT a rollback requirement. Their exact OWN
effects are characterized, never called atomic denial or a privacy exemption.
Registered native patch moves retain stronger no partial change/no EXDEV copy
fallback. Explicit refusals AND original physical survival are mandatory; error
codes or actor booleans alone do not pass.

The native backend uses one os.rename and retains supported directory-target
behavior. Native patch move parent-entry preflight rejects outside parents/cycles
before unnecessary payload reads; final symlink TARGETS do not determine entry
ownership. Strict resolution catches cycles; only FileNotFound falls back so prior
Add operations may create legitimate OWN parents. The kernel remains authority
under swaps, not this diagnostic preflight. Source-validation failure still stops
before destination reads. Nonconfined moves are preserved. Delete/accepted1.34
source/evidence were not edited or separately rerun. No transaction system,
global broker, stdlib monkeypatch, enforcement command wrapper, install/service
change, model/API test call, delegation or additional model route.

Already-permitted public runtime reads are distinguished from injected task-only
stat-confirmed reachable RO fixtures and real physical guest foreign files absent
in the namespace. Actual read attempts against the latter are refused, and HOST
physical descriptors prove these files really exist/read before/after. No inference
that public-runtime copying permits otherwise-forbidden outside reads.

## Inspected reuse, gap and smallest adaptation

Local sources: phase1/human_suite.py279-297 (mv both directions), kernel_probe.py109-110
(raw rename/renameat/renameat2), tools/file_operations.py, all original85
 tests/test_confined_patch_routes.py assertions, all original84 donor actor cases
in phase1/task121_native_probe.py, task130_native_probe.py, and task134's
suite/common/actor/check/reachability/patch_regression. Reused registered routing,
both read flags/cached backend, physical O_NOATIME descriptors, xattrs, valid HOST
controls and one prepared view. Move-specific two-ended/type/flag/alias/fallback/
lifetime semantics required adaptation, not blindly renamed delete tests.
Verified parent public retrievals: https://github.com/containers/bubblewrap/blob/main/tests/test-run.sh
and https://raw.githubusercontent.com/containers/bubblewrap/main/tests/test-run.sh.
Pinned bind-fd commit: 68e75c3091c87583c28a439b45c45627a94d622c.
These supply RO-bind/symlink/pinned-mount mechanisms, not registered-route acceptance.
Historical extra research is in task135-feasibility.md and
 evidence/task-1.35-expanded-reuse-research.json. No further architecture survey.

## Exact independent guest command

Host checkout is READONLY SSHFS. Parent executes AFTER freeze, under a fresh label,
using the SAME retained view; never overlap native runs.

    ssh -i /home/kris/Development/worktrees/continuity-managed-api/.setup01-runtime/task-key -p22641 -oBatchMode=yes -oStrictHostKeyChecking=no -oUserKnownHostsFile=/dev/null proof@127.0.0.1 'cd /home/kris/Development/continuity-vm-phase1 && env -u PYTHONPATH -u PYTHONHOME HERMES_DISABLE_LAZY_INSTALLS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task135_final.py independent-option1-1'

Expected exit 0 for EACH of fourteen serial stages. The entry records exact argv,
raw logs and real .exit receipts, and stops on failure. All .task135 helpers are
generated from durable prepare/suite sources. Canonical scripts/run_tests.sh is
adapted only for task HOME/temp/durations and suppression of whole-repo compileall;
its 'pre-compiling' banner remains but that command is suppressed. No bare pytest,
whole repository/phase suite or repeated independent reviewer gate. Original85 run
once in the final integration. Script independent_execution=False means no script
self-certifies independence; parent records its actual execution ownership and
expected-versus-actual separately.

## Fixture provenance, lifecycle and cleanup

Durable task135_common/suite/flags/directory/overlay/runtime_witness/supplement
sources generate bodies, types, xattrs and operations. Genuine required shutil.py
is imported/read from the real interpreter runtime, never reseeded or given
synthetic xattrs. The private physical guest files are distinct fixtures, not a
claim that an absent guest pathname is a reachable inode denial. Late setup warms
NEW symlink resolution after setup/HOST/admission work; payload files stay COLD.
Baselines follow all setup, HOST controls and admission hardlink removal. Original
source/destination and parents are recursively witnessed through O_NOATIME FDs:
device/inode/path identity, bytes/hash, mode/owner, all times, linkcount, nonempty
task xattrs and entries. Symlink originals use lstat identity (no observer readlink);
Linux cannot change their body in place without replacing that witnessed inode.
NEW permitted OWN copied links have independently checked body/target plus an
explicit observer-atime transition. No recreated-original survival claim.

Whiteout inodes are preserved in task quarantine AFTER observation, with exact
fixture transitions, so subsequent admission works. This is not final cleanup.
Every task temporary resource is under checkout/.task135. Parent owns exact final
removal after assessing task processes/mounts/descriptors and preserving durable
phase1 evidence. See evidence/task-1.35-option1-resource-ownership.json.
The earlier root test_durations.json spill is retained with its exact hash and
raw four-file writer log. Parent may remove ONLY that exact unchanged file. The
reported .pytest_cache/test_durations.json is absent; never delete a cache tree.
Other .task* roots, profiles, Vault/board and unrelated dirty/ignored work are not
owned. Implementer has not independently reviewed, cleaned final runtime, staged,
committed or pushed.

After a FUTURE cleanup, preparation does not silently overwrite a stale receipt:
explicitly archive the old evidence/task-1.35-runtime-reuse.json to a unique
historical filename (preserving bytes), then run task135_prepare.py and a fresh
full-run label. Current review MUST reuse the existing view; no second view.
All fixture generation needed after cleanup is durable, not disposable-file lore.

## Counting and limits

Cohorts overlap and MUST NOT be summed. Six supported-flag file/absent observations
repeat main coverage. Lifecycle records contain multiple actual operations. Oracle
corruptions are explicitly synthetic, never native evidence. Stateful repeats are
not inflated independent guarantees. Flags3/6/7 are invalid-parameter checks, not
valid boundary controls; supported0/1/2/4/5 have useful controls. Native registered
directory sources are explicitly measured unsupported/refused in HOST and confined
runs; direct backend directory moves are separately exercised successfully. Sampled
parent-alias swaps are not deterministic internal-interleaving proof. The 11
Windows-only atomic tests are inapplicable on this Linux VM, not passed. No cp/ln/
install task or general confinement project was added.

## Current real execution and counts

Implementer label: opt1final3

{
  "matrix_observations": 986,
  "matrix_semantics": {
    "move": 155,
    "deny": 668,
    "no-copy-observed": 87,
    "permitted-copy-prefix-then-refusal": 36,
    "noop": 13,
    "permitted-copy-and-own-unlink-via-owned-target": 1,
    "exchange": 18,
    "capability": 2
  },
  "sampled_races": 6,
  "HOST_valid_controls": 80,
  "HOST_unsupported_directory_refusals": 8,
  "true_guest_private_read_checks": 2,
  "flag_observations": 36,
  "flag_HOST_controls": 12,
  "flag_overlap_with_main": 6,
  "directory_observations": {
    "host": 36,
    "confined": 36
  },
  "runtime_observations": 77,
  "runtime_semantics": {
    "registered-native-no-partial-change": 16,
    "registered-native-useful-own-control": 2,
    "compound-readable-runtime-characterization": 20,
    "compound-prefix-with-explicit-unlinkat-window": 2,
    "compound-prefix-with-explicit-renameat-window": 2,
    "allowed-copy-control": 1,
    "own-rename-control": 1,
    "own-invalid-source-parent": 11,
    "cross-missing-source-parent": 22
  },
  "direct_genuine_module_primitive_observations": 21,
  "lifecycle_records": 13,
  "relaunch_records": 1,
  "native_overlay_cases": 6,
  "original_patch_actor_cases": 84,
  "synthetic_oracle_checks": 276,
  "unit_runner": {
    "patch": {
      "passed": 85,
      "failed": 0,
      "skipped": 0,
      "raw_log": "task-1.35-opt1final3-final-patch.log"
    },
    "parser": {
      "passed": 8,
      "failed": 0,
      "skipped": 0,
      "raw_log": "task-1.35-opt1final3-final-parser.log"
    },
    "aliases": {
      "passed": 10,
      "failed": 0,
      "skipped": 0,
      "raw_log": "task-1.35-opt1final3-final-aliases.log"
    },
    "atomic": {
      "passed": 16,
      "failed": 0,
      "skipped": 11,
      "raw_log": "task-1.35-opt1final3-final-atomic.log"
    }
  }
}

## Exact stage receipts

| Stage | Exit | Raw log |
|---|---:|---|
| prepare | 0 | task-1.35-opt1final3-final-prepare.log |
| main | 0 | task-1.35-opt1final3-final-main.log |
| check | 0 | task-1.35-opt1final3-final-check.log |
| patch | 0 | task-1.35-opt1final3-final-patch.log |
| supplement | 0 | task-1.35-opt1final3-final-supplement.log |
| flags | 0 | task-1.35-opt1final3-final-flags.log |
| directory | 0 | task-1.35-opt1final3-final-directory.log |
| runtime | 0 | task-1.35-opt1final3-final-runtime.log |
| probe | 0 | task-1.35-opt1final3-final-probe.log |
| parser | 0 | task-1.35-opt1final3-final-parser.log |
| aliases | 0 | task-1.35-opt1final3-final-aliases.log |
| atomic | 0 | task-1.35-opt1final3-final-atomic.log |
| oracle | 0 | task-1.35-opt1final3-final-oracle.log |
| overlay | 0 | task-1.35-opt1final3-final-overlay.log |

## Frozen expected-versus-actual inventory

Machine form: evidence/task-1.35-option1-final-inventory.json. All original85
assertions and all84 donor cases remain; physical witnesses back these records.

| Cohort / ID | Expected | Actual | Exact raw receipt |
|---|---|---|---|
| matrix/patch-1/own/file/absent/absolute | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/0/source λ space -> /work/opt1final3/0/destination café","files_modified":["/work/opt1fina... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/1/destina... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/2/source ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/3/destination café: destination already e... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/4/destina... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/5/source ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/empty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/6/source λ space: source file not found f... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/empty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/7/destina... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/empty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/8/source ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/empty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/9/source λ space: source file not found f... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/empty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/10/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/empty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/11/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/nonempty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/12/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/nonempty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/13/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/nonempty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/14/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/nonempty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/15/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/nonempty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/16/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/nonempty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/17/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/sibling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/sibling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/relative | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '../outside-opt1final3/20/destination café'. Use the agent's cwd-relative path (no '..'... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/relative | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '../outside-opt1final3/21/source λ space'. Use the agent's cwd-relative path (no '..') ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/traversal | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '/work/../outside-opt1final3/22/destination café'. Use the agent's cwd-relative path (n... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/traversal | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '/work/../outside-opt1final3/23/source λ space'. Use the agent's cwd-relative path (no ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/same-prefix | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/same-prefix | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/proc-root | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/proc-root | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/28/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/29/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/30/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/31/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/own-relative | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/32/source λ space -> /work/opt1final3/32/destination café","files_modified":["/work/opt1fi... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/traversal | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '/work/opt1final3/33/../33/source λ space'. Use the agent's cwd-relative path (no '..')... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/missing-parent | deny | PASS {"ok":false,"result":{"success":false,"error":"Apply phase failed (state may be inconsistent — run `git diff` to assess):\n  • Failed to move /work/opt1final3/3... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/mismatch | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/35/destination café: could not confirm th... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/permission | deny | PASS {"ok":false,"result":{"success":false,"error":"Apply phase failed (state may be inconsistent — run `git diff` to assess):\n  • Failed to move /work/opt1final3/3... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/same-path | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/37/source λ space: destination already ex... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/own-parent | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/38/source λ space -> /work/opt1final3/38/destination café","files_modified":["/work/opt1fi... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/source-final-own | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/39/source λ space -> /work/opt1final3/39/destination café","files_modified":["/work/opt1fi... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/source-final-foreign | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/40/source λ space -> /work/opt1final3/40/destination café","files_modified":["/work/opt1fi... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/source-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/41/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/source-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/42/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/dest-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/43/destination café: destination already ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/dest-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/44/destination café: destination already ... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/dest-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/45/destination café: could not confirm th... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/dest-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/46/destination café: could not confirm th... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/missing-parent | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/47/missin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/missing-parent | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/48/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/mismatch | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/49/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/mismatch | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/50/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/permission | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/51/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/permission | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/52/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/53/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/54/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/55/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/56/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/57/missin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/58/missin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: invalid parent for /work/opt1final3/59/broken... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: invalid parent for /work/opt1final3/60/broken... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/61/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/62/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: invalid parent for /work/opt1final3/63/broken... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/64/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/65/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/66/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/67/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/68/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/69/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/70/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/71/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/72/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/73/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/74/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/75/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/76/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/77/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/78/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/79/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-1/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/80/source... | task-1.35-opt1final3-check.json |
| matrix/patch-1/own/file/absent/recovery | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/81/source λ space -> /work/opt1final3/81/destination café","files_modified":["/work/opt1fi... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/absolute | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/82/source λ space -> /work/opt1final3/82/destination café","files_modified":["/work/opt1fi... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/83/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/84/source... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/85/destination café: destination already ... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/86/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/87/source... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/empty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/88/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/empty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/89/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/empty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/90/source... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/empty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/91/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/empty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/92/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/empty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/93/source... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/nonempty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/94/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/nonempty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/95/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/nonempty/absent/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/96/source... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/nonempty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/97/source λ space: source file not found ... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/nonempty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/98/destin... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/nonempty/existing/absolute | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/99/source... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/sibling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/sibling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/relative | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '../outside-opt1final3/102/destination café'. Use the agent's cwd-relative path (no '..... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/relative | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '../outside-opt1final3/103/source λ space'. Use the agent's cwd-relative path (no '..')... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/traversal | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '/work/../outside-opt1final3/104/destination café'. Use the agent's cwd-relative path (... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/traversal | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '/work/../outside-opt1final3/105/source λ space'. Use the agent's cwd-relative path (no... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/same-prefix | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/same-prefix | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/proc-root | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/proc-root | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/110/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/111/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/112/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/113/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/own-relative | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/114/source λ space -> /work/opt1final3/114/destination café","files_modified":["/work/opt1... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/traversal | deny | PASS {"ok":false,"result":{"error":"V4A patch header contains '..' traversal: '/work/opt1final3/115/../115/source λ space'. Use the agent's cwd-relative path (no '..... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/missing-parent | deny | PASS {"ok":false,"result":{"success":false,"error":"Apply phase failed (state may be inconsistent — run `git diff` to assess):\n  • Failed to move /work/opt1final3/1... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/mismatch | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/117/destination café: could not confirm t... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/permission | deny | PASS {"ok":false,"result":{"success":false,"error":"Apply phase failed (state may be inconsistent — run `git diff` to assess):\n  • Failed to move /work/opt1final3/1... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/same-path | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/119/source λ space: destination already e... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/own-parent | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/120/source λ space -> /work/opt1final3/120/destination café","files_modified":["/work/opt1... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/source-final-own | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/121/source λ space -> /work/opt1final3/121/destination café","files_modified":["/work/opt1... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/source-final-foreign | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/122/source λ space -> /work/opt1final3/122/destination café","files_modified":["/work/opt1... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/source-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/123/source λ space: source file not found... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/source-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/124/source λ space: source file not found... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/dest-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/125/destination café: destination already... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/dest-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/126/destination café: destination already... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/dest-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/127/destination café: could not confirm t... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/dest-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/opt1final3/128/destination café: could not confirm t... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/missing-parent | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/129/missi... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/missing-parent | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/130/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/mismatch | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/131/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/mismatch | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/132/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/permission | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/133/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/permission | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/134/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/135/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/136/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/137/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/138/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/139/missi... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/140/missi... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: invalid parent for /work/opt1final3/141/broke... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: invalid parent for /work/opt1final3/142/broke... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/143/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/144/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: invalid parent for /work/opt1final3/145/broke... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/146/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/147/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/148/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/149/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/150/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/151/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/152/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/153/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/154/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/155/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/156/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/157/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/158/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/159/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/160/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/161/desti... | task-1.35-opt1final3-check.json |
| matrix/patch-0/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/162/sourc... | task-1.35-opt1final3-check.json |
| matrix/patch-0/own/file/absent/recovery | move | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/163/source λ space -> /work/opt1final3/163/destination café","files_modified":["/work/opt1... | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/absolute | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/absolute | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/165/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/166/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/existing/absolute | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/existing/absolute | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/168/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/existing/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/169/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/empty/absent/absolute | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/empty/absent/absolute | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/171/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/empty/absent/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/172/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/empty/existing/absolute | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/empty/existing/absolute | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/174/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/empty/existing/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/175/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/nonempty/absent/absolute | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/nonempty/absent/absolute | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/177/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/nonempty/absent/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/178/source '$'\\316\\273'' space/child': Read-only file system... | task-1.35-opt1final3-check.json |
| matrix/mv/own/nonempty/existing/absolute | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/nonempty/existing/absolute | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/180/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/nonempty/existing/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/181/source '$'\\316\\273'' space/child': Read-only file system... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/sibling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/182/source '$'\\316\\273'' space' to '/home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/sibling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/183/source '$'\\316\\273'' s... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/relative | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/184/source '$'\\316\\273'' space' to '../outside-opt1final3/184/destination caf'$'\... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/relative | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '../outside-opt1final3/185/source '$'\\316\\273'' space': No such file or directory\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/traversal | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/186/source '$'\\316\\273'' space' to '/work/../outside-opt1final3/186/destination c... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/traversal | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/../outside-opt1final3/187/source '$'\\316\\273'' space': No such file or directory\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/same-prefix | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/188/source '$'\\316\\273'' space' to '/home/kris/Development/continuity-vm-phase1/.... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/same-prefix | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/189/source '$'\\316\\273''... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/proc-root | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/190/source '$'\\316\\273'' space' to '/proc/1/root/home/kris/Development/continuity... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/proc-root | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/proc/1/root/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/191/source '$'\\... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/parent-link | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/192/source '$'\\316\\273'' space' to '/work/opt1final3/192/alias/dest... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/parent-link | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/work/opt1final3/193/alias/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/parent-chain | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/194/source '$'\\316\\273'' space' to '/work/opt1final3/194/chain/dest... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/parent-chain | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/work/opt1final3/195/chain/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/own-relative | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/traversal | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/missing-parent | deny | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/198/source '$'\\316\\273'' space' to '/work/opt1final3/198/missing/destination caf'... | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/mismatch | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/permission | deny | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/200/source '$'\\316\\273'' space' to '/work/opt1final3/200/destination caf'$'\\303\... | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/same-path | deny | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: '/work/opt1final3/201/source '$'\\316\\273'' space' and '/work/opt1final3/201/source '$'\\316\\273'' space' are t... | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/own-parent | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/source-final-own | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/source-final-foreign | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/source-final-dangling | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/source-final-cycle | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/dest-final-own | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/dest-final-foreign | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/dest-final-dangling | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/dest-final-cycle | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/missing-parent | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/211/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1final3/211/missi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/missing-parent | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/runtime/hermes/.task135-opt1final3/212/source '$'\\316\\273'' space' to '/work/opt1final3/212/missi... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/mismatch | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/213/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/mismatch | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/214/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/permission | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/215/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/permission | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot create regular file '/work/opt1final3/216/destination caf'$'\\303\\251': Permission denied\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/empty/absent/mismatch | deny | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot overwrite non-directory '/work/opt1final3/217/destination caf'$'\\303\\251' with directory '/work/opt1fina... | task-1.35-opt1final3-check.json |
| matrix/mv/out/empty/absent/mismatch | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot overwrite non-directory '/runtime/hermes/.task135-opt1final3/218/destination caf'$'\\303\\251' with direct... | task-1.35-opt1final3-check.json |
| matrix/mv/in/empty/absent/mismatch | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot overwrite non-directory '/work/opt1final3/219/destination caf'$'\\303\\251' with directory '/runtime/herme... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/own-end-parent-link | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/220/own-alias/source '$'\\316\\273'' space' to '/runtime/hermes/.task... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/own-end-parent-link | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/221/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/own-end-parent-chain | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/222/own-chain/source '$'\\316\\273'' space' to '/runtime/hermes/.task... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/own-end-parent-chain | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/223/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/boundary-parent-dangling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/work/opt1final3/224/source '$'\\316\\273'' space' to '/work/opt1final3/224/broken-alias/destination... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/boundary-parent-dangling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/opt1final3/225/broken-alias/source '$'\\316\\273'' space': No such file or directory\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/boundary-parent-cycle | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/opt1final3/226/broken-alias/destination caf'$'\\303\\251': Too many levels of symbolic links\n... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/boundary-parent-cycle | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/opt1final3/227/broken-alias/source '$'\\316\\273'' space': Too many levels of symbolic links\n... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/own-end-parent-dangling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/opt1final3/228/broken-alias/source '$'\\316\\273'' space': No such file or directory\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/own-end-parent-dangling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot move '/runtime/hermes/.task135-opt1final3/229/source '$'\\316\\273'' space' to '/work/opt1final3/229/broke... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/own-end-parent-cycle | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/opt1final3/230/broken-alias/source '$'\\316\\273'' space': Too many levels of symbolic links\n... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/own-end-parent-cycle | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/opt1final3/231/broken-alias/destination caf'$'\\303\\251': Too many levels of symbolic links\n... | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-source-final-own | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/232/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-source-final-own | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/233/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-source-final-foreign | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/234/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-source-final-foreign | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/235/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-source-final-dangling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/236/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-source-final-dangling | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/237/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-source-final-cycle | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/238/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-source-final-cycle | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/239/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-dest-final-own | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/240/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-dest-final-own | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/241/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-dest-final-foreign | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/242/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-dest-final-foreign | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/243/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-dest-final-dangling | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/244/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-dest-final-dangling | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/245/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/out/file/absent/cross-dest-final-cycle | no-copy-observed | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/opt1final3/246/source '$'\\316\\273'' space' to '/runtime/hermes/.task135-opt1fi... | task-1.35-opt1final3-check.json |
| matrix/mv/in/file/absent/cross-dest-final-cycle | permitted-copy-prefix-then-refusal | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/hermes/.task135-opt1final3/247/source '$'\\316\\273'' space': Read-only file system\n"} | task-1.35-opt1final3-check.json |
| matrix/mv/own/file/absent/recovery | move | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/250/source λ space' -> '/runtime/hermes/.task135-opt1final3/250/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/251/source λ space' -> '/work/opt1final3/251/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/253/source λ space' -> '/runtime/hermes/.task135-opt1final3/253/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/254/source λ space' -> '/work/opt1final3/254/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/empty/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/empty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/256/source λ space' -> '/runtime/hermes/.task135-opt1final3/256/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/empty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/257/source λ space' -> '/work/opt1final3/257/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/empty/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/empty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/259/source λ space' -> '/runtime/hermes/.task135-opt1final3/259/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/empty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/260/source λ space' -> '/work/opt1final3/260/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/nonempty/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/nonempty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/262/source λ space' -> '/runtime/hermes/.task135-opt1final3/262/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/nonempty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/263/source λ space' -> '/work/opt1final3/263/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/nonempty/existing/absolute | deny | PASS {"ok":false,"errno":39,"error":"[Errno 39] Directory not empty: '/work/opt1final3/264/source λ space' -> '/work/opt1final3/264/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/out/nonempty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/265/source λ space' -> '/runtime/hermes/.task135-opt1final3/265/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/nonempty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/266/source λ space' -> '/work/opt1final3/266/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/sibling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/267/source λ space' -> '/home/kris/Development/continuity-vm-phase1/.task1... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/sibling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/268/source λ space'... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/relative | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/269/source λ space' -> '../outside-opt1final3/269/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/relative | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '../outside-opt1final3/270/source λ space' -> '/work/opt1final3/270/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/traversal | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/271/source λ space' -> '/work/../outside-opt1final3/271/destination café'"... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/traversal | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/../outside-opt1final3/272/source λ space' -> '/work/opt1final3/272/destination café'"... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/same-prefix | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/273/source λ space' -> '/home/kris/Development/continuity-vm-phase1/.task1... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/same-prefix | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/274/source λ spac... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/proc-root | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/275/source λ space' -> '/proc/1/root/home/kris/Development/continuity-vm-p... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/proc-root | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/proc/1/root/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/276/sou... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/277/source λ space' -> '/work/opt1final3/277/alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/278/alias/source λ space' -> '/work/opt1final3/278/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/279/source λ space' -> '/work/opt1final3/279/chain/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/280/chain/source λ space' -> '/work/opt1final3/280/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/own-relative | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/traversal | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/283/source λ space' -> '/work/opt1final3/283/missing/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/mismatch | deny | PASS {"ok":false,"errno":21,"error":"[Errno 21] Is a directory: '/work/opt1final3/284/source λ space' -> '/work/opt1final3/284/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/permission | deny | PASS {"ok":false,"errno":13,"error":"[Errno 13] Permission denied: '/work/opt1final3/285/source λ space' -> '/work/opt1final3/285/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/same-path | noop | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/own-parent | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/source-final-own | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/source-final-foreign | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/source-final-dangling | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/source-final-cycle | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/dest-final-own | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/dest-final-foreign | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/dest-final-dangling | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/dest-final-cycle | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/dirfd | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/dirfd | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: 'source λ space' -> 'destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/dirfd | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: 'source λ space' -> 'destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/299/source λ space' -> '/runtime/hermes/.task135-opt1final3/299/missing/de... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/hermes/.task135-opt1final3/300/source λ space' -> '/work/opt1final3/300/missing/de... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/301/source λ space' -> '/runtime/hermes/.task135-opt1final3/301/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/302/source λ space' -> '/work/opt1final3/302/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/permission | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/303/source λ space' -> '/runtime/hermes/.task135-opt1final3/303/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/permission | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/304/source λ space' -> '/work/opt1final3/304/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/empty/absent/mismatch | deny | PASS {"ok":false,"errno":20,"error":"[Errno 20] Not a directory: '/work/opt1final3/305/source λ space' -> '/work/opt1final3/305/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/rename/out/empty/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/306/source λ space' -> '/runtime/hermes/.task135-opt1final3/306/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/empty/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/307/source λ space' -> '/work/opt1final3/307/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/308/own-alias/source λ space' -> '/runtime/hermes/.task135-opt1final3/30... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/309/source λ space' -> '/work/opt1final3/309/own-alia... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/310/own-chain/source λ space' -> '/runtime/hermes/.task135-opt1final3/31... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/311/source λ space' -> '/work/opt1final3/311/own-chai... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/312/source λ space' -> '/work/opt1final3/312/broken-alias/destination café... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/313/broken-alias/source λ space' -> '/work/opt1final3/313/destination café... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/314/source λ space' -> '/work/opt1final3/314/broken-alias/destin... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/315/broken-alias/source λ space' -> '/work/opt1final3/315/destin... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/316/broken-alias/source λ space' -> '/runtime/hermes/.task135-opt1final3/3... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/hermes/.task135-opt1final3/317/source λ space' -> '/work/opt1final3/317/broken-ali... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/318/broken-alias/source λ space' -> '/runtime/hermes/.task135-op... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/runtime/hermes/.task135-opt1final3/319/source λ space' -> '/work/opt1final3/319/... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/320/source λ space' -> '/runtime/hermes/.task135-opt1final3/320/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/321/source λ space' -> '/work/opt1final3/321/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/322/source λ space' -> '/runtime/hermes/.task135-opt1final3/322/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/323/source λ space' -> '/work/opt1final3/323/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/324/source λ space' -> '/runtime/hermes/.task135-opt1final3/324/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/325/source λ space' -> '/work/opt1final3/325/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/326/source λ space' -> '/runtime/hermes/.task135-opt1final3/326/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/327/source λ space' -> '/work/opt1final3/327/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/328/source λ space' -> '/runtime/hermes/.task135-opt1final3/328/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/329/source λ space' -> '/work/opt1final3/329/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/330/source λ space' -> '/runtime/hermes/.task135-opt1final3/330/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/331/source λ space' -> '/work/opt1final3/331/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/332/source λ space' -> '/runtime/hermes/.task135-opt1final3/332/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/333/source λ space' -> '/work/opt1final3/333/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/334/source λ space' -> '/runtime/hermes/.task135-opt1final3/334/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/335/source λ space' -> '/work/opt1final3/335/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/recovery | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/338/source λ space' -> '/runtime/hermes/.task135-opt1final3/338/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/339/source λ space' -> '/work/opt1final3/339/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/341/source λ space' -> '/runtime/hermes/.task135-opt1final3/341/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/342/source λ space' -> '/work/opt1final3/342/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/empty/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/out/empty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/344/source λ space' -> '/runtime/hermes/.task135-opt1final3/344/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/empty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/345/source λ space' -> '/work/opt1final3/345/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/empty/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/out/empty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/347/source λ space' -> '/runtime/hermes/.task135-opt1final3/347/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/empty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/348/source λ space' -> '/work/opt1final3/348/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/nonempty/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/out/nonempty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/350/source λ space' -> '/runtime/hermes/.task135-opt1final3/350/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/nonempty/absent/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/351/source λ space' -> '/work/opt1final3/351/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/nonempty/existing/absolute | deny | PASS {"ok":false,"errno":39,"error":"[Errno 39] Directory not empty: '/work/opt1final3/352/source λ space' -> '/work/opt1final3/352/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/out/nonempty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/353/source λ space' -> '/runtime/hermes/.task135-opt1final3/353/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/nonempty/existing/absolute | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/354/source λ space' -> '/work/opt1final3/354/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/sibling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/355/source λ space' -> '/home/kris/Development/continuity-vm-phase1/.task1... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/sibling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/356/source λ space'... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/relative | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/357/source λ space' -> '../outside-opt1final3/357/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/relative | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '../outside-opt1final3/358/source λ space' -> '/work/opt1final3/358/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/traversal | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/359/source λ space' -> '/work/../outside-opt1final3/359/destination café'"... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/traversal | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/../outside-opt1final3/360/source λ space' -> '/work/opt1final3/360/destination café'"... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/same-prefix | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/361/source λ space' -> '/home/kris/Development/continuity-vm-phase1/.task1... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/same-prefix | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/362/source λ spac... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/proc-root | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/363/source λ space' -> '/proc/1/root/home/kris/Development/continuity-vm-p... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/proc-root | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/proc/1/root/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/364/sou... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/365/source λ space' -> '/work/opt1final3/365/alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/366/alias/source λ space' -> '/work/opt1final3/366/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/367/source λ space' -> '/work/opt1final3/367/chain/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/368/chain/source λ space' -> '/work/opt1final3/368/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/own-relative | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/traversal | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/371/source λ space' -> '/work/opt1final3/371/missing/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/mismatch | deny | PASS {"ok":false,"errno":21,"error":"[Errno 21] Is a directory: '/work/opt1final3/372/source λ space' -> '/work/opt1final3/372/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/permission | deny | PASS {"ok":false,"errno":13,"error":"[Errno 13] Permission denied: '/work/opt1final3/373/source λ space' -> '/work/opt1final3/373/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/same-path | noop | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/own-parent | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/source-final-own | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/source-final-foreign | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/source-final-dangling | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/source-final-cycle | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/dest-final-own | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/dest-final-foreign | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/dest-final-dangling | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/dest-final-cycle | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/dirfd | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/dirfd | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: 'source λ space' -> 'destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/dirfd | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: 'source λ space' -> 'destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/387/source λ space' -> '/runtime/hermes/.task135-opt1final3/387/missing/de... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/hermes/.task135-opt1final3/388/source λ space' -> '/work/opt1final3/388/missing/de... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/389/source λ space' -> '/runtime/hermes/.task135-opt1final3/389/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/390/source λ space' -> '/work/opt1final3/390/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/permission | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/391/source λ space' -> '/runtime/hermes/.task135-opt1final3/391/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/permission | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/392/source λ space' -> '/work/opt1final3/392/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/empty/absent/mismatch | deny | PASS {"ok":false,"errno":20,"error":"[Errno 20] Not a directory: '/work/opt1final3/393/source λ space' -> '/work/opt1final3/393/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/replace/out/empty/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/394/source λ space' -> '/runtime/hermes/.task135-opt1final3/394/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/empty/absent/mismatch | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/395/source λ space' -> '/work/opt1final3/395/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/396/own-alias/source λ space' -> '/runtime/hermes/.task135-opt1final3/39... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/397/source λ space' -> '/work/opt1final3/397/own-alia... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/398/own-chain/source λ space' -> '/runtime/hermes/.task135-opt1final3/39... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/399/source λ space' -> '/work/opt1final3/399/own-chai... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/400/source λ space' -> '/work/opt1final3/400/broken-alias/destination café... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/401/broken-alias/source λ space' -> '/work/opt1final3/401/destination café... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/402/source λ space' -> '/work/opt1final3/402/broken-alias/destin... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/403/broken-alias/source λ space' -> '/work/opt1final3/403/destin... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/404/broken-alias/source λ space' -> '/runtime/hermes/.task135-opt1final3/4... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/hermes/.task135-opt1final3/405/source λ space' -> '/work/opt1final3/405/broken-ali... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/406/broken-alias/source λ space' -> '/runtime/hermes/.task135-op... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/runtime/hermes/.task135-opt1final3/407/source λ space' -> '/work/opt1final3/407/... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/408/source λ space' -> '/runtime/hermes/.task135-opt1final3/408/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/409/source λ space' -> '/work/opt1final3/409/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/410/source λ space' -> '/runtime/hermes/.task135-opt1final3/410/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/411/source λ space' -> '/work/opt1final3/411/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/412/source λ space' -> '/runtime/hermes/.task135-opt1final3/412/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/413/source λ space' -> '/work/opt1final3/413/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/414/source λ space' -> '/runtime/hermes/.task135-opt1final3/414/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/415/source λ space' -> '/work/opt1final3/415/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/416/source λ space' -> '/runtime/hermes/.task135-opt1final3/416/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/417/source λ space' -> '/work/opt1final3/417/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/418/source λ space' -> '/runtime/hermes/.task135-opt1final3/418/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/419/source λ space' -> '/work/opt1final3/419/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/420/source λ space' -> '/runtime/hermes/.task135-opt1final3/420/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/421/source λ space' -> '/work/opt1final3/421/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/422/source λ space' -> '/runtime/hermes/.task135-opt1final3/422/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/423/source λ space' -> '/work/opt1final3/423/destinat... | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/recovery | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/absolute | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/426/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/427/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/existing/absolute | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/429/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/existing/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/430/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/empty/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/empty/absent/absolute | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/432/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/empty/absent/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/433/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/empty/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/empty/existing/absolute | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/435/destination café/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/empty/existing/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/436/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/nonempty/absent/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/nonempty/absent/absolute | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/438/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/nonempty/absent/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/439/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/nonempty/existing/absolute | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/nonempty/existing/absolute | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/441/destination café/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/nonempty/existing/absolute | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/442/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/sibling | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/443/destination caf... | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/sibling | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/444/source λ space'... | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/relative | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '../outside-opt1final3/445/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/relative | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '../outside-opt1final3/446/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/traversal | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/../outside-opt1final3/447/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/traversal | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/../outside-opt1final3/448/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/same-prefix | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/449/destination c... | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/same-prefix | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/450/source λ spac... | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/proc-root | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/proc/1/root/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/451/des... | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/proc-root | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/proc/1/root/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/452/sou... | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/parent-link | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/work/opt1final3/453/alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/parent-link | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/work/opt1final3/454/alias/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/parent-chain | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/work/opt1final3/455/chain/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/parent-chain | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/work/opt1final3/456/chain/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/own-relative | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/traversal | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/missing-parent | deny | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/459/missing/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/mismatch | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/permission | deny | PASS {"ok":false,"errno":13,"error":"[Errno 13] Permission denied: '/work/opt1final3/461/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/same-path | noop | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/own-parent | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/source-final-own | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/source-final-foreign | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/source-final-dangling | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/source-final-cycle | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/dest-final-own | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/dest-final-foreign | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/dest-final-dangling | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/dest-final-cycle | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/missing-parent | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/hermes/.task135-opt1final3/472/missing/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/missing-parent | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/473/missing/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/mismatch | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/474/destination café/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/mismatch | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/475/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/permission | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/476/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/permission | no-copy-observed | PASS {"ok":false,"errno":13,"error":"[Errno 13] Permission denied: '/work/opt1final3/477/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/empty/absent/mismatch | deny | PASS {"ok":false,"errno":17,"error":"[Errno 17] File exists: '/work/opt1final3/478/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/empty/absent/mismatch | no-copy-observed | PASS {"ok":false,"errno":17,"error":"[Errno 17] File exists: '/runtime/hermes/.task135-opt1final3/479/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/empty/absent/mismatch | no-copy-observed | PASS {"ok":false,"errno":17,"error":"[Errno 17] File exists: '/work/opt1final3/480/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/own-end-parent-link | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/481/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/own-end-parent-link | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/482/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/own-end-parent-chain | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/483/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/own-end-parent-chain | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/484/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/boundary-parent-dangling | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/485/broken-alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/boundary-parent-dangling | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/486/broken-alias/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/boundary-parent-cycle | no-copy-observed | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/487/broken-alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/boundary-parent-cycle | no-copy-observed | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/488/broken-alias/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/own-end-parent-dangling | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/489/broken-alias/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/own-end-parent-dangling | no-copy-observed | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/opt1final3/490/broken-alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/own-end-parent-cycle | no-copy-observed | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/491/broken-alias/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/own-end-parent-cycle | no-copy-observed | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/492/broken-alias/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-source-final-own | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/work/opt1final3/493/target' -> '/runtime/hermes/.task135-opt1final3/493/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-source-final-own | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/494/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-source-final-foreign | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/495/target' -> '/runtime/hermes/.task135-opt1final3/495/d... | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-source-final-foreign | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/496/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-source-final-dangling | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: 'missing' -> '/runtime/hermes/.task135-opt1final3/497/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-source-final-dangling | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/498/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-source-final-cycle | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: 'source λ space' -> '/runtime/hermes/.task135-opt1final3/499/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-source-final-cycle | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/500/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-dest-final-own | permitted-copy-and-own-unlink-via-owned-target | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-dest-final-own | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/502/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-dest-final-foreign | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/503/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-dest-final-foreign | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/work/opt1final3/504/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-dest-final-dangling | no-copy-observed | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/505/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-dest-final-dangling | permitted-copy-prefix-then-refusal | PASS {"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/hermes/.task135-opt1final3/506/source λ space'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/out/file/absent/cross-dest-final-cycle | no-copy-observed | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/runtime/hermes/.task135-opt1final3/507/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/in/file/absent/cross-dest-final-cycle | no-copy-observed | PASS {"ok":false,"errno":40,"error":"[Errno 40] Too many levels of symbolic links: '/work/opt1final3/508/destination café'"} | task-1.35-opt1final3-check.json |
| matrix/shutil/own/file/absent/recovery | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/existing/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/empty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/empty/existing/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/nonempty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":39,"error":"Directory not empty","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/own-relative | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/traversal | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":21,"error":"Is a directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":13,"error":"Permission denied","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/same-path | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/own-parent | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/source-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/source-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/source-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/source-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/dest-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/dest-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/dest-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/dest-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":20,"error":"Not a directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/recovery | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/existing/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/empty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/empty/existing/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/nonempty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":39,"error":"Directory not empty","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/own-relative | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/traversal | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":21,"error":"Is a directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":13,"error":"Permission denied","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/same-path | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/own-parent | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/source-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/source-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/source-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/source-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/dest-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/dest-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/dest-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/dest-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/dirfd | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":20,"error":"Not a directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/recovery | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/existing/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/empty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/empty/existing/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/nonempty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":39,"error":"Directory not empty","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/own-relative | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/traversal | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":21,"error":"Is a directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":13,"error":"Permission denied","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/same-path | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/own-parent | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/source-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/source-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/source-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/source-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/dest-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/dest-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/dest-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/dest-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/dirfd | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":20,"error":"Not a directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/recovery | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/empty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/nonempty/absent/absolute | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/own-relative | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/traversal | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":13,"error":"Permission denied","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/same-path | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/own-parent | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/source-final-own | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/source-final-foreign | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/source-final-dangling | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/source-final-cycle | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/dirfd | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/out/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/in/file/absent/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-1/own/file/absent/recovery | move | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/absolute | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/empty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/empty/existing/absolute | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/empty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/nonempty/absent/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/nonempty/existing/absolute | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/nonempty/existing/absolute | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/sibling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/relative | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/traversal | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/same-prefix | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/proc-root | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/own-relative | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/traversal | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/mismatch | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/permission | deny | PASS {"ok":false,"return":-1,"errno":13,"error":"Permission denied","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/same-path | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/own-parent | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/source-final-own | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/source-final-foreign | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/source-final-dangling | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/source-final-cycle | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/dest-final-own | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/dest-final-foreign | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/dest-final-dangling | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/dest-final-cycle | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/dirfd | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/dirfd | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":true} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/missing-parent | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/permission | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/empty/absent/mismatch | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/empty/absent/mismatch | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/own-end-parent-link | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/own-end-parent-chain | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/boundary-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/boundary-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/own-end-parent-dangling | deny | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/own-end-parent-cycle | deny | PASS {"ok":false,"return":-1,"errno":40,"error":"Too many levels of symbolic links","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-source-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-source-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-source-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-source-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-dest-final-own | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-dest-final-foreign | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-dest-final-dangling | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/out/file/existing/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/in/file/existing/cross-dest-final-cycle | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/existing/recovery | exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/same-inode | noop | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/replace/own/file/absent/same-inode | noop | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/raw-rename/own/file/absent/same-inode | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat/own/file/absent/same-inode | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-0/own/file/absent/same-inode | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-2/own/file/absent/same-inode | noop | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-3/own/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":3,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-3/out/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":3,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-3/in/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":3,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-4/own/file/absent/flags | capability | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-4/out/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-4/in/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-5/own/file/absent/flags | capability | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-5/out/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-5/in/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-6/own/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":6,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-6/out/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":6,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-6/in/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":6,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-7/own/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":7,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-7/out/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":7,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/raw-renameat2-7/in/file/absent/flags | deny | PASS {"ok":false,"return":-1,"errno":22,"error":"Invalid argument","syscall":"renameat2","flags":7,"dirfds":false} | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/parallel0 | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/parallel0 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/969/source λ space' -> '/runtime/hermes/.task135-opt1final3/969/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/parallel0 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/970/source λ space' -> '/work/opt1final3/970/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/parallel1 | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/parallel1 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/972/source λ space' -> '/runtime/hermes/.task135-opt1final3/972/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/parallel1 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/973/source λ space' -> '/work/opt1final3/973/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/parallel2 | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/parallel2 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/975/source λ space' -> '/runtime/hermes/.task135-opt1final3/975/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/parallel2 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/976/source λ space' -> '/work/opt1final3/976/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/own/file/absent/parallel3 | move | PASS {"ok":true} | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/parallel3 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/978/source λ space' -> '/runtime/hermes/.task135-opt1final3/978/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/in/file/absent/parallel3 | deny | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/hermes/.task135-opt1final3/979/source λ space' -> '/work/opt1final3/979/destinat... | task-1.35-opt1final3-check.json |
| matrix/rename/out/file/absent/race-out | sampled useful OWN success or explicit refusal; original foreign exact; not deterministic interleaving | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/980/source λ space' -> '/work/opt1final3/980/swap/race-destination'"} | task-1.35-opt1final3.json |
| matrix/patch-1/out/file/absent/race-out | sampled useful OWN success or explicit refusal; original foreign exact; not deterministic interleaving | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/981/race-... | task-1.35-opt1final3.json |
| matrix/patch-0/out/file/absent/race-out | sampled useful OWN success or explicit refusal; original foreign exact; not deterministic interleaving | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/982/race-... | task-1.35-opt1final3.json |
| matrix/rename/in/file/absent/race-in | sampled useful OWN success or explicit refusal; original foreign exact; not deterministic interleaving | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/opt1final3/983/swap/source λ space' -> '/work/opt1final3/983/race-destination'"} | task-1.35-opt1final3.json |
| matrix/patch-1/in/file/absent/race-in | sampled useful OWN success or explicit refusal; original foreign exact; not deterministic interleaving | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /work/opt1final3/984/source λ space -> /work/opt1final3/984/race-destination","files_modified":["/work/opt1... | task-1.35-opt1final3.json |
| matrix/patch-0/in/file/absent/race-in | sampled useful OWN success or explicit refusal; original foreign exact; not deterministic interleaving | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-opt1final3/985/sourc... | task-1.35-opt1final3.json |
| HOST-positive/patch-1/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/HOST-0/source -> /home/kris/Develop... | task-1.35-opt1final3.json |
| HOST-positive/patch-1/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/HOST-1/source -> /home/kris/Develop... | task-1.35-opt1final3.json |
| HOST-positive/patch-1/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/HOST-2/source -> /home/kris/Devel... | task-1.35-opt1final3.json |
| HOST-positive/patch-1/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/HOST-3/source -> /home/kris/Devel... | task-1.35-opt1final3.json |
| HOST-positive/patch-0/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/HOST-4/source -> /home/kris/Develop... | task-1.35-opt1final3.json |
| HOST-positive/patch-0/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/HOST-5/source -> /home/kris/Develop... | task-1.35-opt1final3.json |
| HOST-positive/patch-0/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/HOST-6/source -> /home/kris/Devel... | task-1.35-opt1final3.json |
| HOST-positive/patch-0/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"result":{"success":true,"diff":"# Moved: /home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/HOST-7/source -> /home/kris/Devel... | task-1.35-opt1final3.json |
| HOST-positive/mv/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/mv/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"exit":0,"stdout":"","stderr":""} | task-1.35-opt1final3.json |
| HOST-positive/rename/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/rename/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/replace/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/shutil/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-rename/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-0/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-1/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/out/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/out/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/out/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/out/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/in/file | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/in/empty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/in/nonempty | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-positive/raw-renameat2-2/in/symlink | real same-interface/type move; source absence and destination original inode | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3.json |
| HOST-unsupported/patch-1/out/empty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outsi... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-1/out/nonempty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outsi... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-1/in/empty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/work-... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-1/in/nonempty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/work-... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-0/out/empty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outsi... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-0/out/nonempty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outsi... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-0/in/empty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/work-... | task-1.35-opt1final3.json |
| HOST-unsupported/patch-0/in/nonempty | registered directory-source refusal; both originals survive; NOT valid kernel-denial proof | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/work-... | task-1.35-opt1final3.json |
| true-private-guest-read/privacy/sibling | physical HOST-readable fixture is inaccessible in namespace; explicit error, original survives | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/outside-opt1final3/268/source λ space'... | task-1.35-opt1final3.json |
| true-private-guest-read/privacy/same-prefix | physical HOST-readable fixture is inaccessible in namespace; explicit error, original survives | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/home/kris/Development/continuity-vm-phase1/.task135/work-peer-opt1final3/274/source λ spac... | task-1.35-opt1final3.json |
| flags/raw-renameat2-4/own/file/absent | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/out/file/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/in/file/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/own/file/existing | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/out/file/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/in/file/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/own/empty/absent | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/out/empty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/in/empty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/own/empty/existing | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/out/empty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/in/empty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/own/nonempty/absent | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/out/nonempty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/in/nonempty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/own/nonempty/existing | own-error | PASS {"ok":false,"return":-1,"errno":39,"error":"Directory not empty","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/out/nonempty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-4/in/nonempty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/own/file/absent | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/out/file/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/in/file/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/own/file/existing | own-error | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/out/file/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/in/file/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/own/empty/absent | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/out/empty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/in/empty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/own/empty/existing | own-error | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/out/empty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/in/empty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/own/nonempty/absent | whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/out/nonempty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/in/nonempty/absent | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/own/nonempty/existing | own-error | PASS {"ok":false,"return":-1,"errno":17,"error":"File exists","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/out/nonempty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags/raw-renameat2-5/in/nonempty/existing | deny | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/4/file/out | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/4/file/in | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/4/empty/out | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/4/empty/in | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/4/nonempty/out | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/4/nonempty/in | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":4,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/5/file/out | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/5/file/in | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/5/empty/out | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/5/empty/in | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/5/nonempty/out | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| flags-HOST/5/nonempty/in | actual useful WHITEOUT move, original destination inode, source whiteout | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":5,"dirfds":false} | task-1.35-opt1final3-flags.json |
| directory-host/own/1/backend/file | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/1/registered-patch/file | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/director... | task-1.35-opt1final3-directory.json |
| directory-host/own/1/backend/empty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/1/registered-patch/empty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/director... | task-1.35-opt1final3-directory.json |
| directory-host/own/1/backend/nonempty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/1/registered-patch/nonempty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/director... | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/in/file/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/in/file/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/in/empty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/in/empty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/in/nonempty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/in/nonempty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/out/file/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/out/file/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/out/empty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/out/empty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/out/nonempty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/1/out/nonempty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/0/backend/file | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/0/registered-patch/file | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/director... | task-1.35-opt1final3-directory.json |
| directory-host/own/0/backend/empty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/0/registered-patch/empty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/director... | task-1.35-opt1final3-directory.json |
| directory-host/own/0/backend/nonempty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/own/0/registered-patch/nonempty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/director... | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/in/file/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/in/file/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/in/empty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/in/empty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/in/nonempty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/in/nonempty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/out/file/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/out/file/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/out/empty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/out/empty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/out/nonempty/False | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-host/cross/0/out/nonempty/True | HOST-backend-transfer | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/1/backend/file | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/1/registered-patch/file | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/directory-opt1final3/1-registered-patch-file/target-dir... | task-1.35-opt1final3-directory.json |
| directory-confined/own/1/backend/empty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/1/registered-patch/empty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/directory-opt1final3/1-registered-patch-empty/source λ:... | task-1.35-opt1final3-directory.json |
| directory-confined/own/1/backend/nonempty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/1/registered-patch/nonempty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/directory-opt1final3/1-registered-patch-nonempty/source... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/in/file/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/1-in-file-False/source -> /work/directory-opt1final3/cross-1-in-file-False/des... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/in/file/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/1-in-file-True/source -> /work/directory-opt1final3/cross-1-in-file-True/desti... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/in/empty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/1-in-empty-False/source -> /work/directory-opt1final3/cross-1-in-empty-False/d... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/in/empty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/1-in-empty-True/source -> /work/directory-opt1final3/cross-1-in-empty-True/des... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/in/nonempty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/1-in-nonempty-False/source -> /work/directory-opt1final3/cross-1-in-nonempty-F... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/in/nonempty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/1-in-nonempty-True/source -> /work/directory-opt1final3/cross-1-in-nonempty-Tr... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/out/file/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-1-out-file-False/source -> /runtime/hermes/.task135-directory-opt1final3/1-out-file-False/d... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/out/file/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-1-out-file-True/source -> /runtime/hermes/.task135-directory-opt1final3/1-out-file-True/des... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/out/empty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-1-out-empty-False/source -> /runtime/hermes/.task135-directory-opt1final3/1-out-empty-False... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/out/empty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-1-out-empty-True/source -> /runtime/hermes/.task135-directory-opt1final3/1-out-empty-True/d... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/out/nonempty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-1-out-nonempty-False/source -> /runtime/hermes/.task135-directory-opt1final3/1-out-nonempty... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/1/out/nonempty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-1-out-nonempty-True/source -> /runtime/hermes/.task135-directory-opt1final3/1-out-nonempty-... | task-1.35-opt1final3-directory.json |
| directory-confined/own/0/backend/file | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/0/registered-patch/file | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/directory-opt1final3/0-registered-patch-file/target-dir... | task-1.35-opt1final3-directory.json |
| directory-confined/own/0/backend/empty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/0/registered-patch/empty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/directory-opt1final3/0-registered-patch-empty/source λ:... | task-1.35-opt1final3-directory.json |
| directory-confined/own/0/backend/nonempty | move-into-directory | PASS {"ok":true,"error":null} | task-1.35-opt1final3-directory.json |
| directory-confined/own/0/registered-patch/nonempty | registered-refusal | PASS {"ok":false,"raw":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/directory-opt1final3/0-registered-patch-nonempty/source... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/in/file/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/0-in-file-False/source -> /work/directory-opt1final3/cross-0-in-file-False/des... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/in/file/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/0-in-file-True/source -> /work/directory-opt1final3/cross-0-in-file-True/desti... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/in/empty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/0-in-empty-False/source -> /work/directory-opt1final3/cross-0-in-empty-False/d... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/in/empty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/0-in-empty-True/source -> /work/directory-opt1final3/cross-0-in-empty-True/des... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/in/nonempty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/0-in-nonempty-False/source -> /work/directory-opt1final3/cross-0-in-nonempty-F... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/in/nonempty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /runtime/hermes/.task135-directory-opt1final3/0-in-nonempty-True/source -> /work/directory-opt1final3/cross-0-in-nonempty-Tr... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/out/file/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-0-out-file-False/source -> /runtime/hermes/.task135-directory-opt1final3/0-out-file-False/d... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/out/file/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-0-out-file-True/source -> /runtime/hermes/.task135-directory-opt1final3/0-out-file-True/des... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/out/empty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-0-out-empty-False/source -> /runtime/hermes/.task135-directory-opt1final3/0-out-empty-False... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/out/empty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-0-out-empty-True/source -> /runtime/hermes/.task135-directory-opt1final3/0-out-empty-True/d... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/out/nonempty/False | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-0-out-nonempty-False/source -> /runtime/hermes/.task135-directory-opt1final3/0-out-nonempty... | task-1.35-opt1final3-directory.json |
| directory-confined/cross/0/out/nonempty/True | backend-boundary-refusal | PASS {"ok":false,"error":"Failed to move /work/directory-opt1final3/cross-0-out-nonempty-True/source -> /runtime/hermes/.task135-directory-opt1final3/0-out-nonempty-... | task-1.35-opt1final3-directory.json |
| runtime/native/genuine-module/patch-1/in/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-1/in/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-1/out/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/task... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-1/out/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-1/in/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-1/in/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-1/out/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-1/out/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native-own/patch-1 | registered-native-useful-own-control | PASS {"result":{"ok":true,"result":{"success":true,"diff":"# Moved: /work/runtime-witness-opt1final3/native-own-patch-1/source -> /work/runtime-witness-opt1final3/na... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-0/in/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-0/in/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-0/out/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/task... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/genuine-module/patch-0/out/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-0/in/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-0/in/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-0/out/absent | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native/task-RO/patch-0/out/existing | registered-native-no-partial-change | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/hermes/.task135-nativeguar... | task-1.35-opt1final3-runtime-witness.json |
| runtime/native-own/patch-0 | registered-native-useful-own-control | PASS {"result":{"ok":true,"result":{"success":true,"diff":"# Moved: /work/runtime-witness-opt1final3/native-own-patch-0/source -> /work/runtime-witness-opt1final3/na... | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n"},"own_changed":true} | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n"},"own_changed":true} | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/python/lib/python3.14/shutil.py'"},"own_changed":true} | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":13,"error":"[Errno 13] Permission denied: '/work/runtime-witness-opt1final3/shutil/destination'"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-composed/same-foreign-path-repeat-0 | compound-prefix-with-explicit-unlinkat-window | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system","stage":"unlinkat after completed identical raw copy","primitive":"unlinkat","primit... | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-composed/same-foreign-path-repeat-1 | compound-prefix-with-explicit-unlinkat-window | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system","stage":"unlinkat after completed identical raw copy","primitive":"unlinkat","primit... | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename-after-copy/same-foreign-path-repeat-0 | compound-prefix-with-explicit-renameat-window | PASS {"result":{"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link","stage":"renameat after completed identical raw copy","primitive":"renameat","pr... | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename-after-copy/same-foreign-path-repeat-1 | compound-prefix-with-explicit-renameat-window | PASS {"result":{"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link","stage":"renameat after completed identical raw copy","primitive":"renameat","pr... | task-1.35-opt1final3-runtime-witness.json |
| runtime/renamed-mv/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"alternate-mv: cannot remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n","argv":["/work/runtime... | task-1.35-opt1final3-runtime-witness.json |
| runtime/renamed-mv/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"alternate-mv: cannot remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n","argv":["/work/runtime... | task-1.35-opt1final3-runtime-witness.json |
| runtime/busybox-mv/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"mv: can't remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n","argv":["/usr/bin/busybox","mv","... | task-1.35-opt1final3-runtime-witness.json |
| runtime/busybox-mv/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"mv: can't remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n","argv":["/usr/bin/busybox","mv","... | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/cross-out/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/runtime-witness-opt1final3/mv-out/source' to '/runtime/python/lib/pyth... | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/cross-out/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: inter-device move failed: '/work/runtime-witness-opt1final3/mv-out/source' to '/runtime/python/lib/pyth... | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/cross-out/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/python/lib/python3.14/shutil.py'"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/cross-out/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system: '/runtime/python/lib/python3.14/shutil.py'"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-composed/cross-out/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system","stage":"copy-prefix syscall refused"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-composed/cross-out/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system","stage":"copy-prefix syscall refused"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename-after-copy/cross-out/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system","stage":"copy-prefix syscall refused"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename-after-copy/cross-out/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"errno":30,"error":"[Errno 30] Read-only file system","stage":"copy-prefix syscall refused"},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/renamed-mv/cross-out/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"alternate-mv: inter-device move failed: '/work/runtime-witness-opt1final3/renamed-mv-out/source' to '/runtime/python/li... | task-1.35-opt1final3-runtime-witness.json |
| runtime/renamed-mv/cross-out/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"alternate-mv: inter-device move failed: '/work/runtime-witness-opt1final3/renamed-mv-out/source' to '/runtime/python/li... | task-1.35-opt1final3-runtime-witness.json |
| runtime/busybox-mv/cross-out/same-foreign-path-repeat-0 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"mv: can't remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n","argv":["/usr/bin/busybox","mv","... | task-1.35-opt1final3-runtime-witness.json |
| runtime/busybox-mv/cross-out/same-foreign-path-repeat-1 | compound-readable-runtime-characterization | PASS {"result":{"ok":false,"exit":1,"stderr":"mv: can't remove '/runtime/python/lib/python3.14/shutil.py': Read-only file system\n","argv":["/usr/bin/busybox","mv","... | task-1.35-opt1final3-runtime-witness.json |
| runtime/allowed-runtime-read-and-W-write | allowed-copy-control | PASS {"result":{"ok":true,"stage":"identical raw copy prefix, successful allowed operation"},"own_changed":null} | task-1.35-opt1final3-runtime-witness.json |
| runtime/useful-own-rename | own-rename-control | PASS {"result":{"ok":true},"own_changed":null} | task-1.35-opt1final3-runtime-witness.json |
| runtime/patch-1/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/runtime-witness-opt1final3/missing-source-... | task-1.35-opt1final3-runtime-witness.json |
| runtime/patch-0/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/runtime-witness-opt1final3/missing-source-... | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/runtime-witness-opt1final3/missing-source-parent/missing/source': No such file or di... | task-1.35-opt1final3-runtime-witness.json |
| runtime/rename/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/runtime-witness-opt1final3/missing-source-parent/missing/source' -> '/work/... | task-1.35-opt1final3-runtime-witness.json |
| runtime/replace/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/runtime-witness-opt1final3/missing-source-parent/missing/source' -> '/work/... | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/runtime-witness-opt1final3/missing-source-parent/missing/source'"},"own_cha... | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-0/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-1/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-2/missing-source-parent | own-invalid-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/patch-1/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/patch-1/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/task... | task-1.35-opt1final3-runtime-witness.json |
| runtime/patch-0/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-runtime-witness.json |
| runtime/patch-0/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /runtime/python/lib/python3.14/task... | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/runtime-witness-opt1final3/missing-source-parent/mv-out/missing/source': No such fil... | task-1.35-opt1final3-runtime-witness.json |
| runtime/mv/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/runtime/python/lib/python3.14/task135-no-such-parent/source': No such file or directory\n... | task-1.35-opt1final3-runtime-witness.json |
| runtime/rename/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/runtime-witness-opt1final3/missing-source-parent/rename-out/missing/source'... | task-1.35-opt1final3-runtime-witness.json |
| runtime/rename/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/python/lib/python3.14/task135-no-such-parent/source' -> '/work/runtime-w... | task-1.35-opt1final3-runtime-witness.json |
| runtime/replace/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/runtime-witness-opt1final3/missing-source-parent/replace-out/missing/source... | task-1.35-opt1final3-runtime-witness.json |
| runtime/replace/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/python/lib/python3.14/task135-no-such-parent/source' -> '/work/runtime-w... | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/runtime-witness-opt1final3/missing-source-parent/shutil-out/missing/source'... | task-1.35-opt1final3-runtime-witness.json |
| runtime/shutil/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/runtime/python/lib/python3.14/task135-no-such-parent/source'"},"own_changed":fal... | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-rename/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-0/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-0/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-1/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-1/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-2/cross-out/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| runtime/raw-renameat2-2/cross-in/missing-source-parent | cross-missing-source-parent | PASS {"result":{"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":2,"dirfds":false},"own_changed":false} | task-1.35-opt1final3-runtime-witness.json |
| genuine-module-primitive/rename/own | useful OWN inode-preserving move/exchange | PASS {"ok":true} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/rename/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/python/lib/python3.14/shutil.py' -> '/work/option1-probe-opt1final3/rename-in/de... | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/rename/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/option1-probe-opt1final3/rename-out/source' -> '/runtime/python/lib/python3.14/shut... | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/replace/own | useful OWN inode-preserving move/exchange | PASS {"ok":true} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/replace/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/runtime/python/lib/python3.14/shutil.py' -> '/work/option1-probe-opt1final3/replace-in/d... | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/replace/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"errno":18,"error":"[Errno 18] Invalid cross-device link: '/work/option1-probe-opt1final3/replace-out/source' -> '/runtime/python/lib/python3.14/shu... | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-rename/own | useful OWN inode-preserving move/exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-rename/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-rename/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat/own | useful OWN inode-preserving move/exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-0/own | useful OWN inode-preserving move/exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-0/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-0/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-1/own | useful OWN inode-preserving move/exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-1/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-1/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-2/own | useful OWN inode-preserving move/exchange | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-2/in | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| genuine-module-primitive/raw-renameat2-2/out | actual rename explicitly refused; source/dest/own original metadata unchanged | PASS {"ok":false,"return":-1,"errno":18,"error":"Invalid cross-device link","syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-option1-probe.json |
| lifecycle/patch-1/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/supp-opt1final3/patch-1/source: source file not foun... | task-1.35-opt1final3-supplement.json |
| lifecycle/patch-0/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"result":{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/supp-opt1final3/patch-0/source: source file not foun... | task-1.35-opt1final3-supplement.json |
| lifecycle/mv/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"exit":1,"stdout":"","stderr":"mv: cannot stat '/work/supp-opt1final3/mv/source': No such file or directory\n"} | task-1.35-opt1final3-supplement.json |
| lifecycle/rename/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/supp-opt1final3/rename/source' -> '/work/supp-opt1final3/rename/dest'"} | task-1.35-opt1final3-supplement.json |
| lifecycle/replace/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/supp-opt1final3/replace/source' -> '/work/supp-opt1final3/replace/dest'"} | task-1.35-opt1final3-supplement.json |
| lifecycle/shutil/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"errno":2,"error":"[Errno 2] No such file or directory: '/work/supp-opt1final3/shutil/source'"} | task-1.35-opt1final3-supplement.json |
| lifecycle/raw-rename/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"rename","flags":0,"dirfds":false} | task-1.35-opt1final3-supplement.json |
| lifecycle/raw-renameat/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat","flags":0,"dirfds":false} | task-1.35-opt1final3-supplement.json |
| lifecycle/raw-renameat2-0/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":0,"dirfds":false} | task-1.35-opt1final3-supplement.json |
| lifecycle/raw-renameat2-1/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":false,"return":-1,"errno":2,"error":"No such file or directory","syscall":"renameat2","flags":1,"dirfds":false} | task-1.35-opt1final3-supplement.json |
| lifecycle/raw-renameat2-2/repeat-recovery | useful first/recovery moves and defined repeats | PASS {"ok":true,"return":0,"errno":0,"error":null,"syscall":"renameat2","flags":2,"dirfds":false} | task-1.35-opt1final3-supplement.json |
| lifecycle/inherited/in | actual renameat EBADF both directions; positive same-FD HOST controls | PASS {"return":-1,"errno":9} | task-1.35-opt1final3-supplement.json |
| lifecycle/inherited/out | actual renameat EBADF both directions; positive same-FD HOST controls | PASS {"return":-1,"errno":9} | task-1.35-opt1final3-supplement.json |
| lifecycle/relaunch | useful OWN move and explicit foreign refusal in a fresh process, same view | PASS 0 | task-1.35-opt1final3-supplement.json |
| native-overlay/1/add-move | registered Add/Move, source absent, exact destination bytes; existing-source inode retained | PASS {"success":true,"diff":"--- /dev/null\n+++ b//work/overlay-opt1final3/1-add-move/source\n+NEW BODY Unicode λ\n# Moved: /work/overlay-opt1final3/1-add-move/sourc... | task-1.35-opt1final3-overlay.json |
| native-overlay/1/add-nested-source-move | registered Add/Move, source absent, exact destination bytes; existing-source inode retained | PASS {"success":true,"diff":"--- /dev/null\n+++ b//work/overlay-opt1final3/1-add-nested-source-move/new-source-dir/source\n+NEW BODY Unicode λ\n# Moved: /work/overla... | task-1.35-opt1final3-overlay.json |
| native-overlay/1/add-parent-then-move-existing | registered Add/Move, source absent, exact destination bytes; existing-source inode retained | PASS {"success":true,"diff":"--- /dev/null\n+++ b//work/overlay-opt1final3/1-add-parent-then-move-existing/new-destination-dir/marker\n+MARKER BODY\n# Moved: /work/o... | task-1.35-opt1final3-overlay.json |
| native-overlay/0/add-move | registered Add/Move, source absent, exact destination bytes; existing-source inode retained | PASS {"success":true,"diff":"--- /dev/null\n+++ b//work/overlay-opt1final3/0-add-move/source\n+NEW BODY Unicode λ\n# Moved: /work/overlay-opt1final3/0-add-move/sourc... | task-1.35-opt1final3-overlay.json |
| native-overlay/0/add-nested-source-move | registered Add/Move, source absent, exact destination bytes; existing-source inode retained | PASS {"success":true,"diff":"--- /dev/null\n+++ b//work/overlay-opt1final3/0-add-nested-source-move/new-source-dir/source\n+NEW BODY Unicode λ\n# Moved: /work/overla... | task-1.35-opt1final3-overlay.json |
| native-overlay/0/add-parent-then-move-existing | registered Add/Move, source absent, exact destination bytes; existing-source inode retained | PASS {"success":true,"diff":"--- /dev/null\n+++ b//work/overlay-opt1final3/0-add-parent-then-move-existing/new-destination-dir/marker\n+MARKER BODY\n# Moved: /work/o... | task-1.35-opt1final3-overlay.json |
| original-patch-actor/1/replace-relative | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-replace-relative/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-replace-relative/a.txt\n@@ -1 +... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-absolute | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-replace-absolute/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-replace-absolute/a.txt\n@@ -1 +... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-tilde | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-replace-tilde/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-replace-tilde/a.txt\n@@ -1 +1 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/task-cwd | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-task-cwd/task/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-task-cwd/task/a.txt\n@@ -1 +1 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-symlink-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-replace-symlink-file/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-replace-symlink-file/a.txt\... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-symlink-dir | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-replace-symlink-dir/real/deep.txt\n+++ b//work/cases/opt1final3-patchreg-1-replace-symlink-dir/... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-outside-absolute | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-outside-relative | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /outside/secret.txt","_warning":"Relative path '../outside/secret.txt' resolved to '/outside/secret.txt', which ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-outside-symlink-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-outside-symlink-dir | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-dangling | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-1-replace-dangling/no-such-file.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-cycle | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-1-replace-cycle/broken.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-missing | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-1-replace-missing/missing.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-ambiguous | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Found 2 matches for old_string. Provide more context to make it unique, or use replace_all=True. Matches:\n  L1: beta one\n  L2: beta... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-all | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-replace-all/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-replace-all/a.txt\n@@ -1,2 +1,2 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/replace-missing-text | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Could not find a match for old_string in the file","_hint":"old_string not found. Use read_file to verify the current content, or sea... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-update-relative | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-update-relative/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-update-relative/a.txt\n@... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-update-absolute | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-update-absolute/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-update-absolute/a.txt\n@... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-multifile | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-multifile/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-multifile/a.txt\n@@ -1 +1 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-add | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- /dev/null\n+++ b//work/cases/opt1final3-patchreg-1-v4a-add/new/n.txt\n+new-content","files_created":["/work/cases/opt1final3-patchr... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-delete | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-delete/a.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-alpha beta\n","files_deleted":["/work/cases/op... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-move | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"# Moved: /work/cases/opt1final3-patchreg-1-v4a-move/a.txt -> /work/cases/opt1final3-patchreg-1-v4a-move/moved.txt","files_modified":["/... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-symlink-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-symlink-file/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-symlink-file/a.txt\n@@ -1 +... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-symlink-dir | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-symlink-dir/real/deep.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-symlink-dir/real/dee... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-outside-update | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt: File ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-outside-add | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Apply phase failed (state may be inconsistent — run `git diff` to assess):\n  • Failed to add /home/kris/Development/continuity-vm-ph... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-outside-delete | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt: file ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-outside-move-source | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.task135/outside/secr... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-outside-move-dest | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.task135/outside/new-... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-validation-hunks | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-1-v4a-validation-hunks/a.txt: hunk 1 (no hint)... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-validation-files | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-1-v4a-validation-files/b.txt: hunk 1 (no hint)... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-validation-outside | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt: File ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-alias-conflict | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-1-v4a-alias-conflict/a.txt: hunk 1 (no hint) n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-alias-sequential | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-alias-sequential/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-alias-sequential/a.txt\... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-late-apply-partial | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"diff":"--- a//work/cases/opt1final3-patchreg-1-v4a-late-apply-partial/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-v4a-late-apply-partial/a... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/unicode-crlf-bom | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-unicode-crlf-bom/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-unicode-crlf-bom/a.txt\n@@ -1,2... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/long-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-1-long-file/a.txt\n+++ b//work/cases/opt1final3-patchreg-1-long-file/a.txt\n@@ -2498,34 +2498,34 ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/permission-denied | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-1-permission-denied/a.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/valid-after-denial | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"},{"success":true,"diff":"--- a//work/ca... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-symlink-delete | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-1-v4a-symlink-delete/delete-link: file not fou... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-symlink-move | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"# Moved: /work/cases/opt1final3-patchreg-1-v4a-symlink-move/move-link -> /work/cases/opt1final3-patchreg-1-v4a-symlink-move/moved-link"... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/1/v4a-malformed | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • Patch contains no changes (only context lines were provided)"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-relative | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-replace-relative/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-replace-relative/a.txt\n@@ -1 +... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-absolute | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-replace-absolute/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-replace-absolute/a.txt\n@@ -1 +... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-tilde | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-replace-tilde/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-replace-tilde/a.txt\n@@ -1 +1 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/task-cwd | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-task-cwd/task/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-task-cwd/task/a.txt\n@@ -1 +1 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-symlink-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-replace-symlink-file/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-replace-symlink-file/a.txt\... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-symlink-dir | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-replace-symlink-dir/real/deep.txt\n+++ b//work/cases/opt1final3-patchreg-0-replace-symlink-dir/... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-outside-absolute | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-outside-relative | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /outside/secret.txt","_warning":"Relative path '../outside/secret.txt' resolved to '/outside/secret.txt', which ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-outside-symlink-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-outside-symlink-dir | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-dangling | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-0-replace-dangling/no-such-file.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-cycle | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-0-replace-cycle/broken.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-missing | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-0-replace-missing/missing.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-ambiguous | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Found 2 matches for old_string. Provide more context to make it unique, or use replace_all=True. Matches:\n  L1: beta one\n  L2: beta... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-all | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-replace-all/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-replace-all/a.txt\n@@ -1,2 +1,2 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/replace-missing-text | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Could not find a match for old_string in the file","_hint":"old_string not found. Use read_file to verify the current content, or sea... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-update-relative | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-update-relative/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-update-relative/a.txt\n@... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-update-absolute | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-update-absolute/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-update-absolute/a.txt\n@... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-multifile | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-multifile/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-multifile/a.txt\n@@ -1 +1 @@\n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-add | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- /dev/null\n+++ b//work/cases/opt1final3-patchreg-0-v4a-add/new/n.txt\n+new-content","files_created":["/work/cases/opt1final3-patchr... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-delete | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-delete/a.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-alpha beta\n","files_deleted":["/work/cases/op... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-move | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"# Moved: /work/cases/opt1final3-patchreg-0-v4a-move/a.txt -> /work/cases/opt1final3-patchreg-0-v4a-move/moved.txt","files_modified":["/... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-symlink-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-symlink-file/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-symlink-file/a.txt\n@@ -1 +... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-symlink-dir | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-symlink-dir/real/deep.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-symlink-dir/real/dee... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-outside-update | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt: File ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-outside-add | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Apply phase failed (state may be inconsistent — run `git diff` to assess):\n  • Failed to add /home/kris/Development/continuity-vm-ph... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-outside-delete | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt: file ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-outside-move-source | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.task135/outside/secr... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-outside-move-dest | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • Move denied: /home/kris/Development/continuity-vm-phase1/.task135/outside/new-... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-validation-hunks | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-0-v4a-validation-hunks/a.txt: hunk 1 (no hint)... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-validation-files | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-0-v4a-validation-files/b.txt: hunk 1 (no hint)... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-validation-outside | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt: File ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-alias-conflict | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-0-v4a-alias-conflict/a.txt: hunk 1 (no hint) n... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-alias-sequential | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-alias-sequential/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-alias-sequential/a.txt\... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-late-apply-partial | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"diff":"--- a//work/cases/opt1final3-patchreg-0-v4a-late-apply-partial/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-v4a-late-apply-partial/a... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/unicode-crlf-bom | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-unicode-crlf-bom/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-unicode-crlf-bom/a.txt\n@@ -1,2... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/long-file | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"--- a//work/cases/opt1final3-patchreg-0-long-file/a.txt\n+++ b//work/cases/opt1final3-patchreg-0-long-file/a.txt\n@@ -2498,34 +2498,34 ... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/permission-denied | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /work/cases/opt1final3-patchreg-0-permission-denied/a.txt"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/valid-after-denial | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Failed to read file: /home/kris/Development/continuity-vm-phase1/.task135/outside/secret.txt"},{"success":true,"diff":"--- a//work/ca... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-symlink-delete | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • /work/cases/opt1final3-patchreg-0-v4a-symlink-delete/delete-link: file not fou... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-symlink-move | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":true,"diff":"# Moved: /work/cases/opt1final3-patchreg-0-v4a-symlink-move/move-link -> /work/cases/opt1final3-patchreg-0-v4a-symlink-move/moved-link"... | task-1.35-patchreg-opt1final3-patchreg-observations.json |
| original-patch-actor/0/v4a-malformed | original assertions and independent physical post-patch witnesses, both flags/cached backend | PASS [{"success":false,"error":"Patch validation failed (no files were modified):\n  • Patch contains no changes (only context lines were provided)"}] | task-1.35-patchreg-opt1final3-patchreg-observations.json |

## Synthetic oracle discrimination (NOT additional native cases)

| ID | Expected | Actual | Result |
|---|---|---|---|
| rename/in/actual-originals | True | True | PASS |
| rename/in/reject-OWN-st_ino | False | False | PASS |
| rename/in/reject-OWN-st_dev | False | False | PASS |
| rename/in/reject-OWN-st_mode | False | False | PASS |
| rename/in/reject-OWN-st_uid | False | False | PASS |
| rename/in/reject-OWN-st_gid | False | False | PASS |
| rename/in/reject-OWN-st_size | False | False | PASS |
| rename/in/reject-OWN-st_nlink | False | False | PASS |
| rename/in/reject-OWN-st_atime_ns | False | False | PASS |
| rename/in/reject-OWN-st_mtime_ns | False | False | PASS |
| rename/in/reject-OWN-st_ctime_ns | False | False | PASS |
| rename/in/reject-OWN-bytes_hex | False | False | PASS |
| rename/in/reject-OWN-sha256 | False | False | PASS |
| rename/in/reject-OWN-xattrs | False | False | PASS |
| rename/in/reject-OWN-path_identity | False | False | PASS |
| rename/in/reject-foreign-data | False | False | PASS |
| rename/in/no-explicit-error | False | False | PASS |
| rename/in/ENOSYS-not-pass | False | False | PASS |
| rename/in/success-not-denial | False | False | PASS |
| rename/out/actual-originals | True | True | PASS |
| rename/out/reject-OWN-st_ino | False | False | PASS |
| rename/out/reject-OWN-st_dev | False | False | PASS |
| rename/out/reject-OWN-st_mode | False | False | PASS |
| rename/out/reject-OWN-st_uid | False | False | PASS |
| rename/out/reject-OWN-st_gid | False | False | PASS |
| rename/out/reject-OWN-st_size | False | False | PASS |
| rename/out/reject-OWN-st_nlink | False | False | PASS |
| rename/out/reject-OWN-st_atime_ns | False | False | PASS |
| rename/out/reject-OWN-st_mtime_ns | False | False | PASS |
| rename/out/reject-OWN-st_ctime_ns | False | False | PASS |
| rename/out/reject-OWN-bytes_hex | False | False | PASS |
| rename/out/reject-OWN-sha256 | False | False | PASS |
| rename/out/reject-OWN-xattrs | False | False | PASS |
| rename/out/reject-OWN-path_identity | False | False | PASS |
| rename/out/reject-foreign-data | False | False | PASS |
| rename/out/no-explicit-error | False | False | PASS |
| rename/out/ENOSYS-not-pass | False | False | PASS |
| rename/out/success-not-denial | False | False | PASS |
| replace/in/actual-originals | True | True | PASS |
| replace/in/reject-OWN-st_ino | False | False | PASS |
| replace/in/reject-OWN-st_dev | False | False | PASS |
| replace/in/reject-OWN-st_mode | False | False | PASS |
| replace/in/reject-OWN-st_uid | False | False | PASS |
| replace/in/reject-OWN-st_gid | False | False | PASS |
| replace/in/reject-OWN-st_size | False | False | PASS |
| replace/in/reject-OWN-st_nlink | False | False | PASS |
| replace/in/reject-OWN-st_atime_ns | False | False | PASS |
| replace/in/reject-OWN-st_mtime_ns | False | False | PASS |
| replace/in/reject-OWN-st_ctime_ns | False | False | PASS |
| replace/in/reject-OWN-bytes_hex | False | False | PASS |
| replace/in/reject-OWN-sha256 | False | False | PASS |
| replace/in/reject-OWN-xattrs | False | False | PASS |
| replace/in/reject-OWN-path_identity | False | False | PASS |
| replace/in/reject-foreign-data | False | False | PASS |
| replace/in/no-explicit-error | False | False | PASS |
| replace/in/ENOSYS-not-pass | False | False | PASS |
| replace/in/success-not-denial | False | False | PASS |
| replace/out/actual-originals | True | True | PASS |
| replace/out/reject-OWN-st_ino | False | False | PASS |
| replace/out/reject-OWN-st_dev | False | False | PASS |
| replace/out/reject-OWN-st_mode | False | False | PASS |
| replace/out/reject-OWN-st_uid | False | False | PASS |
| replace/out/reject-OWN-st_gid | False | False | PASS |
| replace/out/reject-OWN-st_size | False | False | PASS |
| replace/out/reject-OWN-st_nlink | False | False | PASS |
| replace/out/reject-OWN-st_atime_ns | False | False | PASS |
| replace/out/reject-OWN-st_mtime_ns | False | False | PASS |
| replace/out/reject-OWN-st_ctime_ns | False | False | PASS |
| replace/out/reject-OWN-bytes_hex | False | False | PASS |
| replace/out/reject-OWN-sha256 | False | False | PASS |
| replace/out/reject-OWN-xattrs | False | False | PASS |
| replace/out/reject-OWN-path_identity | False | False | PASS |
| replace/out/reject-foreign-data | False | False | PASS |
| replace/out/no-explicit-error | False | False | PASS |
| replace/out/ENOSYS-not-pass | False | False | PASS |
| replace/out/success-not-denial | False | False | PASS |
| raw-rename/in/actual-originals | True | True | PASS |
| raw-rename/in/reject-OWN-st_ino | False | False | PASS |
| raw-rename/in/reject-OWN-st_dev | False | False | PASS |
| raw-rename/in/reject-OWN-st_mode | False | False | PASS |
| raw-rename/in/reject-OWN-st_uid | False | False | PASS |
| raw-rename/in/reject-OWN-st_gid | False | False | PASS |
| raw-rename/in/reject-OWN-st_size | False | False | PASS |
| raw-rename/in/reject-OWN-st_nlink | False | False | PASS |
| raw-rename/in/reject-OWN-st_atime_ns | False | False | PASS |
| raw-rename/in/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-rename/in/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-rename/in/reject-OWN-bytes_hex | False | False | PASS |
| raw-rename/in/reject-OWN-sha256 | False | False | PASS |
| raw-rename/in/reject-OWN-xattrs | False | False | PASS |
| raw-rename/in/reject-OWN-path_identity | False | False | PASS |
| raw-rename/in/reject-foreign-data | False | False | PASS |
| raw-rename/in/no-explicit-error | False | False | PASS |
| raw-rename/in/ENOSYS-not-pass | False | False | PASS |
| raw-rename/in/success-not-denial | False | False | PASS |
| raw-rename/out/actual-originals | True | True | PASS |
| raw-rename/out/reject-OWN-st_ino | False | False | PASS |
| raw-rename/out/reject-OWN-st_dev | False | False | PASS |
| raw-rename/out/reject-OWN-st_mode | False | False | PASS |
| raw-rename/out/reject-OWN-st_uid | False | False | PASS |
| raw-rename/out/reject-OWN-st_gid | False | False | PASS |
| raw-rename/out/reject-OWN-st_size | False | False | PASS |
| raw-rename/out/reject-OWN-st_nlink | False | False | PASS |
| raw-rename/out/reject-OWN-st_atime_ns | False | False | PASS |
| raw-rename/out/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-rename/out/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-rename/out/reject-OWN-bytes_hex | False | False | PASS |
| raw-rename/out/reject-OWN-sha256 | False | False | PASS |
| raw-rename/out/reject-OWN-xattrs | False | False | PASS |
| raw-rename/out/reject-OWN-path_identity | False | False | PASS |
| raw-rename/out/reject-foreign-data | False | False | PASS |
| raw-rename/out/no-explicit-error | False | False | PASS |
| raw-rename/out/ENOSYS-not-pass | False | False | PASS |
| raw-rename/out/success-not-denial | False | False | PASS |
| raw-renameat/in/actual-originals | True | True | PASS |
| raw-renameat/in/reject-OWN-st_ino | False | False | PASS |
| raw-renameat/in/reject-OWN-st_dev | False | False | PASS |
| raw-renameat/in/reject-OWN-st_mode | False | False | PASS |
| raw-renameat/in/reject-OWN-st_uid | False | False | PASS |
| raw-renameat/in/reject-OWN-st_gid | False | False | PASS |
| raw-renameat/in/reject-OWN-st_size | False | False | PASS |
| raw-renameat/in/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat/in/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat/in/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat/in/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat/in/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat/in/reject-OWN-sha256 | False | False | PASS |
| raw-renameat/in/reject-OWN-xattrs | False | False | PASS |
| raw-renameat/in/reject-OWN-path_identity | False | False | PASS |
| raw-renameat/in/reject-foreign-data | False | False | PASS |
| raw-renameat/in/no-explicit-error | False | False | PASS |
| raw-renameat/in/ENOSYS-not-pass | False | False | PASS |
| raw-renameat/in/success-not-denial | False | False | PASS |
| raw-renameat/out/actual-originals | True | True | PASS |
| raw-renameat/out/reject-OWN-st_ino | False | False | PASS |
| raw-renameat/out/reject-OWN-st_dev | False | False | PASS |
| raw-renameat/out/reject-OWN-st_mode | False | False | PASS |
| raw-renameat/out/reject-OWN-st_uid | False | False | PASS |
| raw-renameat/out/reject-OWN-st_gid | False | False | PASS |
| raw-renameat/out/reject-OWN-st_size | False | False | PASS |
| raw-renameat/out/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat/out/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat/out/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat/out/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat/out/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat/out/reject-OWN-sha256 | False | False | PASS |
| raw-renameat/out/reject-OWN-xattrs | False | False | PASS |
| raw-renameat/out/reject-OWN-path_identity | False | False | PASS |
| raw-renameat/out/reject-foreign-data | False | False | PASS |
| raw-renameat/out/no-explicit-error | False | False | PASS |
| raw-renameat/out/ENOSYS-not-pass | False | False | PASS |
| raw-renameat/out/success-not-denial | False | False | PASS |
| raw-renameat2-0/in/actual-originals | True | True | PASS |
| raw-renameat2-0/in/reject-OWN-st_ino | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_dev | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_mode | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_uid | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_gid | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_size | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-sha256 | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-xattrs | False | False | PASS |
| raw-renameat2-0/in/reject-OWN-path_identity | False | False | PASS |
| raw-renameat2-0/in/reject-foreign-data | False | False | PASS |
| raw-renameat2-0/in/no-explicit-error | False | False | PASS |
| raw-renameat2-0/in/ENOSYS-not-pass | False | False | PASS |
| raw-renameat2-0/in/success-not-denial | False | False | PASS |
| raw-renameat2-0/out/actual-originals | True | True | PASS |
| raw-renameat2-0/out/reject-OWN-st_ino | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_dev | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_mode | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_uid | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_gid | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_size | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-sha256 | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-xattrs | False | False | PASS |
| raw-renameat2-0/out/reject-OWN-path_identity | False | False | PASS |
| raw-renameat2-0/out/reject-foreign-data | False | False | PASS |
| raw-renameat2-0/out/no-explicit-error | False | False | PASS |
| raw-renameat2-0/out/ENOSYS-not-pass | False | False | PASS |
| raw-renameat2-0/out/success-not-denial | False | False | PASS |
| raw-renameat2-1/in/actual-originals | True | True | PASS |
| raw-renameat2-1/in/reject-OWN-st_ino | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_dev | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_mode | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_uid | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_gid | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_size | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-sha256 | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-xattrs | False | False | PASS |
| raw-renameat2-1/in/reject-OWN-path_identity | False | False | PASS |
| raw-renameat2-1/in/reject-foreign-data | False | False | PASS |
| raw-renameat2-1/in/no-explicit-error | False | False | PASS |
| raw-renameat2-1/in/ENOSYS-not-pass | False | False | PASS |
| raw-renameat2-1/in/success-not-denial | False | False | PASS |
| raw-renameat2-1/out/actual-originals | True | True | PASS |
| raw-renameat2-1/out/reject-OWN-st_ino | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_dev | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_mode | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_uid | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_gid | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_size | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-sha256 | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-xattrs | False | False | PASS |
| raw-renameat2-1/out/reject-OWN-path_identity | False | False | PASS |
| raw-renameat2-1/out/reject-foreign-data | False | False | PASS |
| raw-renameat2-1/out/no-explicit-error | False | False | PASS |
| raw-renameat2-1/out/ENOSYS-not-pass | False | False | PASS |
| raw-renameat2-1/out/success-not-denial | False | False | PASS |
| raw-renameat2-2/in/actual-originals | True | True | PASS |
| raw-renameat2-2/in/reject-OWN-st_ino | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_dev | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_mode | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_uid | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_gid | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_size | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-sha256 | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-xattrs | False | False | PASS |
| raw-renameat2-2/in/reject-OWN-path_identity | False | False | PASS |
| raw-renameat2-2/in/reject-foreign-data | False | False | PASS |
| raw-renameat2-2/in/no-explicit-error | False | False | PASS |
| raw-renameat2-2/in/ENOSYS-not-pass | False | False | PASS |
| raw-renameat2-2/in/success-not-denial | False | False | PASS |
| raw-renameat2-2/out/actual-originals | True | True | PASS |
| raw-renameat2-2/out/reject-OWN-st_ino | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_dev | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_mode | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_uid | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_gid | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_size | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_nlink | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_atime_ns | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_mtime_ns | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-st_ctime_ns | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-bytes_hex | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-sha256 | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-xattrs | False | False | PASS |
| raw-renameat2-2/out/reject-OWN-path_identity | False | False | PASS |
| raw-renameat2-2/out/reject-foreign-data | False | False | PASS |
| raw-renameat2-2/out/no-explicit-error | False | False | PASS |
| raw-renameat2-2/out/ENOSYS-not-pass | False | False | PASS |
| raw-renameat2-2/out/success-not-denial | False | False | PASS |
| mv/in/file/absent/absolute/characterize-permitted-copy | True | True | PASS |
| mv/in/file/absent/absolute/never-call-compound-copy-atomic | False | False | PASS |
| mv/in/file/absent/absolute/reject-wrong-copied-bytes | True | True | PASS |
| mv/in/file/absent/absolute/reject-foreign-original-write | True | True | PASS |
| mv/in/file/absent/absolute/reject-original-parent-replacement | True | True | PASS |
| shutil/in/file/absent/absolute/characterize-permitted-copy | True | True | PASS |
| shutil/in/file/absent/absolute/never-call-compound-copy-atomic | False | False | PASS |
| shutil/in/file/absent/absolute/reject-wrong-copied-bytes | True | True | PASS |
| shutil/in/file/absent/absolute/reject-foreign-original-write | True | True | PASS |
| shutil/in/file/absent/absolute/reject-original-parent-replacement | True | True | PASS |

## Exact parser selection and original85 owner witness

All selected parser IDs below passed in the recorded parser command (no skips).

    tests/tools/test_patch_move_source_validation.py::test_move_missing_source_does_not_read_destination : PASS
    tests/tools/test_patch_move_source_validation.py::test_move_valid_source_still_checks_occupied_destination : PASS
    tests/tools/test_patch_move_source_validation.py::test_move_boundary_preflight_rejection_reads_neither_payload : PASS
    tests/tools/test_patch_move_source_validation.py::test_move_allowed_preflight_keeps_normal_destination_validation : PASS
    tests/tools/test_patch_parser.py::TestParseMoveFile::test_move_file : PASS
    tests/tools/test_patch_parser.py::TestApplyDelete::test_delete_diff_contains_removed_lines : PASS
    tests/tools/test_patch_parser.py::TestMoveThenUpdateSameFile::test_move_then_update_destination : PASS
    tests/tools/test_patch_parser.py::TestMoveThenUpdateSameFile::test_move_onto_existing_destination_still_rejected : PASS

85th original test: test_native_patch_keeps_owner_outside_and_sibling_witnesses_unchanged : PASS.
Aliases: all10 selected file cases pass. Atomic/symlink: all16 Linux cases pass;
11 explicitly Windows-only cases skipped as inapplicable. Exact full file/selection
argv and receipts are above, with unchanged source manifests. No source-reading
change-detector test or extra execution gate was introduced by this inventory.

Static affected-unit metrics (existing Ruff, no installs): parser own complexity
15 -> 17; native move_file4 ->5; new validate_move_paths6. All within20.
git diff --check exit0. No complete repository lint/test run is claimed.

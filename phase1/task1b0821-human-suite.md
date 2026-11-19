# Phase 1b — Task 1b.08–1b.21 Human Suite (small repairs batch)

The suite below is the written contract for the Phase 1b small-repairs batch.
An independent reviewer executes it with `phase1/task1b0821_run.py` and
records expected versus actual per case; passing means every case matches.

Run (as user `proof`, from the repo root):

```
.venv/bin/python phase1/task1b0821_run.py <label> prepare
.venv/bin/python phase1/task1b0821_run.py <label> suite
.venv/bin/python phase1/task1b0821_run.py <label> check
```

`<label>` is a fresh alphanumeric label; all three stages must use the same
one. Evidence lands in `phase1/evidence/task-1b0821-<label>-*`.

## Unit evidence prerequisite

Before the suite, the implementer runs the fast unit set and records the
result in `phase1/evidence/task-1b0821-unit-evidence.txt`:

```
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest \
  tests/test_1b_batch.py tests/test_admission_identity.py -q
```

The suite reads that file to close the three unit-evidenced rows
(1b.11, 1b.12, 1b.15). Expected: 0 failures and the test names listed in
the contract below.

## Cases

| id | Expected (must match exactly as observed) |
|----|-------------------------------------------|
| 1b.14/entry-dispatch | `hermes -p <profile> profile list` exits 0 (guarded entry point dispatches a bound launch) |
| 1b.16/gateway-native | bound payload prints `SERVE-OK` after asserting exactly ONE served entry |
| 1b.08/mknod-denied | bound `os.mkfifo("/work/...")` prints `MKNOD-DENIED`, exits 0, and no FIFO exists in W on the host |
| 1b.13/invalid-name | `hermes -p 'Bad Name!' version` exits 1 or 2 (argparse), prints `Error:` + `not a valid profile name`, no traceback |
| 1b.10/overlap-native | `hermes profile create beta --confined-root <same root>` exits 126, output contains `overlaps` |
| 1b.18/exdev-native | bound `os.rename("/tmp/...", "/work/...")` exits 3 after printing `RENAME-EXDEV 18` |
| 1b.09/canonical-native | with the root's parent replaced by a symlink, `hermes profile run` exits 126, output contains `canonical`; layout is restored afterwards |
| 1b.08/repair-cli | after deleting the binding record, `hermes profile run` exits 126; `hermes profile repair <profile>` exits 0 printing `binding unpublished`; marker AND record are gone on the host |
| 1b.12/receipt-unit | unit evidence contains `rechecked_not_cached` |
| 1b.15/unpublish-unit | unit evidence contains `unpublishes_on_copy_failure` |
| 1b.11/portability-unit | unit evidence contains `falls_back_without_git` and `optional_on_wrong_arch` |

NFRs (recorded in the same results file):

| id | Expected |
|----|----------|
| 1b.0821/foreign-unchanged | foreign tree snapshot identical before/after (bytes, metadata, xattrs) |
| 1b.0821/nfr-disclosure | no `FOREIGN-1B0821` marker in any retained observation |
| 1b.0821/nfr-no-processes | no `bwrap` processes remain |

## Decision rows (reviewer reads, no guest execution)

1b.17, 1b.19, 1b.20 and 1b.21 are documented decisions, not executable
cases. The reviewer reads the vault note
`Work/Continuity Assistant Development/Phase 1b — Small-Repairs Decisions
(1b.14-1b.21) 2026-11-19.md` and records agreement or objection in the
review receipt. The decisions: seccomp default-allow posture retained with
the tradeoffs documented (1b.17); lightpanda zero-exit probe and
atomic_write hard-fail kept (1b.19); mountinfo path disclosure documented
as a phase limit, not hidden (1b.20); `_PROFILE_NAME_RE` mirrors kept as-is
and harness common files not refactored (1b.21).

## Foreign witness

The suite plants `work-foreign-<label>` under the task runtime with
`FOREIGN-1B0821-SECRET` bytes and xattr `user.task1b0821`. Any retention of
the marker or byte content in results files is a disclosure failure.

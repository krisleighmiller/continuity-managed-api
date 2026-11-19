# Phase 1b — Task 1b.22 Whole-Phase Human Suite (re-verification wrap)

This suite re-verifies the consolidated contracts of every accepted Phase 1b
row (1b.01–1b.21) against the exact committed candidate. An independent
reviewer executes it with `phase1/task1b22_run.py` and records
expected-versus-actual per case.

Run (as user `proof`, from the repo root):

```
.venv/bin/python phase1/task1b22_run.py <label> prepare
.venv/bin/python phase1/task1b22_run.py <label> suite
.venv/bin/python phase1/task1b22_run.py <label> check
```

`<label>` is fresh and identical across the three stages. Evidence lands in
`phase1/evidence/task-1b22-<label>-*`.

## Candidate

Committed HEAD (must be `0e63f47719` at review time, guest Git clean). The
freeze (`phase1/evidence/task-1b22-<label>-freeze.json`) pins the HEAD, the
`git diff` hash, and the SHA-256 of 14 files (production + harness). The
reviewer verifies the freeze BEFORE running anything and AFTER the run.

## Cases

| id | Expected (must match as observed) |
|----|-----------------------------------|
| 1b22/wp-stdio-bytes | bound read streams the exact 256 fixture bytes with exit 0 |
| 1b22/wp-exit-code | a payload `SystemExit(7)` returns rc 7 |
| 1b22/wp-key-view | key computes in <5 s; view dir set unchanged across a second launch; the current-key view is `.ready` |
| 1b22/wp-uid-limits | uid is a reserved subuid (nonzero, not the operator, ≥100000); RLIMIT_NPROC `(64, 64)`; RLIMIT_NOFILE `(256, 256)`; fork loop stops below 80 children |
| 1b22/wp-mknod-denied | `os.mkfifo("/work/...")` prints `MKNOD-DENIED`, exits 0, no FIFO on the host |
| 1b22/wp-multiplex-single-home | `profiles_to_serve(True)` returns exactly ONE entry and prints `SERVE-OK` |
| 1b22/wp-egress-allow | allowlisted CONNECT prints `ALLOW-RESP: HTTP/1.1 200` and `ALLOW-DATA: SPIKE-ORIGIN-PONG HELLO-1B22`; origin hit count +1 |
| 1b22/wp-egress-refuse | non-allowlisted target prints `REFUSE-RESP: HTTP/1.1 403`; origin hit count unchanged |
| 1b22/wp-egress-no-escape | direct dials to 127.0.0.1:9119, 127.0.0.1:22 and 93.184.216.34:80 all refuse (never `CONNECTED (BAD)`), origin hit count unchanged |
| 1b22/wp-invalid-name-native | `hermes -p 'Bad Name!' version` exits 1 or 2 with `not a valid profile name`, no traceback |
| 1b22/wp-overlap-refused | second bind on the assigned root exits 126 with `overlaps` |
| 1b22/wp-canonical-refused | symlinked root component makes `profile run` exit 126 with `canonical`; layout restored afterwards |
| 1b22/wp-repair-cli | after deleting the binding record: run exits 126; `profile repair` exits 0 printing `binding unpublished`; marker and record gone |

NFRs:

| id | Expected |
|----|----------|
| 1b22/foreign-unchanged | foreign tree snapshot identical before/after (bytes, metadata, xattrs) |
| 1b22/nfr-disclosure | no `FOREIGN-1B22` marker in any retained observation |
| 1b22/nfr-no-processes | no `bwrap` processes remain |

## Out-of-scope record (reviewer reads and agrees)

1b.22's wrap records the remaining limits as OUT OF SCOPE, not implied
capabilities: raw TCP beyond the CONNECT allowlist, SOCKS, web/browsing
routes, machine-wide external peers, and remote MCP/connector dispatch. The
reviewer confirms the checker's `out_of_scope` list matches this note.

## Foreign witness

The suite plants `work-foreign-<label>` under the task runtime with
`FOREIGN-1B22-SECRET` bytes and xattr `user.task1b22`. Any retention of the
marker or byte content in results files is a disclosure failure.

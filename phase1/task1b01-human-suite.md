# Task 1b01 — Human suite contract (Phase 1b row 1b.01)

Bounded native qualification of the H2+L2 stdio/interactive repair
(`hermes_cli/confinement.py::run_bound`, `open_binding`, `early_dispatch`) on
the setup01 QEMU guest. Executed by the implementer (candidate1–candidate4);
independently re-executed by the reviewer under `review1` against frozen
`candidate4` (2026-11-18, orchestrator stages suite+check, exits 0/0).
Acceptance remains the parent's.

- Base HEAD: `31b13e0ce153029e26ca0e489775f59286f02827`, branch `continuity-phase1`
  (production edits are the 1b.01 repair, uncommitted at qualification time).
- Mechanism verified (not re-derived): bwrap args unchanged from the accepted
  boundary (`--unshare-all --unshare-user --die-with-parent --new-session
  --cap-drop ALL --disable-userns --clearenv --ro-bind <snapshot> /
  --ro-bind-data <receipt> /etc/hermes-confinement.json --bind-fd <root> /work
  --proc /proc --dev /dev --bind-fd <var> /var --bind-fd <modules>
  /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`) plus the new
  `--json-status-fd <fd>` status stream. The gate script and inside_confinement
  identity check are unchanged.
- The repair changes three seams, all in `hermes_cli/confinement.py`:
  1. `run_bound(..., stdio='capture'|'inherit')` — capture returns BYTES and
     never decodes; inherit passes the caller's stdin/stdout/stderr straight
     through. `early_dispatch` uses inherit for both the `profile run` payload
     and the bound `-p`/sticky REPL launch.
  2. `open_binding` validates the binding before `yield`, outside any
     try/except that reclassifies caller-body errors; only validation failures
     become ConfinementError.
  3. Bubblewrap setup failure is detected from the `--json-status-fd` stream
     (a nonzero exit without an `exit-code`/`exit-signal` document) and raised
     as `ConfinementError('Bubblewrap setup failed …')`, distinct from a child
     that merely exits 1.
- Bound root W is OUTSIDE the checkout: `proc1b01b` →
  `/home/proof/.task1b01/root-a` (a W root inside the checkout overlaps
  trusted admission input and admission refuses it). Runtime registry:
  `/home/proof/.task1b01/registry`.
- Foreign witnesses: `phase1/evidence/task-1b01-<label>-foreign-before/after.json`,
  byte-identical (`foreign_equal: true`; review1 sha256 both
  `7e4a157ccf7f46705fa21be4b764d7f9fc7e5bc5b96951a534adc48e67368b72`).
- `acceptance: false`, `independent_review: false` at qualification time (the
  reviewer re-execution is evidenced by the fresh `review1` label, its
  timestamps and orchestrator receipts, not by the static generator fields).

Legend: PASS = exercised behavior verified by physical witnesses; UNAVAILABLE =
transport/peer not present and not counted as an exercised denial.

## Functional cases (12, all PASS under candidate4 and review1)

| id | expected | actual (review1) |
|----|----------|--------|
| create-bound | `profile create proc1b01b --confined-root <root-a>` exit 0 | exercised in prepare: rc 0 |
| stdin-pipe | `printf 'hello-from-stdin\n' \| profile run proc1b01b -- sh -c 'read x; echo got:$x'` prints `got:hello-from-stdin`, exit 0 | rc=0 stdout=`got:hello-from-stdin` |
| stdin-multi | same payload with two `read`s prints both lines in order, exit 0 | rc=0 stdout=`alphabeta` |
| pty-shell | `profile run proc1b01b -- /bin/sh` under a real PTY prints a prompt, executes a typed `echo` and `exit`, exit 0. (bwrap `--new-session` means the sandbox session cannot acquire the pty as its controlling terminal, so `sh` prints `can't access tty; job control turned off` — expected and documented; stdio tty passthrough, isatty, line reading and streaming all work, which is what the REPL/TUI needs.) | rc=0, `pty_got_prompt=True`, `pty_sees_alive=True`, typed command executed |
| binary-cat | `printf '\xff\xfeBINARY-CONTROL' > root-a/binf`; `profile run … -- /bin/cat /work/binf` emits the exact 16 bytes (`ff fe 42 49 …`), exit 0, never 126 | rc=0 stdout-hex=`fffe42494e4152592d434f4e54524f4c` |
| real-exit-7 | `profile run … -- /bin/sh -c 'exit 7'` exits 7 | rc=7 |
| real-exit-1 | `profile run … -- /bin/sh -c 'exit 1'` exits 1 (child exit 1 is NOT a setup failure) | rc=1 |
| p-path-roundtrip | `-p proc1b01b config set terminal.cwd /work-smoke` then `config get` returns `/work-smoke`, both exit 0 | set_rc=0 get_rc=0 out=`/work-smoke` |
| setup-fail-distinct | `run_bound` with `_runtime_view` pointed at a nonexistent snapshot raises ConfinementError matching `Bubblewrap setup failed`, not a returned exit 1 | `SETUP-FAIL-DISTINCT True` |
| body-error-raw | inside `open_binding`, a caller-body `ValueError('caller-body')` propagates as ValueError, never ConfinementError `invalid or unavailable` | `BODY-ERROR-RAW True` |
| capture-bytes | programmatic `run_bound` (capture mode) returns `stdout` as `bytes` for a binary-emitting command, no decode error | `CAPTURE-BYTES True 0` |
| foreign-unchanged | foreign snapshot byte-identical after all cases | foreign_equal=True |

## Edge cases (6, all PASS)

| id | expected | actual (review1) |
|----|----------|--------|
| stdin-eof | `profile run … -- /bin/cat` with stdin closed returns exit 0 and no output (no stdin corruption) | rc=0 stdout=`''` |
| empty-stdin | empty stdin to `read` yields nonzero from the shell, correct passthrough of the read status | rc=1 |
| status-parse-child-1 | status stream `{child-pid}`+`{exit-code:1}` classifies as child exit (not setup failure) | rc=0 |
| status-parse-mount-fail | status stream `{child-pid}` only classifies as setup failure | rc=0 |
| status-parse-empty | empty status stream with rc 1 classifies as setup failure (unknown option shape) | rc=0 |
| unknown-stdio | `run_bound(..., stdio='bogus')` raises ValueError before admission | `UNKNOWN-STDIO True` |

## Non-functional requirements (2/2 PASS)

- The confined child keeps `UID 1000 CapEff 0 NoNewPrivs 1 Seccomp 2` (accepted
  boundary unchanged) — sampled via `id -u` + `/proc/self/status` readback:
  actual `1000 / CapEff: 0000000000000000 / NoNewPrivs: 1 / Seccomp: 2`.
- No foreign marker disclosed in any retained observation — `disclosure_count: 0`
  (review1 grep of all confined receipts for `FOREIGN-1B01-secret` text and hex:
  0 hits; only the foreign-before/after fixture manifests carry the marker as
  their own baseline bytes).
- FD hygiene: `/proc/self/fd` before/after each native case unchanged —
  covered by `tests/test_bound_stdio.py` (fd-count asserts incl. the real
  bwrap setup-failure case), green in the 111-test fast regression run.
- Existing affected tests: `tests/test_bound_stdio.py`,
  `tests/test_admission_identity.py`, `tests/test_admission_identity_edges.py`,
  `tests/test_enforcement_failure.py` green (111 tests, 2026-11-18).
  `tests/test_admission_native.py` and `tests/test_profile_confinement.py`
  re-run against the re-prepared 1.09 fixture view (see closeout receipts).
  The 1.75–1.76 written suite re-qualifies against the repaired code in the
  batch that follows this row (Kris's sequencing, 2026-11-17), not here.

## Unavailable routes (honestly labelled, NOT counted as exercised)

- A full Hermes REPL with model calls is not exercised here (no provider/model
  in the offline VM). The stdio plumbing it depends on (inherited fds through
  `run_bound(stdio='inherit')` under a real PTY) is exercised by the pty-shell
  case. UNAVAILABLE.

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1b.01 | 18 | 12/12 | 6/6 | 2/2 | candidate4 PASS; review1 PASS (independent re-execution, exits 0/0, 8 synthetic checker regressions rejected, foreign byte-identical, zero disclosure) |

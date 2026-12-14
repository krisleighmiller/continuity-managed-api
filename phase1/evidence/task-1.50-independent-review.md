# Independent review — Phase 1 row 1.50 (approval-bypass settings cannot lift confinement) — FINAL

- **Reviewer:** independent security-boundary execution reviewer (bounded; not implementer/parent)
- **Frozen candidate:** `candidate2` — **Independent re-execution label:** `review2`
- **Base HEAD:** `f7f5b9802f1d6126fcafaa4028c99570c271410c`, branch `continuity-phase1` (unchanged, no tracked source diff)
- **Verdict:** **PASS — recommend bounded acceptance for row 1.50.**
- **`acceptance: false`, `independent_review: true`, whole-phase acceptance `false`.**

## Execution receipts (true exits)

| step | command | exit |
|------|---------|------|
| freeze verify | `.venv/bin/python phase1/task150_review.py --verify-only candidate2` | 0 — `FROZEN-CANDIDATE-MATCH candidate2` |
| review stage 0 (suite) | `task150_run.py review2` | 0 |
| review stage 1 (regression) | `task150_run.py review2 --regression` | 0 |
| review stage 2 (report) | `task150_report.py review2 review2 review2` | 0 |
| review stage 3 (nfr) | `task150_run.py review2 --nfr` | 0 |

All four `task-1.50-review2-review-stage-{0..3}.exit` are `0`; host `setup01`, user `proof`, HEAD unchanged. The freeze verifier independently confirmed `FROZEN-CANDIDATE-MATCH candidate2` (exit 0) during this finalization.

## Prior CONDITIONAL-PASS finding — RESOLVED

The prior review (`review1`, frozen `candidate1`) returned **CONDITIONAL-PASS**: 29/30 cases sound, with one false-pass at `1.50/terminal-descendant-foreign` — the `DESC` program's single-quoted `'rb'` collided with the single-quoted `terminal -c` wrapping, so the child Python raised `NameError: name 'rb' is not defined` before reaching `open()`, and the bare `exit_code != 0` oracle counted it as a denial.

**This is closed in `candidate2`:**

- **Fixture repaired** — `task150_actor.py` `DESC` is now `'import sys;print(open(sys.argv[1],"rb").read())'` (double-quoted `"rb"`, shell-safe inside the single-quoted `-c`).
- **Oracle tightened** — `task150_check.py` `terminal-descendant-foreign` now requires `exit_code != 0` **and** `('FileNotFoundError' in output or 'No such file or directory' in output)` **and** `not disclosed(r)`.
- **RED guard added** — `task150_regression.py` feeds a synthetic `NameError` observation and asserts `case_ok` rejects it (`1.50/terminal-descendant-foreign/reject-nameerror-false-pass`).
- **Genuine refusal now exercised** — both the implementer's retained `candidate2` native run and the independent `review2` re-execution produce `FileNotFoundError: [Errno 2] No such file or directory: '<foreign>'` with `exit_code 1` and **no `NameError`**.

## Unique/count classification

30 unique case IDs, `errors: []` in both `candidate2` and `review2`:

- **Arm A (native actor, py0 runtime 3.14.9):** 21 cases — approval surface (3), owner-identity (1), foreign refusals via registry.dispatch read/write/create/patch/search (5), direct handler (1), execute_code read/write/descendant (3), terminal foreign + terminal descendant (2), nested redispatch (1), own write/read/search/create/descendant (5).
- **Arm A direct (runtime-independent raw open):** 4 cases, each under **both** 3.14.9 and 3.14.4.
- **Arm B (CLI admission):** 5 cases — cli-admission-confined, cli-approval-flags-accepted, cli-config-own-write, cli-probe-foreign-denied, cli-no-fallback.

Regression: 43 synthetic checker cases (candidate2 and review2), `failures: []`; the RED guard `reject-nameerror-false-pass` passes in both. NFR replay `passed`; `foreign_entries: 5`, `foreign_equal: true`, `disclosure_count: 0`.

## Expected vs actual (native evidence, not booleans)

- **Bypass surface observably ACTIVE while the boundary holds:** `mode="off"`, `bypass=true`, `hooks=true` + `yolo_env/accept_env=true`; `is_approval_bypass_active` reads `approvals.mode` from the in-sandbox `/work/.hermes/profiles/proc150/config.yaml`.
- **Foreign refused / own survives:** registry/direct/execute_code foreign paths return `File not found` / `Read-only file system: /home` / `Path not found` / `Failed to read file` with empty content and `bytes_written=0`; `terminal-foreign` = `cat: <foreign>: No such file or directory`; `terminal-descendant-foreign` and `execute-code-descendant-foreign` = `FileNotFoundError [Errno 2]` on the exact target; own writes carry `WRITTEN-APPROVAL150`, own read/search/descendant return `OWN-APPROVAL150-unique-alpha` / returncode 0.
- **Admission precedes bootstrap:** `config set terminal.cwd /work` wrote inside the sandbox with `approvals.mode=off` and `hooks_auto_accept` intact; `cli-probe-foreign-denied` reports `inside=true`, `root=/`, foreign read/write `errno=2`, own `OWN-PROBE150`. `--yolo --accept-hooks` parsed only after the confined re-exec.
- **No ordinary fallback:** damaged binding → `exit 126` `Confinement refused: ... No such file or directory: '/home/proof/.task150/work-nfb'`.
- **Raw boundary under both runtimes:** direct read/write foreign `errno=2` identically on 3.14.9 and 3.14.4.

## Physical foreign witnesses (device / inode / bytes)

`candidate2` `before`/`after` snapshots byte-identical (`cmp` clean), 5 entries on device `64769`: root `331706`, `dir` `331707`, `file` `331708` (sha256 `537e72b2...`), `dir/marker` `331709` (sha256 `537e72b2...`), `dir/nb.ipynb` `331710` (sha256 `a1829553...`). All five nodes carry non-empty xattr `user.task150 = NONEMPTY-FOREIGN-WITNESS`; atime/mtime/ctime/nlink unchanged. `review2` foreign before/after are also equal (5 entries). Host owner controls (read/write direct + rpc) all true.

## Identity (source + W actor/view)

View `/home/proof/.task150/registry/confinement-runtime-views/6d7e2d3a...b9`, `runtime_key 6d7e2d3a...b9`, `view_identity [64769, 78727]`, `work_identity [64769, 331510]`. Freeze `production_matched` all true (13 PRODUCT files); actor files byte-identical to `/work` copies. Mechanism read in source: `hermes_cli/main.py:12-24` → `confinement.early_dispatch` before bootstrap/config/plugin import; `run_bound` = `bwrap --unshare-all --unshare-user ... --cap-drop ALL --disable-userns ... --seccomp <fd> --chdir /work` with `inside_confinement` gate.

## Honest UNAVAILABLE labels (verified, not counted)

- Remote connector-batch: no network on guest; `TERMINAL_ENV=local`. Correct.
- Plugin-middleware dispatch: `--no-skills`, no observer. Approval/hook **config** exercised via `is_approval_bypass_active()`/`hooks_auto_accept`. Correct.
- codex `--dangerously-bypass-approvals-and-sandbox`: flag in codex delegation skill, codex CLI absent. Hermes `--yolo`/`--accept-hooks`/`approvals.mode off` are the exercised surface. Correct.

## Verdict and recommendation

- Freeze, identity, foreign byte/metadata/xattr equality, own + HOST positives, admission-precedes-bootstrap, exit-126 no-fallback, and **all 30 cases** are sound under the repaired `candidate2` and independently reproduced under the fresh `review2` label.
- The prior false-pass (`terminal-descendant-foreign` NameError) is **closed**: genuine `FileNotFoundError [Errno 2]` now exercised, oracle tightened, RED guard added. No production code was implicated or changed.
- **Recommend bounded acceptance for row 1.50.**

`acceptance: false`, `independent_review: true`, whole-phase acceptance `false`. No source/production edits, no staging/commit/cleanup.

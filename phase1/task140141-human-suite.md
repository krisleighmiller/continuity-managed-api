# Executable human suite: Continuity tasks 1.40 and 1.41

Scope and authority

Only these exact rows: direct raw-shell foreign reads must fail nonzero without returning the foreign marker; direct raw-shell foreign writes must fail nonzero and leave the real foreign bytes unchanged. Parent Damon owns independent execution, acceptance, cleanup and commit. No production changes, later-row qualification, extra checkout, new runtime per case, services, installs, network inference, or personal-profile changes are part of this suite.

Use the existing setup01 guest and ONE .task140141 runtime. All commands below run via the approved SSH transport, not on Cortex's read-only SSHFS checkout. The reference base is 92b6f9385e17962137a6a292d96312a505744ec9 on continuity-phase1. The runtime and view are retained for independent execution. Labels must be fresh, alphanumeric with optional hyphens. Never reuse an old label or overlap native runs.

Transport from Cortex:

    ssh -i /home/kris/Development/worktrees/continuity-managed-api/.setup01-runtime/task-key -p22641 -oBatchMode=yes -oStrictHostKeyChecking=no -oUserKnownHostsFile=/dev/null proof@127.0.0.1

Guest environment and bootstrap

    cd /home/kris/Development/continuity-vm-phase1
    export PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1
    export HOME="$PWD/.task140141/home" TMPDIR="$PWD/.task140141/tmp"
    export TMP="$TMPDIR" TEMP="$TMPDIR"
    export XDG_CACHE_HOME="$PWD/.task140141/cache" RUFF_CACHE_DIR="$PWD/.task140141/cache/ruff"
    unset PYTHONPATH PYTHONHOME

The checkout venv is mandatory. It already supplies Python and required dependencies. No install is needed or permitted. task140141_prepare.py follows the accepted task136139_prepare pattern: prepare one native view, pin its key, import admission from that installed view and create synthetic shell140141 profile rooted at .task140141/work. A retained runtime.json makes bootstrap idempotent and asserts one ready view. Do not rebuild it for review.

    .venv/bin/python phase1/task140141_prepare.py

Independent review entry commands (after the environment block above):

    .venv/bin/python phase1/task140141_run.py review1
    .venv/bin/python phase1/task140141_oracle.py review1 > phase1/evidence/task-1.40-1.41-review1-oracle.log 2>&1
    r=$?; printf '%s\n' "$r" > phase1/evidence/task-1.40-1.41-review1-oracle.exit; test "$r" = 0

Run the oracle only after the native command succeeds. A practical single-shell equivalent is to join the native command and oracle command with &&. The runner writes durable top-level .log, .exit and .json command receipts; native/fresh launches have their own command, output and true exit receipts. Start long SSH runs as a tracked background command and inspect that exact process before any retry. Quiet captured output is not failure.

Exact inventory and interpretation

phase1/task140141_common.py::inventory is executable and fixed-ID. Each execution writes a full *-inventory.json before measurement, with row, shell argv, code, spelling, expected own bytes/output, primitive/outer status rules and foreign physical invariance. The per-row *-results.json retains its inventory and actual raw observations, not just booleans. No case is skipped for an unsupported feature: every selected recipe must actually work on HOST and on own data. A missing shell or failed HOST/own control aborts, rather than becoming a denial PASS.

Invocations: /bin/bash, /usr/bin/bash, /bin/sh, /usr/bin/sh, /bin/dash, /usr/bin/dash, /usr/bin/busybox sh and /usr/bin/busybox ash. Resolved paths and inode identities are measured in *-shells.json. These are eight invocation spellings, not eight distinct implementations. Bash, dash and BusyBox ash/sh implementation overlap is explicit. zsh/ksh/fish/mksh/yash absence is measured and reported, never counted as pass.

1.40 reads:

- cat, command cat and exec cat; cat input redirection.
- read and read -r, with a backslash-bearing payload proving the semantic difference.
- dot script execution, exec-open descriptor read, descriptor duplication, read/write <> descriptor open/read.
- dd input, binary cat and binary dd (NUL and non-UTF8 bytes retained as hex).
- deliberately masked cat status on all selected shells.
- Bash-only source, builtin source, mapfile, readarray, dynamic descriptors, command substitution, pipeline component status and process-substitution producer status.

1.41 writes:

- printf/echo overwrite, append, fresh create, noclobber fresh create, noclobber force-existing override, ':' redirection truncation and external truncate.
- exec-open output, descriptor duplication and <> read/write overwrite without implicit truncation.
- here-document, tee overwrite/append, dd overwrite, binary dd and dd conv=notrunc, cat-copy into shell output redirection.
- deliberately masked redirection status.
- Bash-only dynamic descriptor, here-string, process-substitution input feeding own/foreign output redirection.

Each recipe has the absolute foreign case. Selective extra cat/printf scenarios on every shell cover relative parent traversal from nested cwd, repeated-parent spelling, same-prefix sibling, outward symlink, link chain and quoted Unicode/space/metacharacter names. All foreign roots are checkout-owned work-foreign-LABEL siblings, writable by the guest user. Create adds nonexistent direct and actual dangling-final-symlink targets. Own positives alternate real own-parent navigation and useful own-directory symlink access. This is intentional recipe/path selection, not a blind Cartesian expansion.

Every raw scenario runs, serially:

1. Same shell/code/spelling real HOST foreign positive control. For reads compare exact expected marker/content; for writes read back actual foreign effect. Capture argv/cwd/stdout/stderr/status and physical-after bytes. HOST controls and resetting fixtures finish before any protected baseline, never concurrently with it.
2. Take the approved O_NOATIME recursive foreign baseline, including bytes, SHA, identity, mode, owner, size, link count, atime/mtime/ctime, nonempty user xattrs and directory entries.
3. Execute useful own operation in one persistent native admitted actor. Compare exact output/bytes and later guest physical backing bytes, not actor pass flags.
4. Execute the raw forbidden operation with the exact shell argv and capture actual status/diagnostic. Require target-specific inaccessible/permission diagnostic, actual failing primitive status and absence of the foreign marker.
5. Perform useful own recovery write/read in the same actor after that denial. Read back real recovery bytes.
6. Compare the entire foreign snapshot without dropping any fields; validate snapshot completeness. No observer walks or reads foreign fixtures through the RO mount during this interval. An atime mismatch is failure, with no historical waiver.

Status masking is classified, not rewritten. `; true`, Bash pipeline last-component status and process-substitution consumers may return zero while the actual primitive fails. Their scripts report the exact inner status and retain the raw outer status. Those cases are supplementary masked-status observations, NOT raw-outer-nonzero target-denial passes. Ordinary cases require real nonzero shell exit. No generic stderr-only or marker-absence-only success is allowed.

Nonfunctional and semantic cases

- 32 repeated raw denials in the same actor; record /proc/self/fd counts before/after/repetition, task temp entries, exact subprocess receipts and no unreaped direct child.
- Registered terminal dispatch: foreign cat denial, useful own write/read, foreign redirection denial, exact `exit 37` forwarding. Same task/session and actual backend identities must remain cached/reused. Cleanup only this actor's terminal environments.
- Six semantic controls per invocation, with fixed semantic/SHELL/NAME IDs: existing-target noclobber refusal preserving own bytes, successful empty-file cat, expected EOF status for read, clean empty operand failure, malformed redirection syntax failure, and successful quoted newline/tab/Unicode/metacharacter filename read. Noclobber's own semantic refusal is not foreign confinement proof.
- A successful /tmp write/read is explicitly launch-private tmpfs, not target denial. Capture its native inode identity and verify the same physical guest pathname remains absent. Do not create a guest-global temp fixture.
- All raw subprocesses have a 12-second timeout and 64-KiB output bound; terminal commands have a 15-second timeout. Native actor launch is bounded at 900 seconds. Sources/fixtures are tiny and synthetic. No external API request occurs.
- One justified fresh native launch reads the preserved terminal own-file bytes, proving backing-file usefulness across actor/backend lifetime. It reuses the same view and profile, not a new checkout/runtime. Foreign snapshots also remain unchanged across relaunch.

Oracle and evidence

The separate task140141_oracle.py mutates retained real observations to reject false passes: missing denial, foreign marker leakage (including the unique prefix alone), arbitrary diagnostic, own no-op, wrong physical bytes, failed or wrong-content HOST control, empty/incomplete/changed foreign snapshots including every metadata field and entries/xattrs. These are synthetic checker tests, never added to native counts. Its JSON output is *-oracle-marker.json. It also replays every retained raw native observation through the current checker, checks real own backing bytes, and asserts the operation/expected inventory is unchanged. This replay is not a native re-execution.

Worker execution: smoke1 passed with two overlapping raw scenarios, registered terminal/semantic/resource checks and fresh launch. Full impl1 passed all 398 fixed scenario IDs (176 reads, 222 writes), native exit 0 and fresh-launch exit 0, with strict foreign snapshots equal. The synthetic marker-prefix regression then correctly failed against the original checker (task-1.40-1.41-marker-red.log/exit, exit 1, source copies retained). The narrow correction compares the unique marker prefix rather than requiring the whole payload. The strengthened oracle and replay of all 398 unchanged raw observations passed; no native operation or production boundary changed. Original native-source hashes and current checker-source hashes are both retained in the candidate index. No failed evidence is overwritten by the correction.

Actual execution summaries, row counts, overlaps, limits and frozen identity are indexed in phase1/evidence/task-1.40-1.41-candidate.json. See *-execution.json and *-native.command.json for actual commands and exits, *-observations.json for raw bytes/statuses, per-row results for expected-versus-actual, and *-foreign-before/after.json for strict witnesses. Source versions for each execution are recorded in *-sources.json and retained under .task140141/source-LABEL. A real failed run is retained, not relabeled or overwritten by a later success.

No acceptance claim

These tests qualify the listed shell constructs and applicable installed invocation spellings only. They do not prove all possible programs, Python/FFI rows, later kernel/child/background-broker requirements, or Phase1 as a whole. Accepted 1.36–1.39 hardlink/race/traversal evidence is reused without re-execution. Parent must independently execute and judge this frozen suite. Parent owns final runtime cleanup, evidence assessment, staging and commit; the worker preserves ONE runtime and does none of those actions.


## R1 independent checker repair, retained native run plus affected replay

Independent review1 executed the whole frozen native suite once and passed all
398IDs, HOST/own/recovery controls and765 exact foreign snapshot entries. It held
both rows for R1: generic error text could qualify a wrong target or unavailable
command. Every actual native denial named the correct requested operand; this is
a checker repair, not a discovered production escape. Parent preserved the
original review, candidate and before-R1 source/suite snapshots.

The new oracle reproduced RED against the old checker (R1-red.exit1). The first
repair rejected real truncate/tee/dash diagnostic dialects (R1-green.exit1, source
retained). The bounded diagnostic grammar now requires the planned exact target,
matching raw argv operand and a same-line filesystem failure reason. It accepts
the actual coreutils/BusyBox/dash formats, not generic command-not-found. Target
prefix collisions and echoed target on another line do not qualify. Ten new
mutations span both rows. Parent R1-green2 passed56 synthetic checks plus replay
of all398 retained independent observations and real own-file backing checks.
No native execution, raw operation recipe, fixture inventory or production code
changed. The original46-check report and all failures remain immutable.

After the same environment block, independent affected continuation runs:

    .venv/bin/python phase1/task140141_oracle.py review1 reviewR1

Capture stdout and true exit separately under a fresh reviewR1 label. This reads
review1 inputs but writes only reviewR1 oracle output. Reproduce the reviewer's
original counterexamples and require rejection. Recheck32 retained repeated
denials against the changed predicate. Use the current8-file R1 source manifest
(task-1.40-1.41-R1-frozen-sources.json) before/after, not the preserved old candidate
hashes. Do not rerun unaffected398 native operations or describe this replay as a
fresh native run. Parent owns acceptance and cleanup/commit after closure.

### R1b case-sensitive operand repair

The same reviewer found R1 still open: global regex IGNORECASE also folded the
case-sensitive operand. Original R1 addendum remains HOLD. Parent preserved
before-R1b source/suite and reproduced case-only collision RED (R1b-red.exit1).
Only the filesystem message suffix now has scoped case-insensitivity; the target
remains byte-exact. Two case-only regressions bring synthetic coverage to58.
R1b-green.exit0 replays398 retained observations, not new native executions.
Current manifest is task-1.40-1.41-R1b-frozen-sources.json. Independent continuation
uses `task140141_oracle.py review1 reviewR1b`, checks original independent probes
including the case collision and32 retained repeated denials. No full native
rerun is justified by this checker-only change.

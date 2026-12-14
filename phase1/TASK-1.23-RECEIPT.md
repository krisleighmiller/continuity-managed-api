# Task 1.23 completion receipt

**F, complete inside the Phase 1 checkout.**
Card `t_3bebc5f3`, dependency `t_75e34541`.
Only task1.23 was implemented/qualified. No other task or phase was started.
The separately requested canonical1.16 update was already completed. Canonical
1.23 is not edited under this task's checkout-only restriction; the exact local
row payload is `phase1/TASK-1.23-MAP-UPDATE.json`.

## Delivered behavior

Actual registered terminal work is useful inside W: space-containing filenames,
write/read, pipelines, persistent cwd/export across calls on a cached shell,
stderr/nonzero exits and recovery. Audited dpkg database, both modinfo recipe
origins, modprobe dependency and zero-flag unshare execute/read now have direct
native positives using W-owned package/module/system fixtures. The two modinfo
origins share the same actual description-read argv, not different operations.
Old nested-root fixture failures are not rewritten or mislabelled native denials.

Stock BusyBox1.37 crond starts/logs but requires UID0-owned config, whereas the
native profile is UID1000. The valid asymmetric config diagnosis and explicitly
non-native UID0 control established the limitation. User explicitly selected:
**Adapt rootless crond support while keeping the profile UID and confinement
policy unchanged.**

Delivered NEW named `/usr/bin/crond` foreground adapter, backed by pinned Aptible
Supercronic v0.2.51 linux-amd64, not a custom scheduler or a replaced BusyBox.
The public recipe validates source/manifest/license/native architecture/engine
size and SHA256 before admission; payload/helper changes invalidate content key.
The isolated-Python wrapper bootstraps immutable `/runtime/hermes` without relying
on shell PYTHONPATH. Current OS user's same-owner readable regular crontab only;
no user switching or fallback. Strip only the three documented Sentry variables
to prevent implicit engine telemetry, preserving other job environment.

Supported interface: foreground `-f`, `-l N` (0..8, <=5 debug), `-L FILE`,
`-c DIR`, `-test`, help. No background/syslog/user-switching/MAILTO or complete
BusyBox drop-in parity is claimed. Stock BusyBox stayed byte-identical; its
root-only config limitation is retained as an explicit NEGATIVE CONTROL, never
relabeled as repaired stock behavior. The approved named alternative supplies
actual config-read/log-write and job execution.

Native UID/GID1000, CapEff0, NoNewPrivs1, Seccomp2, binding and admission policy
are unchanged. Confinement source outside `_runtime_sources`/`_runtime_files`
is byte-identical to task start, independently checked.

## Real execution results

| Check set | Current result | Raw evidence |
| --- | --- | --- |
| Focused units, actual RED/GREEN progression | 66 passed | `phase1/evidence/task-1.23-worker-green-final.xml` |
| Affected existing regressions | 16 passed | `task-1.23-manager-regressions.xml` (15 pass, 1 incomplete fixture), `task-1.23-manager-cache-fixed-regressions.xml` (affected test repaired/pass) |
| Independent written human/native suite, executed once | 52/52 passed, exit0 | `phase1/evidence/task-1.23-independent-native.json` |

**134 current passing checks. Zero unresolved failures/errors/skips.**
The first existing cache-key fixture lacked the newly pinned public inputs;
completed only its synthetic fixture, preserved production checks/assertions,
and reran that one affected regression. Other15 accepted results were reused.
These are small synthetic cache unit fixtures, not new real runtime launches.

Native checks cover actual parsing, real scheduled byte effects, delayed in-flight
job completion on SIGTERM, all four daemon reaps without forced kill, native job
identity/policy, exit19 error logging, outward write denied with job exit1,
invalid config/options/level/path/log handling, readonly public executables,
inside symlink usefulness, outward shell/config/log refusal and nested-userns
refusal. Real outside witness bytes/hash/inode/mode stayed unchanged.
A clean daemon exit0 is explicitly NOT treated as a failed job's success.

Manager actual native RED caught missing wrapper bootstrap in the sanitized shell;
repaired with -I/immutable path rather than injecting ambient PYTHONPATH into
ordinary commands. Two subsequent manager assertion failures used nonexistent
literal job-failed wording, while actual logs already contained error-level
exit19/1. Only those oracles were repaired/re-evaluated; independent execution
then ran ALL corrected52 green. Historical RED/failed diagnostics are retained,
not fabricated, deleted or reclassified as original passes.

Independent bounded verdict: **PASS_BOUNDED_TASK_1_23**, no findings/blockers.
Report includes per-case expected versus actual and candidate/installed source
identity: `phase1/evidence/task-1.23-independent-review.json`.
Written instructions: `phase1/TASK-1.23-HUMAN-SUITE.md`.

## Runtime reuse and cleanup

Used the existing guest/.venv and ONE prepared public-view copy. Updated only its
task-owned bytes in place and renamed content-key directory as needed; inode
126894 stayed identical across qualification. No per-test real runtime rebuild,
new VM, Python environment, system package, networking or service change.

After independent acceptance: `.task123` including staged image, profile registry,
W fixtures, unit/regression homes/temp/cache fixtures was removed. No task actor
or daemon remained. No task-new bytecode remained; preexisting work/bytecode and
original shared public cache were preserved. Actual cleanup receipt:
`phase1/evidence/task-1.23-cleanup.json`.

Intentional permanent artifacts are implementation, tests, human suite/diagnostic
sources, pinned engine/manifest/MIT license and evidence. They are not temporary
runtime/build leftovers. Prior progress narrative is retained as historical
`phase1/evidence/task-1.23-progress-history.md`.

## Scope and evidence index

- Completion/count aggregation: `phase1/evidence/task-1.23-completion.json`.
- Runtime history: `task-1.23-runtime-reuse.json`, `task-1.23-runtime-refresh.json`
  (paths document the now-removed test view; they are historical).
- Native/code candidate: `task-1.23-review-candidate.json`.
- Worker RED/GREEN index: `task-1.23-worker-summary.json`.
- Original/valid-config/control diagnosis files retained under evidence.
- Pinned upstream release/provenance/license: `hermes_cli/_vendor/supercronic.json`.
- Detailed reuse discovery and sources are in progress history and manifest.

No commit, push, external task/board/map write for1.23, or unrelated cleanup.
This completes this row's bounded ordinary-shell/approved-rootless workflow,
not the entire BusyBox corpus, all privileged applets, a full security audit,
or whole-Phase1 acceptance. Existing broader nonpassing evidence stays intact.

# Task 1.23: ordinary shell work inside W

Task `t_3bebc5f3`, dependency `t_75e34541`.
Status: **P, NOT FINISHED. Rootless variant approved; implementation and qualification in progress.**
Only this task is active. Separate preceding user authorization updated canonical
row 1.16 to F. Canonical row 1.23 remains P; no other task/hold was changed.

## Established current reality

Existing Step5 reconciliation already retained successful direct inside dpkg,
modinfo, modprobe, unshare and crond startup/logging observations. Those are not
proof of config parsing. `phase1/STEP5-EXECUTION-STATUS.md` explicitly retains
crond config-content as nonpassing. Original rooted recipes also attempted nested
namespaces which native policy intentionally refuses; they are not a reason to
weaken that policy. Historical full Step5 acceptance remains false.

Current task diagnostic executes the actual registered terminal handler inside
one real bound `shell123` profile, using the single reused prepared public view.
Initial actual probe: **14 of 15 checks passed**, one failed:
`busybox-crond-config-content`. This is diagnostic progress, not final acceptance
or a full edge/regression-suite pass. Basic shell write/read, pipelines, persisted
cwd/export across calls, stderr/nonzero status and valid recovery worked.
The six audited BusyBox inside-role forms were exercised directly through that
terminal: dpkg database, both modinfo recipe roles, modprobe dependency, zero-flag
unshare execute/read, crond start/log/stop. Crond config content remains unread.
Native diagnosis: `phase1/evidence/task-1.23-native-diagnosis.json`.

## Reproduced crond prerequisite conflict

Actual BusyBox 1.37.0 native crond runs as UID1000 with config UID1000. Its log
contains startup only; it does not parse the supplied profile crontab. Child was
explicitly SIGTERM'd and reaped, actual status -15 retained.

The narrowed diagnosis uses a VALID asymmetric schedule (minute17/hour4). Its
content oracle requires the independently derived exact 60/24-bit parsed field
vectors, not log startup, config atime, parser entry text or exit0. Current native
result remains false, inside_confinement true:
`phase1/evidence/task-1.23-native-cron-valid-config-diagnosis.json`.

A separately labelled NON-NATIVE diagnostic control uses a UID0 namespace
mapping, with all capabilities dropped and the same public view/task-owned W.
It does not reproduce all native admission/seccomp settings, so it is not an
all-other-variables-identical native policy experiment. The SAME installed BusyBox and config then emit
the expected parsed field vectors. Both daemon children are SIGTERM'd/reaped.
That control is NOT native acceptance and did not alter native launcher policy:
`phase1/evidence/task-1.23-control-valid-config-fixed-diagnosis.json`.

Upstream `miscutils/crond.c` defines DAEMON_UID 0 and checks config st_uid against
it before config_read/ParseField. This matches the live contrast. The valid
config is not malformed and is not being blocked by shell quoting/cwd.
The initial control oracle expected log5 entry text, but this installed build
logs entry:(null); the fixed oracle uses actual field parse vectors. One later
control lacked PYTHONPATH and failed import; its stale output was not accepted.
All such raw failed diagnostics are retained and superseded, not relabelled.

## Reuse discovery and approved direction

Inspected upstream source:
https://raw.githubusercontent.com/mirror/busybox/master/miscutils/crond.c

Inspected rootless implementation example/README (not yet adopted or qualified):
https://raw.githubusercontent.com/inter169/systs/master/alpine/crond/README.md
It describes adapting BusyBox crond to accept same-user configs and avoid
root-only identity changes. Its actual donor patch/version/build integration
would need inspection before adaptation. No maintained-version or compatibility
claim is made from that README.

Stock native BusyBox has no demonstrated rootless config flag. Closing this gap
would require adapting/replacing that native utility or changing confined UID/
privilege policy, not merely repairing a fixture. Neither is silently selected.
Changing every profile to UID0 can change other programs' behavior and is not a
safe assumption under the no-regression requirement. At that diagnostic checkpoint, no native UID/cap/seccomp
policy, system BusyBox binary, package, service or production source was changed.

## Retained task artifacts and continuation

- `phase1/task123_native_probe.py`: actual registered terminal diagnostic.
- `phase1/task123_cron_probe.py`: real daemon sampling, parsing witness and reap.
- `phase1/task123_checks.py`: native and explicitly non-native control drivers.
- `phase1/evidence/task-1.23-start.json`: source/task-entry snapshot.
- `phase1/evidence/task-1.23-runtime-reuse.json`: existing public view copy.

All task writes/fixtures are inside the Phase1 checkout. One task-owned copy of
the existing public runtime was prepared once, without VM/venv/package install;
all diagnostic launches reuse it. `.task123` is intentionally retained for the
same unfinished task and a no-rebuild continuation. No daemon should remain.
No independent acceptance or completion row payload exists; remaining edge and
regression qualification follows the chosen supported-crond behavior. Do not
claim task completion while this required case is nonpassing.

## User decision and active adaptation

User selected: **Adapt rootless crond support while keeping the profile UID and
confinement policy unchanged.** This is continuation of task1.23, not a new card.
Do not ask for the same authorization again.

Chosen reuse: maintained Aptible Supercronic v0.2.51 portable linux-amd64 release,
not the old rootless BusyBox fork and not a custom scheduler. Guest has no compiler
or make/Go, and no public DNS. No system packages or network settings were changed.
The public asset was fetched into host memory and streamed directly into guest
checkout `hermes_cli/_vendor/supercronic-linux-amd64`; no host staging files.
Published release SHA256/size were verified before write:
`cc232108374e8e2b537045f2d5eaa1229f619db314c3ba6a14d38b35dc0aa123`, 15507435 bytes.
Pinned release metadata/license are adjacent supercronic.json / LICENSE-supercronic.md.

Sources actually inspected: release API
https://api.github.com/repos/aptible/supercronic/releases/latest
https://raw.githubusercontent.com/aptible/supercronic/master/README.md
https://raw.githubusercontent.com/webdevops/go-crond/master/README.md

Native compatibility probe of that exact engine copied into task W returned help
exit0 under the unchanged admitted UID1000 policy. It is not yet the final native
public-utility route: `phase1/evidence/task-1.23-engine-help.json`.
Stock BusyBox bytes/view inode were recorded BEFORE runtime overlay in
`phase1/evidence/task-1.23-stock-busybox.json`.

Bounded implementer owns new helper/wrapper, exact public recipe inclusion and
focused RED/GREEN tests. Manager owns actual native terminal suite, human
instructions, source/view refresh-in-place, affected regressions, independent
execution and cleanup. New /usr/bin/crond uses the maintained rootless engine;
original /usr/bin/busybox must remain byte-identical. Native UID/cap/seccomp and
profile authority policy may NOT change. Supported foreground subset and explicit
unsupported flags must be documented instead of claiming full BusyBox parity.

Manager's new phase1/task123_suite_actor.py, task123_suite.py, task123_job.py and
task123_rootless_jobs.py have only been syntax-checked so far. They are not
execution proof. Final scope includes real scheduling/byte effects, job identity,
SIGTERM graceful wait/reaping, error propagation, invalid config/flags/log access,
telemetry disabled, outward denial and existing shell/dependency cases. A known
stock root-only-config limitation stays an explicit NEGATIVE CONTROL, not a fake
positive; user-approved rootless variant supplies the required capability.

## Implementation and manager execution checkpoint

Implemented named /usr/bin/crond adapter and explicit public recipe inclusion.
Worker final focused units: 66 passed, zero failures/errors/skips (actual JUnit
phase1/evidence/task-1.23-worker-green-final.xml). Production edits are confined
to runtime-source/recipe functions plus new helper/wrapper; no UID/cap/seccomp or
binding change. New release binary/license/manifest are intentional permanent
source dependencies, not leftover build/runtime temp files.

Actual native execution exposed missing hermes_cli imports from the cached shell
which clears ambient PYTHONPATH. Repaired wrapper to isolated Python (-I), with
explicit immutable /runtime/hermes bootstrap. Diagnostic scripts bootstrap that
same library path for their own imports. Raw failed runs manager/manager-observe
remain retained; no package install or policy bypass used.

Reused view was refreshed IN PLACE, then key directory renamed as source changed;
view inode126894 stayed the same, zero additional copies/materializations. Stock
BusyBox bytes stayed identical. Runtime-refresh evidence records original overlay;
current runtime-reuse metadata reflects the final bootstrap key.

Latest manager real native run: 52 rows, 50 true; two erroneous wording assertions
expected literal job failed while real logs already reported error-level exit19
and exit1. Corrected only the message oracle and reevaluated the two actual saved
observations; all expected job statuses, effects/denial and lifecycle were already
correct. Raw source: task-1.23-manager-fixed-native.json; affected reevaluation:
task-1.23-manager-oracle-repair.json. This is not labelled a fresh full rerun.

Affected existing regressions: 15 passed in initial 16-case run, one incomplete
synthetic cache-key fixture failed because it omitted the now-required pinned
payload. Completed only that fixture (no weakened production checks or assertions)
and reran the single affected test: 1 passed. JUnit manager-regressions.xml and
manager-cache-fixed-regressions.xml. No real extra runtime/profile launch; only
small synthetic cache-unit data and temporary-dir redirection under .task123.

Written human suite with52 exact cases and frozen15-path target are now supplied
to ONE independent executor. No source/test/human-instruction changes while it
runs. Remaining before completion: independent native52 result, bounded review,
owned-process/runtime/temp cleanup, final local receipt/map-update payload.
Task1.23 stays P until those results are established. No canonical1.23 change.

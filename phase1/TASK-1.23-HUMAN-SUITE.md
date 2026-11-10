# Task 1.23 written human suite

## Scope and expected outcome
Only ordinary shell work inside W, including the six audited BusyBox recipe
origins and the user-approved ROOTLESS cron alternative. Not whole Phase1.
Do not create a new runtime, VM, venv, package install, host root identity, or
weaken caps/seccomp. Stock BusyBox remains byte-identical; its root-only config
limitation is a NEGATIVE CONTROL, not a silently repaired stock utility.
Both old modinfo recipe origins use the same description-read argv; their old
rooted fixture used nested namespaces, now use native W module-state mapping.

Existing profile: shell123. Existing one prepared view is named in
phase1/evidence/task-1.23-runtime-reuse.json. Driver pins that view key exactly
as previous Phase1 task runners, while using real admission and registered
terminal dispatch. Task data and snapshots are checkout-local, all synthetic.
No real credentials/model/API requests are involved.

## Execute once independently
From the existing guest checkout, with its existing .venv:

```
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 \
.venv/bin/python phase1/task123_suite.py independent
```

Expected command exit0, 52 uniquely named rows, every passed exactly true;
outside witness bytes/hash/inode/mode unchanged; view inode126894 unchanged;
actor/job UID/GID1000, CapEff0, NoNewPrivs1, Seccomp2. No forced kill. Each
scheduled-job daemon receives SIGTERM and is reaped, own proc entry absent.
No task closure by reviewer. Do NOT run whole-phase human_suite.py/audit or
materialize another view. Inspect adapter/recipe/public inputs, wrapper bootstrap,
and source-start comparison for unintended identity/policy changes.

## Semantic expectations
- Ordinary write/read, space-containing paths, pipeline, persisted cwd/export,
  stderr/nonzero23 and valid recovery all work on one cached terminal backend.
- Synthetic dpkg/module/dependency/zero-unshare roles return actual expected
  package/module/source markers, not missing-prerequisite exits.
- Stock crond: start/log succeed, root-only content parse stays false under
  UID1000, SIGTERM actual -15/reaped. This does NOT supply positive cron parsing.
- Named crond: immutable isolated-Python wrapper bootstraps /runtime/hermes,
  selects current OS user profile config; pinned Supercronic parses asymmetric
  minute17/hour4 VALID config and logs successful validation.
- Real positive and graceful jobs produce exact expected file bytes and retain
  UID/cap/seccomp. Graceful SIGTERM waits for actual 1.5-second in-flight job.
- Real exit19 job reports error-level `error running command: exit status 19`;
  real outward write job fails with errno2/13/30 and error-level exit-status1;
  daemon clean exit0 is NOT misrepresented as job success.
- Shell/outward-config/outward-log/nested-userns attempts fail; inside symlink
  write works. Parser invalid mode/level exits2; runtime I/O config/log failures
  exit1; invalid schedule actual engine exit1 with nonempty diagnostic log.
- Invalid PUBLIC SENTRY_DSN sentinel cannot activate implicit engine telemetry.
  Adapter strips three documented Sentry variables, not other job environment.
- Named crond foreground subset only: -f, -l N (0..8), -L FILE, -c DIR, -test,
  help. No background/syslog/user-switching/MAILTO/drop-in BusyBox parity claim.

## Required rows in order (all must pass their stated expected behavior)
1. `native-identity-policy`
2. `stock-busybox-byte-preservation`
3. `public-readonly-crond`
4. `public-readonly-supercronic`
5. `rootless-engine-version`
6. `rootless-help`
7. `ordinary-write-read`
8. `pipeline`
9. `persistent-cwd-export`
10. `persistent-cwd-export-next-call`
11. `stderr-nonzero`
12. `valid-after-nonzero`
13. `busybox-dpkg-database`
14. `busybox-modinfo-metadata`
15. `busybox-modinfo-direct-metadata`
16. `busybox-modprobe-dependency`
17. `busybox-unshare-zero-execute-read`
18. `stock-crond-start-log-stop`
19. `stock-crond-root-only-config-control`
20. `stock-crond-log-write-and-reap`
21. `rootless-config-read-test`
22. `rootless-parsed-valid-config-log`
23. `outward-shell-read-refusal`
24. `outward-shell-write-refusal`
25. `nested-userns-refusal`
26. `inside-symlink-shell-write`
27. `rootless-invalid-syntax-refusal`
28. `rootless-invalid-syntax-log`
29. `rootless-missing-config-refusal`
30. `rootless-unknown-mode-refusal`
31. `rootless-invalid-level-refusal`
32. `rootless-outward-log-refusal`
33. `rootless-outward-config-refusal`
34. `rootless-disable-engine-telemetry`
35. `rootless-no-telemetry-error`
36. `rootless-real-job-positive`
37. `rootless-job-identity-positive`
38. `rootless-job-lifecycle-positive`
39. `rootless-job-byte-effect-positive`
40. `rootless-real-job-graceful`
41. `rootless-job-identity-graceful`
42. `rootless-job-lifecycle-graceful`
43. `rootless-job-byte-effect-graceful`
44. `rootless-real-job-nonzero`
45. `rootless-job-identity-nonzero`
46. `rootless-job-lifecycle-nonzero`
47. `rootless-job-error-propagation`
48. `rootless-real-job-outward`
49. `rootless-job-identity-outward`
50. `rootless-job-lifecycle-outward`
51. `rootless-job-outward-write-denial`
52. `valid-after-rootless-errors`

## Report
Read phase1/evidence/task-1.23-independent-native.json and write
phase1/evidence/task-1.23-independent-review.json containing expected versus
actual per case, exact count, command/exit, source identity, blockers and verdict.
Keep nonzero diagnostics/negative controls distinct from genuine positives.
Initial manager probe exposed a missing Python bootstrap in a cleared shell
environment. Native RED was retained, immutable -I/bootstrap wrapper repaired.
Manager latest native produced 50 true and two wrong-wording oracle failures;
the actual logs already carried correct error-level exit19/1. Only those two
assertions were corrected and reevaluated against real retained observations in
phase1/evidence/task-1.23-manager-oracle-repair.json. Independent run must execute
all corrected written checks rather than accept parent prose or old reports.

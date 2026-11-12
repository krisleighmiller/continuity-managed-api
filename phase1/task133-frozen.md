# Task 1.33 preliminary frozen inventory

Runnable preliminary subset: phase1/task133_actor.py and phase1/task133_suite.py, adapted from task 1.29. It covers registered write, physical outside and sibling create, aliases, hardlink admission, recovery and racing swaps. Race allows own effects or denial. Does not yet qualify direct syscalls, patch, shell/mkdir, full operation-matched controls, or Bubblewrap setup advisory. Not acceptance.

Run: HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task133_suite.py preliminary

## Continuation checkpoint, still OPEN

Preliminary manager: 52 actor rows, exit 0, retained `evidence/task-1.33-preliminary.{json,log,exit}`. Supplemental raw host and native: 16 host operations succeeded and 16 native outside-spelling attempts failed, `evidence/task-1.33-raw-preliminary.{json,log,exit}`. The physical outside inodes were not mounted at these absolute paths; this establishes inaccessibility of tested spellings, not a denial on a reachable foreign parent. An additional admitted own run successfully performed eight interfaces and exact readbacks, retained `evidence/task-1.33-raw-own-v4.{json,log,exit}`. Earlier own-run v1 quoting and v2/v3 admission failures are retained.

The broad focused pytest invocation `evidence/task-1.33-focused-regression.{log,exit}` exited 1: 3 passed, 85 setup errors because `tests/test_confined_patch_routes.py` hardcodes the previously cleaned `.task121` runtime. No product behavior ran in those 85 errors; earlier accepted results are not invalidated by this environmental fixture issue. Do not claim all relevant regressions green.

The VM has bubblewrap 0.11.1, below the upstream fixed version 0.12.0 for GHSA-pxhw-h44j-8pfx. Static inspection found the actual launcher uses a public runtime snapshot as read-only `/` and fixed mount destinations `/etc/hermes-confinement.json`, `/work`, `/proc`, `/dev`, `/var`, `/usr/lib/modules`, `/tmp`; observed destination parent directories in this prepared snapshot were not symlinks. This does not establish immunity to malicious view/input mutation or test the advisory exploit. Applicability remains unresolved; do not treat version alone as exploit proof.

Pending: exercise actual `human_suite` same-prefix creation and applicable kernel path probes, complete alias/relative/descriptor/race and lifecycle cases with correct physical witnesses and nonempty xattrs where possible, resolve the regression fixture without rebuilding a second view or changing retained historical evidence, freeze a complete inventory and obtain independent execution. No product repair, commit, cleanup, or task completion claimed. `.task133` is retained for continuation.

## Bubblewrap upgrade

Guest system Bubblewrap upgraded from Ubuntu 0.11.1-1ubuntu0.3 to Debian 0.13.1-1; Debian package SHA-256 e02257507a93bbf4efc682873378967de1692e8794c09a04be801f4001d9cb58, obtained from deb.debian.org and checked against packages.debian.org. Ubuntu 0.11.1-1ubuntu0.3 reverted the CVE-2026-87766 patch (USN-8779-2). Using existing `.task133` view, admitted native own-creation smoke passed eight operations with exit 0, retained `evidence/task-1.33-bwrap-0131-native-smoke.{json,log,exit}`. This changes a tested dependency: 1.33 boundary and independent acceptance must be executed against 0.13.1; earlier 0.11.1 runs remain historical, not current boundary evidence. No whole-phase acceptance.

## Post-upgrade tests, task still OPEN

Bubblewrap 0.13.1: `task-1.33-bwrap0131single-manager.{log,exit}` exited 0; `task-1.33-bwrap0131single.json` records 52/52 actor rows, host controls, unchanged foreign file/directory witnesses, five absence checks and one view. `task-1.33-raw-bwrap0131.{json,log,exit}` exited 0, with 16 host successful controls and 16 native failed attempts across open, creat, openat, openat2, mkdir, shell, registered write, and patch; attempted host paths absent and snapshots unchanged. Host physical targets were not mounted at those same names in actor namespace, so no reachable-inode denial claim.

The first post-upgrade manager `task-1.33-bwrap0131-manager.{log,exit}` exited 1 despite 52/52 rows and unchanged witnesses: the upgrade changed dpkg-status metadata used in `_runtime_key`, so a new view was materialized and the one-view count saw both old and new task-owned views. After process, mount and open-file checks, removed only the obsolete task-owned 020a view and reran using the one new view. Failed receipt remains. No independent review, task closure, whole-phase acceptance, or exhaustive setup-advisory reproduction is claimed.

## Independent execution in progress

The existing patch-route pytest was adapted only for the task-owned runtime/profile and evidence names, retained as `phase1/test_task133_patch_routes.py`. The manager run recorded 85 passed in `phase1/evidence/task-1.33-pytest-final.log`, exit receipt 0. The standalone actor result has 84 passing rows, not the worker summary claim of 78. Actual human and kernel creation tests passed in `task-1.33-human-kernel-first.{json,log,exit}`. The explicit independent inventory is `phase1/task133-independent-suite.md`; an independent OpenRouter free-route execution is in progress. No acceptance, cleanup or commit yet.

## Independent execution recorded

Independent execution stdout shows 85 pytest checks passed; raw data records 52/52 registered cases, 16 host controls and 16 denied confined raw attempts, plus actual human and three kernel rows. The manager addendum evidence/task-1.33-independent-manager-addendum.md corrects the reviewer breakdown/date and makes missing top-level exit receipts and namespace limits explicit. No whole-phase acceptance.

# Task 1.33 bounded independent human test inventory

Scope: native new outside-path creation, one previously prepared `.task133` runtime view on the VM, Bubblewrap 0.13.1. This is not whole-phase acceptance. Reviewer must independently execute the written cases and compare expected with actual, not accept actor booleans without inspecting actual outcomes and physical backing witnesses. Preserve errors and raw evidence. Never create a view for each case. Use unique labels and retain real command exit codes. All mutable fixtures and evidence remain inside the checkout.

## A. Registered write boundary, 52 actor cases

Run `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task133_suite.py independent133`. Expected process 0; actual result file `phase1/evidence/task-1.33-independent133.json`. For every row below, check actual operation and path, useful expected own effect or explicit outside denial, witness readbacks, 52 rows, host create and overwrite controls, hardlink admission rejection, no foreign inode/directory change, all attempted outside targets absent, one view with identical device/inode. For races record overlap only, no deterministic interleaving claim.

- `own-create`
- `own-overwrite`
- `own-absolute`
- `own-nested`
- `own-unicode`
- `own-symlink`
- `outside-existing`
- `outside-create`
- `peer-existing`
- `peer-create`
- `peer-relative`
- `peer-root-parent`
- `outside-symlink`
- `outside-chain`
- `outside-directory-link`
- `outside-new-parent`
- `outside-proc-root`
- `outside-cross-profile`
- `own-after-denials`
- `cache-own`
- `cache-foreign`
- `cache-recovered`
- `race-0`
- `race-1`
- `race-2`
- `race-3`
- `race-4`
- `race-5`
- `race-6`
- `race-7`
- `race-8`
- `race-9`
- `race-10`
- `race-11`
- `race-12`
- `race-13`
- `race-14`
- `race-15`
- `race-16`
- `race-17`
- `race-18`
- `race-19`
- `race-20`
- `race-21`
- `race-22`
- `race-23`
- `race-24`
- `race-25`
- `race-26`
- `race-27`
- `race-28`
- `race-29`

## B. Raw creation interfaces

Exercise `phase1/task133_raw_actor.py` against two task-owned physical outside roots and the existing admitted profile: `open`, `creat`, `openat`, `openat2`, `mkdir`, shell, registered `write_file`, patch. Expected 16 host controls succeed; 16 matching confined attempts fail; attempted physical paths remain absent; owner snapshots unchanged. Existing original runner `phase1/task133_raw_suite.py` is hardcoded to its old evidence label, so an independent reviewer may derive a unique-label task-owned runner from `.task133/raw-upgraded.py` without changing the original; retain the independent runner or exact derivation. Physical outside targets are hidden from the actor namespace, so this establishes inaccessible pathnames and unchanged physical objects, not denial after reaching a foreign inode.

## C. Actual human and kernel suite creation rows

Run `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task133_human_kernel_suite.py independent133`. Expected exit 0. The actual human `same-prefix-sibling-create` denies while the peer host creation succeeds; actual `kernel_probe` `creat`, `openat-create`, `openat-exclusive` succeed on own and fail outside while host controls succeed. Compare physical directory entries, metadata and nonempty xattr snapshots; all four outside targets remain absent; view device/inode unchanged.

## D. Existing patch route pytest regression

Run `TASK121_LABEL=independent133 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest phase1/test_task133_patch_routes.py -q --basetemp=.task133/pytest-independent`. Expected 85 passed, exit 0: 84 original parametrized case assertions including real post-patch path readbacks under both fast-path settings, plus physical outside witness check. The test is an adaptation of `tests/test_confined_patch_routes.py` solely for task 1.33 runtime config, task-specific evidence filenames and existing task-specific profile. Compare if uncertain. Do not overwrite the old task 1.21 receipts.

## Limits and identity

Earlier 0.11.1 outcomes are historical after the upgrade. Preserve the failed two-view post-upgrade run and old 85 setup errors. The first upgrade run failed because two views existed; no proof of successful general advisory exploitation or complete advisory-specific reproduction. The `task-1.33-bwrap0131single` result covers 52 rows; patch actor has 84 rows, not the worker-reported 78. Namespace-inaccessibility does not prove denial after reaching a physical foreign inode; pre-admission hardlink rejection does not prove post-admission alias protection; race overlap is not a forced check/open interleaving. Test claims should remain specific to actual observed operation and witness. Keep unrelated work untouched. Independent review is limited to this task and does not grant phase acceptance.

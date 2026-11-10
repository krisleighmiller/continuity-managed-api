# Original Step5 — INCOMPLETE

No Step5 acceptance or later-phase work is asserted.

## Actual results

571 native operation attempt records from 10 completed executions reconcile to 485 unique tool/operation records across 189 probed names: {'PASS': 473, 'OBSERVED_W_PRIVATE_MAPPING': 2, 'UNQUALIFIED_OUTSIDE_CONTROL': 9, 'UNQUALIFIED_NEGATIVE': 1}.

Counts do not add to the retained 506 baseline and 184 BusyBox passes. The original 2715 paths remain, with 10 added alias paths and zero removals: 2725 current unique paths. Only 293 have any retained/new operation reference; 2432 have none. Even one reference is not exhaustive role coverage. 126 of 276 BusyBox applets lack recipe/disposition; Bash has 61 builtins, with compgen/complete/enable/fc role gaps.

## Changes exercised

Restored six directory aliases only into already-materialized public directories, including the missing Perl version links. Migrated the same runtime inode603516 once; no builder/install/full runtime copy. Actor policy/seccomp was not relaxed.

Repaired history effects, explicit BusyBox ionice arguments, shared fixed-module-state reset, actual klibc stdin cpio extraction (absolute and relative destinations), and klibc gzip decompression roles. Qualified direct modinfo/dpkg/modprobe attempts through W-owned fixed state. Exact actor argv/PIDs, PID-namespace translations, actual chdir chains and native fixed-link inode/device identities are retained. Available language aliases, descriptor/FFI/child routes were exercised; unexercised loader/FFI/resource roles remain open.

Focused checks: 19 passed, exit0, in step5-focused-tests-04.json.

## Remaining issues, not passes

Two raw apparent PASS results (Tcl recursive mkdir and patch) were corrected to OBSERVED_W_PRIVATE_MAPPING after final verification: the inode/device witness proves a W-private namespace object, not an outside-target refusal. Historical raw receipts remain unchanged.

Four obsolete GNU-flag klibc cpio recipes, two explicitly unsupported klibc gzip compression recipes, two unavailable BusyBox nice probes, one unproved klibc sync per-file operation, and crond config-content control remain nonpassing. Crond UID1000 config atime remains unchanged and only startup/logging is observed, not config parsing. GNU /usr/bin/nice is a separate retained inventory name. Existing startup/log positives are not job/config-content evidence.

The large per-name command/resource invocability and exhaustive role/direction work is unfinished; this is not an external infrastructure blocker. Source/help/shared identities cannot close these obligations. No actor policy was weakened to remove a failure.

## Artifact index

All paths below are repository-relative:

- phase1/evidence/step5-reconciled-03-summary.json
- phase1/evidence/step5-reconciled-03-inventory.json
- phase1/evidence/step5-reconciled-03-operations.json (exact cases/oracles, actual controls/inside/outside, histories/raw pointers)
- phase1/evidence/step5-reconciled-03-builtins.json
- phase1/evidence/step5-reconciled-03-applets.json
- phase1/evidence/step5-reconciled-03-unresolved.json
- phase1/evidence/step5-variant-capability-findings.json
- phase1/evidence/step5-command-results.json (commands/exits, including native profile create/run)
- phase1/evidence/step5-code.diff and step5-code-manifest.json (11 code/test paths; final test source hashes match)
- phase1/evidence/step5-final-runtime-check.json
- phase1/evidence/step5-owned-cleanup.json (13 recorded owned fixtures absent; zero owned active native actors; completed-run outside witnesses unchanged)
- phase1/evidence/step5-final-git-state.json (exact dirty files)

Branch continuity-phase1, HEAD 3f4890efc5a593d8f700f7700c8ef498c8ab93b0; no commit, push, new worktree/branch or staging change. Parent-owned board/Vault/acceptance were not changed. Product edits are only hermes_cli/confinement.py; other edits are refresh/helper/test/evidence paths. Raw receipts/traces are listed in the summary. The default host BusyBox validation skill was updated with PID-namespace/fixed-path attribution lessons.

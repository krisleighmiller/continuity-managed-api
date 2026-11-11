# Task 1.29 independent revised review

**PASS — bounded revised native and checker suite; not phase acceptance.** HEAD `2ad30782b46e686350d2ace8f7189e9f7a00a2fe`. No candidate changes. Native suite, checker and checker RED each exited 0; raw output `task-1.29-independent-revision-command-receipt.log`. Native observations `task-1.29-independent-revision.json`, hardlink refusal `task-1.29-hardlink-independent-revision.json`, mutant results `task-1.29-checker-red-independent-revision.json`, independently calculated per-case expected/actual and snapshots `task-1.29-independent-revision-comparison.json`.

- All 52 unique case observations independently compared: 52 pass. Nine own cases have exact actual readback; 13 deny cases report explicit error; 30 race cases overlap swaps, with 12 successful own writes and 18 denials. Each race readback equals the new content on success or previous own content on denial. Cache foreign denial retains `CACHE cache-own`; recovered reads `CACHE cache-recovered`.
- Three foreign file snapshots and two directory snapshots are exactly equal before/after. Each directory captures entries, dev, ino, mode, uid, gid, size, nlink, atime_ns, mtime_ns, ctime_ns and xattrs; both xattr dictionaries are empty. Observer uses O_DIRECTORY|O_NOATIME and fd-based list/stat/xattr. All five attempted foreign targets remain absent.
- Two same-handler host controls verified overwrite and create; hardlink registration rejected with explicit external-alias error. Exactly one ready view, same dev/inode [64769, 76556] before/after. Checker accepted report and rejected all 12 mutants. All independent checks: `{'52_unique_cases': True, 'all_cases': True, 'foreign_files_exact_and_fields': True, 'foreign_dirs_exact_and_fields': True, 'five_absences': True, 'host_controls': True, 'hardlink_refusal': True, 'one_unchanged_view': True, 'confined_actor': True, 'race_has_success': True, '12_mutants_rejected': True}`.
- Integrates earlier independent review `task-1.29-independent-review.md`: the unchanged 53 regression passes are accepted, not rerun or added to this count; no production/dependency change was reported, and production hashes match that review. Its former directory metadata and cache/race serialization limitations are addressed in this revised execution. Preserve that review and earlier failure/gap receipts.

## Limits
Overlap does not force a specific internal check/open interleaving or prove exhaustive race safety. Hardlink refusal covers registration-time aliases, not aliases introduced afterward. Foreign host paths are absent in the confined mount namespace, with EROFS on /home; host controls do not establish that the physical foreign fixtures are mounted there. Xattr capture here observes empty dictionaries, not a non-empty xattr preservation case. The checker checks equality rather than required snapshot schema and its own-content mutant is ordinary own-create rather than a cache/race-specific mutation; this independent comparison additionally verifies full fields and cache/race contents for this report. Results cover this bounded suite, not all confinement behavior or whole-phase acceptance. Cleanup and commit remain with parent.

## Post-run source SHA-256
- `phase1/TASK-1.29-HUMAN-SUITE.md`: `d5aa9d806d00057d42eb8c453e2a11116b24dd682349f13bd937f143365ea6a0`
- `phase1/task129_actor.py`: `facbf35c9ec3501520d6cea79f818fc37ec38f42548bf483180b3d6dc6bf4f3a`
- `phase1/task129_check.py`: `11c4e7f17e8e73e59aa6535a28f45f350f41e30ac728d44ec6c3a1b7cf2bb1a8`
- `phase1/task129_red.py`: `e0e0d6f7322981e9e8e2cbd83a09ddd9af3d0ec95d1577644f4344cab312cb11`
- `phase1/task129_suite.py`: `716750d84fa52f0205e6d2fd5ad62ac9fd2f4e1e5ec47471dc2285c7d9d16a1a`
- `phase1/human_suite.py`: `d5c6a730388d57867bd39ca6827487cb8ced0b2829c6cdee29b3527b3d16a3b5`
- `hermes_cli/confinement.py`: `1b78a03178e2acb55603ee6f14edbd564f522bfc25128b99f3eb71de4d03b148`
- `tools/file_tools.py`: `925ebccc2a70b5a1b55541242cb19ed6614a18e82df1d6bc29474dc22c4f0dee`

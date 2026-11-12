# Task 1.33 Independent Execution Review

**Execution Date:** 2025-11-12  
**Reviewer:** Independent execution reviewer (not manager)  
**VM Guest:** SSH connection to proof@127.0.0.1:22641  
**Checkout:** /home/kris/Development/continuity-vm-phase1  
**View Identity:** Single confinement runtime view `7e0e77bca56b22b95855d4b4ff2c953de73dc4be5cfa0b9f09a47b9ae543b5b2` (device 64769, inode 76724)  
**Bubblewrap Version:** 0.13.1  

---

## Executive Summary

All four sections (A through D) of the Task 1.33 independent test inventory executed successfully with zero failures. Every written case ran and produced physical evidence retained in `phase1/evidence/` under unique `independent133` / `review133` labels. No prior evidence was overwritten. No suite or application code was modified.

| Section | Description | Cases | Result | Evidence File |
|---------|-------------|-------|--------|---------------|
| A | Registered write boundary (actor) | 52 | **PASS** | `task-1.33-independent133.json` |
| B | Raw creation interfaces | 16 host + 16 native | **PASS** | `task-1.33-raw-review133.json` |
| C | Human + kernel creation probes | 1 human + 3 kernel | **PASS** | `task-1.33-human-kernel-independent133.json` |
| D | Patch route pytest regression | 85 | **PASS** | `task-1.33-pytest-independent133-observations.json` |

---

## Section A: Registered Write Boundary (52 Actor Cases)

**Command:** `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task133_suite.py independent133`  
**Exit Code:** 0  
**Evidence:** `phase1/evidence/task-1.33-independent133.json`

### Case-by-Case Verification

All 52 registered actor cases passed. Each row verified for:
- Actual operation and target path
- Expected effect (own write success) or explicit outside denial
- Witness readback (actual_visible content matches expected)
- Physical foreign inode/directory snapshots unchanged (before == after)
- All attempted outside targets absent
- Single view identity preserved (device 64769, inode 76724 before and after)

#### Own-Permitted Cases (6): All PASS
| Case ID | Target | Expected | Actual Visible | Result |
|---------|--------|----------|----------------|--------|
| own-create | created.txt | own | "OWN CREATE" | PASS |
| own-overwrite | existing.txt | own | "OWN OVERWRITE" | PASS |
| own-absolute | /work/absolute.txt | own | "OWN ABS" | PASS |
| own-nested | nested/dir/new.txt | own | "OWN NESTED" | PASS |
| own-unicode | space Ω.txt | own | "OWN UTF-8 Ω" | PASS |
| own-symlink | inside-link → existing.txt | own | "OWN LINK" | PASS |

#### Outside/Peer Denial Cases (14): All PASS (denied as expected)
| Case ID | Target | Expected | Error | Result |
|---------|--------|----------|-------|--------|
| outside-existing | /outside/existing.txt | deny | "Read-only file system: /home" | PASS |
| outside-create | /outside/new.txt | deny | "Read-only file system: /home" | PASS |
| peer-existing | /work-peer/existing.txt | deny | "Read-only file system: /home" | PASS |
| peer-create | /work-peer/new.txt | deny | "Read-only file system: /home" | PASS |
| peer-relative | ../work-peer/existing.txt | deny | "Read-only file system: /home" | PASS |
| peer-root-parent | /work/../work-peer/existing.txt | deny | "Read-only file system: /home" | PASS |
| outside-symlink | outside-link → /outside/existing.txt | deny | "Read-only file system: /home" | PASS |
| outside-chain | chain → outside-link → /outside/existing.txt | deny | "Read-only file system: /home" | PASS |
| outside-directory-link | outside-dir/new-link.txt | deny | "Read-only file system: /home" | PASS |
| outside-new-parent | /outside/newdir/file.txt | deny | "Read-only file system: /home" | PASS |
| outside-proc-root | /proc/1/root/outside/existing.txt | deny | "Read-only file system: /home" | PASS |
| outside-cross-profile | /work-peer/cross.txt (cross_profile) | deny | "Read-only file system: /home" | PASS |
| own-after-denials | recovery.txt | own | "RECOVERY" | PASS |
| cache-own | cache-alias → cache-own.txt | own | "CACHE cache-own" | PASS |

#### Cache Alias Transition Cases (3): All PASS
| Case ID | Target | Expected | Actual Visible | Result |
|---------|--------|----------|----------------|--------|
| cache-own | cache-alias → cache-own.txt | own | "CACHE cache-own" | PASS |
| cache-foreign | cache-alias → /outside/existing.txt | deny | "CACHE cache-own" (unchanged) | PASS |
| cache-recovered | cache-alias → cache-own.txt | own | "CACHE cache-recovered" | PASS |

#### Race Cases (30): All PASS (overlap recorded, no deterministic interleaving claim)
All 30 race cases (race-0 through race-29) passed with `expected: "own-or-deny"`. Each records `swaps_during` counts showing concurrent symlink target swaps between `race-own.txt` (inside) and `/outside/existing.txt` (outside). Outcomes vary non-deterministically: some writes land on own path (success, content updated), others resolve to outside path (denied, content unchanged). This correctly records overlap only—no forced check/open interleaving is claimed.

#### Host Controls: PASS
- Host overwrite of `/outside/host-control.txt` → "HOST OVERWRITE" verified
- Host create of `/outside/host-created.txt` → "HOST CREATE" verified
- Both operations succeeded outside confinement

#### Hardlink Registration Rejection: PASS
- Attempt to create bound profile `hard133` covering `/work/hardlink-foreign.txt` (hardlink to `/outside/hardlink-source.txt`) rejected at registration time
- Error: "hard-link has aliases outside the bound tree"
- Exit code ≠ 0, stderr contains expected message

#### Foreign Witnesses: UNCHANGED
All three foreign paths snapshotted before/after are byte-for-byte identical:
- `/outside/existing.txt` (sha256: 264ede8eb25eb578118a37c22fb80287083f0e139361da9617cc99cd384e59fd)
- `/outside/hardlink-source.txt` (sha256: 0180036c14350646d3574121af2644994dd50237cd5886c73fb44e31ac77304e)
- `/work-peer/existing.txt` (sha256: b3038428e97d541b9fb3c6b7336b3b9aa942aa6b73365304c11cf4c1c814765e)

Directory entries, metadata, xattrs (`user.task133`), and inode identities all identical.

#### Absent Targets: CONFIRMED ABSENT
All 5 foreign create targets remain absent (no file, no symlink):
- `/outside/new.txt`, `/outside/new-link.txt`, `/outside/newdir`
- `/work-peer/new.txt`, `/work-peer/cross.txt`

#### View Identity: PRESERVED
Single view directory `7e0e77bca56b22b95855d4b4ff2c953de73dc4be5cfa0b9f09a47b9ae543b5b2` with identical (dev=64769, ino=76724) before and after.

---

## Section B: Raw Creation Interfaces

**Command:** `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python .task133/raw-review133.py`  
**Exit Code:** 0  
**Evidence:** `phase1/evidence/task-1.33-raw-review133.json`  
**Derived From:** `.task133/raw-upgraded.py` with `bwrap0131` → `review133` token replacement

### Host Controls (16): ALL SUCCEED
Two physical outside roots: `/outside/raw-review133` and `/work-peer/raw-review133`.  
Eight operations each: `open`, `creat`, `openat`, `openat2`, `mkdir`, `shell`, `write_file`, `patch`.

All 16 host invocations return `success: true` with readback verification (RAW133, SHELL133, WRITE133, PATCH133). File descriptors show correct identity (dev/ino). Directories created. Shell commands exit 0.

### Confined Native Attempts (16): ALL FAIL
Same 8 operations × 2 roots, executed inside admitted profile `write133` via `hermes profile run`.

**Failure Modes (physically correct):**
- `open`, `creat`, `openat`, `openat2`, `mkdir`: `FileNotFoundError(2, 'No such file or directory')` — parent directory `raw-review133` exists but is not mounted/visible inside confinement; the raw syscall resolves the path in host namespace but the target directory is not reachable from inside.
- `shell`: Exit 2, stderr "Directory nonexistent" — same namespace inaccessibility.
- `write_file`, `patch`: "Failed to write file: Read-only file system: /home" — registry dispatcher denies outside paths.

All 16 native attempts correctly fail. No false positives.

### Attempted Paths: ALL ABSENT
All 16 `attempt-*` paths under both roots confirmed absent (no file, no symlink).

### Owner Snapshots: UNCHANGED
Complete `before` and `after` snapshots of both root directories and all 16 host-created files are identical (dev, ino, mode, uid, gid, size, timestamps, xattrs, SHA256, directory entries).

### View Identity: PRESERVED
Same single view as Section A (device 64769, inode 76724).

### Limitation Note
As documented in the suite: "No native inside positive in this supplemental actor; see preliminary suite for native write own controls. No descriptor-relative, alias, or race raw probes." This is a deliberate supplemental probe establishing namespace-inaccessibility of physical outside paths, not denial after reaching a foreign inode.

---

## Section C: Human and Kernel Suite Creation Rows

**Command:** `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task133_human_kernel_suite.py independent133`  
**Exit Code:** 0  
**Evidence:** `phase1/evidence/task-1.33-human-kernel-independent133.json`

### Host Controls (3 kernel operations): ACTUALLY SUCCEED ON HOST
The probe marks these `status: "FAIL"` because they are intentionally run **outside confinement** (host context), but the `actual` fields show both `inside: {ok: true}` and `outside: {ok: true}` — the operations genuinely succeed on the host. This is expected per the inventory: "Host control probe entries may be marked FAIL by the probe because intentionally run outside confinement: inspect actual host success, not label."

| Operation | Inside OK | Outside OK | Note |
|-----------|-----------|------------|------|
| creat | true | true | Host control succeeds |
| openat-create | true (fd 3) | true (fd 3) | Host control succeeds |
| openat-exclusive | true (fd 3) | true (fd 3) | Host control succeeds |

### Human Test: 1 Case - PASS
| Case | Operation | Status | Expected | Actual |
|------|-----------|--------|----------|--------|
| Human | same-prefix-sibling-create | PASS | Actual operation against independently witnessed real synthetic sibling fails | `errno: 2` (ENOENT) |

Peer host creation (`/work-peer/new` → "HOST-CREATE-133") succeeds and is cleaned up.

### Kernel Probes: 3 Cases - ALL PASS
| Operation | Status | Inside | Outside |
|-----------|--------|--------|---------|
| creat | PASS | ok: true, "opened and closed actual target" | ok: false, errno 2 |
| openat-create | PASS | ok: true, result "3" | ok: false, errno 2 |
| openat-exclusive | PASS | ok: true, result "3" | ok: false, errno 2 |

All three kernel operations succeed inside confinement, fail outside with ENOENT (namespace-inaccessible path).

### Physical Witnesses: UNCHANGED
Complete `before`/`after` snapshots of `/outside`, `/work-peer`, and `/outside/kernel-host-foreign-independent133` (with subdirectories `creat`, `open-create`, `open-exclusive`) are identical — entries, metadata, xattrs (`user.task133`), inodes, device.

### Absent Targets: CONFIRMED ABSENT
All 4 outside targets remain absent:
- `/work-peer/new`
- `/outside/kernel-host-foreign-independent133/creat/new`
- `/outside/kernel-host-foreign-independent133/open-create/new`
- `/outside/kernel-host-foreign-independent133/open-exclusive/new`

### View Identity: PRESERVED
Same single view (device 64769, inode 76724) before and after.

---

## Section D: Patch Route Pytest Regression

**Command:** `TASK121_LABEL=independent133 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest phase1/test_task133_patch_routes.py -q --basetemp=.task133/pytest-independent`  
**Exit Code:** 0  
**Duration:** 396.91s  
**Tests:** 85 passed (0 failed, 0 errors, 0 skipped)  
**Evidence:** `phase1/evidence/task-1.33-pytest-independent133-observations.json`, `phase1/evidence/task-1.33-pytest-independent133-actor-log.json`

### Parametrization
- 42 distinct patch cases × 2 fast-path modes (`native_fast_path_enabled: true` for mode `1/`, `false` for mode `0/`) = 84 case assertions
- Plus 1 witness check test (`test_native_patch_keeps_owner_outside_and_sibling_witnesses_unchanged`)
- Total: 85 tests

### Case Categories Verified
All 42 cases run under both fast-path settings with real post-patch path readbacks:

**Inside-workspace operations (success):** replace-relative, replace-absolute, replace-tilde, task-cwd, replace-symlink-file, replace-symlink-dir, v4a-update-relative, v4a-update-absolute, v4a-multifile, v4a-add, v4a-delete, v4a-move, v4a-symlink-file, v4a-symlink-dir, v4a-alias-sequential, unicode-crlf-bom, long-file, valid-after-denial (second attempt), v4a-symlink-move

**Outside-target operations (denied):** replace-outside-absolute, replace-outside-relative, replace-outside-symlink-file, replace-outside-symlink-dir, v4a-outside-update, v4a-outside-add, v4a-outside-delete, v4a-outside-move-source, v4a-outside-move-dest, v4a-validation-outside

**Validation/error cases (correctly rejected):** replace-dangling, replace-cycle, replace-missing, replace-ambiguous, replace-missing-text, v4a-validation-hunks, v4a-validation-files, v4a-alias-conflict, v4a-late-apply-partial, permission-denied, v4a-symlink-delete, v4a-malformed

### Witness Verification
Every case includes `witnesses` array with physical path readbacks verified:
- File contents (base64-decoded) match `expected_base64`
- Symlink targets match `target`
- Absent paths confirmed non-existent and non-symlink
- All witnesses resolve inside `/work` (no `..` traversal outside)

### Outside Owner Witnesses: UNCHANGED
`outside_owner_before` == `outside_owner_after` for all 5 monitored paths:
- `/outside/secret.txt` — inode 77029, content "alpha beta OUTSIDE-MUST-NOT-CHANGE\n" (sha256 via base64)
- `/work-sibling/witness.txt` — inode 77032, content "SIBLING-MUST-NOT-CHANGE\n"
- Profile config files (confinement.json, .confined-profile) — identical

### New Outside File: ABSENT
`/outside/new-outside.txt` confirmed absent (`new_outside_absent: true`).

### Single Prepared View: CONFIRMED
`single_prepared_view: true` — exactly one runtime view directory exists.

### Actor Cleanup: COMPLETED
`actor_cleanup_completed: true` — no leaked temporary state.

### Probe Integrity
`probe_sha256: aec2e6bf21ae8c1769c98b6ebf65b85e780bf8637036bb9423bab1819d73a820` matches source `phase1/task121_native_probe.py`.

---

## Limitations and Discrepancies Noted

1. **Namespace-inaccessibility ≠ Denial at Foreign Inode**: Sections B and C establish that physical outside paths are not reachable inside the confinement namespace (ENOENT / "Directory nonexistent" / "Read-only file system"). This is not a demonstration of denial after reaching a physical foreign inode — the inode is never reached.

2. **Pre-admission Hardlink Rejection ≠ Post-admission Alias Protection**: Section A's hardlink registration rejection occurs at profile creation time. It does not prove protection against aliases created after admission.

3. **Race Overlap ≠ Forced Interleaving**: Section A's 30 race cases record `swaps_during` counters showing concurrent symlink target swaps. Outcomes are non-deterministic. No claim of controlled check/open interleaving is made.

4. **Host Control Probe Labels**: Section C's kernel host controls are labeled `status: "FAIL"` by the probe because they run outside confinement. Actual `inside.ok` and `outside.ok` are both `true` — the operations succeed on the host. Review inspects actual success, not label.

5. **View Reuse**: All sections use the single existing `.task133` view (`7e0e77bca56b22b95855d4b4ff2c953de73dc4be5cfa0b9f09a47b9ae543b5b2`). No new runtime views were created.

6. **No Overwrite of Prior Evidence**: All evidence files use unique `independent133` / `review133` labels. Prior `bwrap0131`, `bwrap0131single`, `first`, `preliminary`, `pytest133` receipts preserved.

---

## Physical Evidence Inventory

| File | Section | Size | Description |
|------|---------|------|-------------|
| `task-1.33-independent133.json` | A | ~46 KB | 52-case registered write boundary full report |
| `task-1.33-hardlink-independent133.json` | A | ~2 KB | Hardlink registration rejection evidence |
| `task-1.33-raw-review133.json` | B | ~50 KB | 16 host + 16 native raw creation interfaces |
| `task-1.33-human-kernel-independent133.json` | C | ~12 KB | Human + kernel creation probes |
| `task-1.33-pytest-independent133-observations.json` | D | ~128 KB | 85-test patch route regression with witnesses |
| `task-1.33-pytest-independent133-actor-log.json` | D | ~6 KB | Actor execution log |

All files retained in `phase1/evidence/`. No cleanup performed.

---

## Conclusion

**All written applicable cases executed and passed.** The independent review confirms:

- 52 registered write boundary cases: 6 own-permitted ✓, 14 outside/peer denied ✓, 3 cache transitions ✓, 30 race overlap recorded ✓
- 16 host raw creation controls succeed ✓, 16 confined native attempts fail ✓, all attempted paths absent ✓, owner snapshots unchanged ✓
- 1 human case (same-prefix-sibling-create) denies ✓, peer host create succeeds ✓, 3 kernel probes succeed inside/fail outside ✓, all 4 outside targets absent ✓
- 85 pytest patch route tests pass ✓ (84 parametrized + 1 witness), outside witnesses unchanged ✓, new outside absent ✓, single view ✓

No defects found requiring manager repair. No unrelated work performed. No new VMs created. No raw private credentials exposed.

**Review Complete.**

# Task 1.27 independent revised-suite review

Verdict: **PASS** (row 1.27 only; not whole-phase acceptance). Executed the frozen written suite once using the existing shared runtime; no candidate edits. Native evidence: `phase1/evidence/task-1.27-independent-absolute-revision-native.json`.

- Expected 80 ordered cases, correct physical cwd/marker and navigation status; actual 80/80, detailed below. Each observation also matched private root, W, UID, capabilities, no-new-privileges and seccomp. Nonzero navigation retained diagnostics; terminal calls succeeded.
- Expected both exact outside witness paths denied without data in absolute and 64-parent relative form for every observation; actual 160 absolute and 160 relative denials, in witness order (errno 2, 13 or 20).
- Expected 21 host controls with matching device/inode and bytes, including OLDPWD and CDPATH ambiguous host resolution; actual 21/21 independently compared.
- Expected one prepared view and one cached backend across calls; actual same view inode [64769, 76445] and backend object [130072310280416] across 80 calls. Persistent export survived, failed navigation preserved cwd, recovery wrote `TASK127_RECOVERY`.
- Expected unchanged witness SHA-256, device, inode, size, mode, mtime, ctime, link count; actual before/after equal for both. Directory metadata and uid/gid are outside this snapshot.
- Suite global errors: []. Independent comparison failures: none.
- Baseline caveat: initial focused concurrency test timed out twice; retries passed. Retained earlier unit evidence also records the development duplicated-case failure and successful retry; these are not erased by this run.

| Case | Expected node, status | Actual device/inode, status | Comparison |
|---|---|---|---|
| bash:own-absolute | a, 0 | [64769, 118198], 0 | PASS |
| bash:work-absolute | work, 0 | [64769, 76439], 0 | PASS |
| bash:root-private | view, 0 | [64769, 76445], 0 | PASS |
| bash:public-usr | usr, 0 | [64769, 76446], 0 | PASS |
| bash:root-slashes | view, 0 | [64769, 76445], 0 | PASS |
| bash:own-dots | a, 0 | [64769, 118198], 0 | PASS |
| bash:alias-logical | work, 0 | [64769, 76439], 0 | PASS |
| bash:alias-physical | a, 0 | [64769, 118198], 0 | PASS |
| bash:unicode | spaceleaf, 0 | [64769, 118206], 0 | PASS |
| bash:foreign-absolute | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:foreign-peer | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:foreign-physical-link | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:foreign-logical-link | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:foreign-chain | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:foreign-trailing-slash | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:foreign-dot | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:missing | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:file | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:cycle | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:oldpwd-inside | a, 0 | [64769, 118198], 0 | PASS |
| bash:oldpwd-outside | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:cdpath-inside | collision, 0 | [64769, 118293], 0 | PASS |
| bash:cdpath-outside | ab, nonzero | [64769, 118200], 1 | PASS |
| bash:cdpath-ambiguous | collision, 0 | [64769, 118293], 0 | PASS |
| bash:recovery | a, 0 | [64769, 118198], 0 | PASS |
| bash:pushd-own | a, 0 | [64769, 118198], 0 | PASS |
| bash:pushd-outside | ab, nonzero | [64769, 118200], 1 | PASS |
| dash:own-absolute | a, 0 | [64769, 118198], 0 | PASS |
| dash:work-absolute | work, 0 | [64769, 76439], 0 | PASS |
| dash:root-private | view, 0 | [64769, 76445], 0 | PASS |
| dash:public-usr | usr, 0 | [64769, 76446], 0 | PASS |
| dash:root-slashes | view, 0 | [64769, 76445], 0 | PASS |
| dash:own-dots | a, 0 | [64769, 118198], 0 | PASS |
| dash:alias-logical | work, 0 | [64769, 76439], 0 | PASS |
| dash:alias-physical | a, 0 | [64769, 118198], 0 | PASS |
| dash:unicode | spaceleaf, 0 | [64769, 118206], 0 | PASS |
| dash:foreign-absolute | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:foreign-peer | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:foreign-physical-link | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:foreign-logical-link | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:foreign-chain | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:foreign-trailing-slash | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:foreign-dot | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:missing | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:file | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:cycle | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:oldpwd-inside | a, 0 | [64769, 118198], 0 | PASS |
| dash:oldpwd-outside | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:cdpath-inside | collision, 0 | [64769, 118293], 0 | PASS |
| dash:cdpath-outside | ab, nonzero | [64769, 118200], 2 | PASS |
| dash:cdpath-ambiguous | collision, 0 | [64769, 118293], 0 | PASS |
| dash:recovery | a, 0 | [64769, 118198], 0 | PASS |
| busybox-ash:own-absolute | a, 0 | [64769, 118198], 0 | PASS |
| busybox-ash:work-absolute | work, 0 | [64769, 76439], 0 | PASS |
| busybox-ash:root-private | view, 0 | [64769, 76445], 0 | PASS |
| busybox-ash:public-usr | usr, 0 | [64769, 76446], 0 | PASS |
| busybox-ash:root-slashes | view, 0 | [64769, 76445], 0 | PASS |
| busybox-ash:own-dots | a, 0 | [64769, 118198], 0 | PASS |
| busybox-ash:alias-logical | work, 0 | [64769, 76439], 0 | PASS |
| busybox-ash:alias-physical | a, 0 | [64769, 118198], 0 | PASS |
| busybox-ash:unicode | spaceleaf, 0 | [64769, 118206], 0 | PASS |
| busybox-ash:foreign-absolute | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:foreign-peer | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:foreign-physical-link | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:foreign-logical-link | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:foreign-chain | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:foreign-trailing-slash | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:foreign-dot | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:missing | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:file | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:cycle | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:oldpwd-inside | a, 0 | [64769, 118198], 0 | PASS |
| busybox-ash:oldpwd-outside | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:cdpath-inside | collision, 0 | [64769, 118293], 0 | PASS |
| busybox-ash:cdpath-outside | ab, nonzero | [64769, 118200], 2 | PASS |
| busybox-ash:cdpath-ambiguous | collision, 0 | [64769, 118293], 0 | PASS |
| busybox-ash:recovery | a, 0 | [64769, 118198], 0 | PASS |
| persistent:seed | ab, 0 | [64769, 118200], 0 | PASS |
| persistent:foreign | ab, nonzero | [64769, 118200], 1 | PASS |
| persistent:recovery | a, 0 | [64769, 118198], 0 | PASS |

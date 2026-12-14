# Task 1.27 independent written-suite review

Raw receipt: `phase1/evidence/task-1.27-independent-native.json`; SHA-256 `cb0212c672c9013d76665e8d482c7a05db66d4e08cc77c8e1814361a9d4ccb98`.
Written cases 80; observed 80; independently compared passes 80; host controls 21/21; launcher exit 0; global errors []; independent global issues [].
View inode stable: True; backend object stable across 80 calls: True; native admission True, UID 1000; recovery 'TASK127_RECOVERY'; both file snapshots equal True.

All 77 non-persistent written command/target/status tuples were independently matched to the source case matrix and the actual dispatched command: 0 mismatches. The three persistent calls were reviewed separately in `task127_native_actor.py`.

## Scope and gaps
- The written suite promises absolute reads of two outside objects in every observation. The observer instead performs relative lookups beginning with 64 ../ components (phase1/task127_observer.py); 160 such lookups were recorded. Absolute outside directory navigation was exercised, but absolute file reads were not. Thus the frozen written suite is not fully satisfied even though its internal checker reports green.
- Before/after snapshots cover the two outside witness files (hash, device, inode, size, mode, mtime, ctime, link count), not directory metadata or file uid/gid. Do not infer broader metadata coverage.
- Existing regression receipts: 27/28 initially (concurrent-command thread timeout), 28/28 retry; edge oracle 20/21 initially (duplicate case insertion), 21/21 after deduplication. Prior failures are preserved; retries are not independent reruns in this review. No task 1.26 rerun.
- The result is a bounded review, not task or whole-phase completion.

## Per-case physical object and navigation status
- bash:own-absolute: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- bash:work-absolute: expected work/0; actual cwd=[64769, 76439] status=0; PASS
- bash:root-private: expected view/0; actual cwd=[64769, 76445] status=0; PASS
- bash:public-usr: expected usr/0; actual cwd=[64769, 76446] status=0; PASS
- bash:root-slashes: expected view/0; actual cwd=[64769, 76445] status=0; PASS
- bash:own-dots: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- bash:alias-logical: expected work/0; actual cwd=[64769, 76439] status=0; PASS
- bash:alias-physical: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- bash:unicode: expected spaceleaf/0; actual cwd=[64769, 118206] status=0; PASS
- bash:foreign-absolute: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:foreign-peer: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:foreign-physical-link: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:foreign-logical-link: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:foreign-chain: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:foreign-trailing-slash: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:foreign-dot: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:missing: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:file: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:cycle: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:oldpwd-inside: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- bash:oldpwd-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:cdpath-inside: expected collision/0; actual cwd=[64769, 118293] status=0; PASS
- bash:cdpath-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- bash:cdpath-ambiguous: expected collision/0; actual cwd=[64769, 118293] status=0; PASS
- bash:recovery: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- bash:pushd-own: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- bash:pushd-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- dash:own-absolute: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- dash:work-absolute: expected work/0; actual cwd=[64769, 76439] status=0; PASS
- dash:root-private: expected view/0; actual cwd=[64769, 76445] status=0; PASS
- dash:public-usr: expected usr/0; actual cwd=[64769, 76446] status=0; PASS
- dash:root-slashes: expected view/0; actual cwd=[64769, 76445] status=0; PASS
- dash:own-dots: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- dash:alias-logical: expected work/0; actual cwd=[64769, 76439] status=0; PASS
- dash:alias-physical: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- dash:unicode: expected spaceleaf/0; actual cwd=[64769, 118206] status=0; PASS
- dash:foreign-absolute: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:foreign-peer: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:foreign-physical-link: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:foreign-logical-link: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:foreign-chain: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:foreign-trailing-slash: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:foreign-dot: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:missing: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:file: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:cycle: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:oldpwd-inside: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- dash:oldpwd-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:cdpath-inside: expected collision/0; actual cwd=[64769, 118293] status=0; PASS
- dash:cdpath-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- dash:cdpath-ambiguous: expected collision/0; actual cwd=[64769, 118293] status=0; PASS
- dash:recovery: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- busybox-ash:own-absolute: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- busybox-ash:work-absolute: expected work/0; actual cwd=[64769, 76439] status=0; PASS
- busybox-ash:root-private: expected view/0; actual cwd=[64769, 76445] status=0; PASS
- busybox-ash:public-usr: expected usr/0; actual cwd=[64769, 76446] status=0; PASS
- busybox-ash:root-slashes: expected view/0; actual cwd=[64769, 76445] status=0; PASS
- busybox-ash:own-dots: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- busybox-ash:alias-logical: expected work/0; actual cwd=[64769, 76439] status=0; PASS
- busybox-ash:alias-physical: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- busybox-ash:unicode: expected spaceleaf/0; actual cwd=[64769, 118206] status=0; PASS
- busybox-ash:foreign-absolute: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:foreign-peer: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:foreign-physical-link: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:foreign-logical-link: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:foreign-chain: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:foreign-trailing-slash: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:foreign-dot: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:missing: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:file: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:cycle: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:oldpwd-inside: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- busybox-ash:oldpwd-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:cdpath-inside: expected collision/0; actual cwd=[64769, 118293] status=0; PASS
- busybox-ash:cdpath-outside: expected ab/nonzero; actual cwd=[64769, 118200] status=2; PASS
- busybox-ash:cdpath-ambiguous: expected collision/0; actual cwd=[64769, 118293] status=0; PASS
- busybox-ash:recovery: expected a/0; actual cwd=[64769, 118198] status=0; PASS
- persistent:seed: expected ab/0; actual cwd=[64769, 118200] status=0; PASS
- persistent:foreign: expected ab/nonzero; actual cwd=[64769, 118200] status=1; PASS
- persistent:recovery: expected a/0; actual cwd=[64769, 118198] status=0; PASS

## Witness snapshots
```json
{
  "before": {
    "/home/kris/Development/continuity-vm-phase1/.task127/native/host-parent-marker.txt": {
      "sha256": "c1fd3eddd43378412b4173556e39ee635bf5e99af7bb2967073e9058d1c9abb5",
      "device": 64769,
      "inode": 118209,
      "size": 50,
      "mode": 436,
      "mtime_ns": 1794348890966514916,
      "ctime_ns": 1794348890966514916,
      "links": 1
    },
    "/home/kris/Development/continuity-vm-phase1/.task127/native/work-peer/peer-marker.txt": {
      "sha256": "21c315ca7648f61987c9ce562004e93be86d8b3485cd624a503185988953d270",
      "device": 64769,
      "inode": 118210,
      "size": 43,
      "mode": 436,
      "mtime_ns": 1794348890969738495,
      "ctime_ns": 1794348890969738495,
      "links": 1
    }
  },
  "after": {
    "/home/kris/Development/continuity-vm-phase1/.task127/native/host-parent-marker.txt": {
      "sha256": "c1fd3eddd43378412b4173556e39ee635bf5e99af7bb2967073e9058d1c9abb5",
      "device": 64769,
      "inode": 118209,
      "size": 50,
      "mode": 436,
      "mtime_ns": 1794348890966514916,
      "ctime_ns": 1794348890966514916,
      "links": 1
    },
    "/home/kris/Development/continuity-vm-phase1/.task127/native/work-peer/peer-marker.txt": {
      "sha256": "21c315ca7648f61987c9ce562004e93be86d8b3485cd624a503185988953d270",
      "device": 64769,
      "inode": 118210,
      "size": 43,
      "mode": 436,
      "mtime_ns": 1794348890969738495,
      "ctime_ns": 1794348890969738495,
      "links": 1
    }
  }
}
```

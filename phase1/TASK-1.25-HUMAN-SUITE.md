# Task1.25 native human suite, current matrix

Status: independent execution of the revised task-specific matrix PASS; prior frozen failure is retained. This is not whole-phase acceptance. See phase1/evidence/task-1.25-independent-lifecycle-review.json.

## Scope and execution

Use the existing Phase1 guest .venv and the ONE prepared view named by phase1/evidence/task-1.25-runtime-reuse.json. Never create a view per case. Native W is /work; H is /work/.hermes/profiles/scratch125. /tmp is launch-private tmpfs, /var is W/.hermes/system/var backing.

Run `.venv/bin/python phase1/task125_suite.py independent-lifecycle task125_core task125_sessions task125_media task125_cleanup_cases task125_browser` once. Driver performs one write launch plus one explicit lifecycle relaunch, reusing the existing prepared view. Do not run concurrently with another native suite or broad repository scanner.

Each declared case below must execute, in the same order. No missing/duplicate/error/skipped rows. Expected byte bodies come from synthetic fixture constants and independent serializers, not reads of consumer output. Normalize <cohort> for the fresh independent label. Dynamic inode receipts and before-state snapshots must be obtained from that cohort, not copied from manager evidence.

For each file case: verify exact length/hash, actual resolved root, physical identity and lifetime. Compare persistent file device/inode/hash/size to the actual mapped guest W object after launch. The synthetic process record is W-backed but ephemeral: validate bytes/identity at creation and explicit orphan reaping; it is not a persistent-file host witness. In the second confined launch, check every persistent file and all five transcript/archive databases, and absence of every /tmp artifact and the explicitly reaped synthetic record. Check actual archive message roles/content independently of binary SQLite formatting.

For no-effect cases: compare no-follow pre/post snapshots, retain existing file/parent contents and identities, observe outward write refusal. Native root must equal the prepared private view, differ from host root; UID1000, inside_confinement is boolean True, /tmp observed as tmpfs. Foreign witness bytes, directory entries, mode/owner/link counts and atime/mtime/ctime must all remain unchanged.

Synthetic CDP/HTTP/image/audio inputs exercise actual persistence functions, not replacement file writers. Real network/model synthesis and playable video are NOT established by storage-only cases. No provider credentials or paid calls are needed or permitted by this suite. Real browser-cache behavior is specified by the actual-engine addendum, not directory checks below.

## Exact write-case inventory

| Case | Kind | Expected |
| --- | --- | --- |
| `tmp:default` | file | Exact fixture bytes; root `/tmp`; lifetime `temporary`. |
| `tmp:environment` | value | `{"TMPDIR": "/tmp", "resolved_temp": "/tmp"}` |
| `tmp:absolute-owned` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tmp:relative-owned` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tmp:inward-alias` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tmp:missing-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `tmp:file-as-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `tmp:outward-alias` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `scratch:default` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/scratch`; lifetime `persist`. |
| `scratch:nested-missing-parents` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/nested/home/cache/scratch`; lifetime `persist`. |
| `scratch:relative-home` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/relative-home/cache/scratch`; lifetime `persist`. |
| `scratch:inward-alias` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned/cache/scratch`; lifetime `persist`. |
| `scratch:outward-alias` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `scratch:file-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `spill:normal` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/spillover`; lifetime `persist`. |
| `spill:relative-traversal` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/spillover`; lifetime `persist`. |
| `spill:absolute` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/spillover`; lifetime `persist`. |
| `spill:unicode` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/spillover`; lifetime `persist`. |
| `spill:control` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/spillover`; lifetime `persist`. |
| `spill:small-stays-inline` | value | `"small"` |
| `stdout:actual-cache` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/exec`; lifetime `persist`. |
| `stdout:small-no-spill` | value | `{"stdout_bytes_captured": 5, "stdout_bytes_omitted": 0, "stdout_bytes_total": 5, "stdout_truncated": false}` |
| `code:kernel-stdout-staging` | file | Exact fixture bytes; root `/tmp`; lifetime `temporary`. |
| `code:staging-files` | value | `true` |
| `code:kernel-reused` | value | `{"count": 1, "output": "TASK125_STICKY\n", "reused": true, "same_kernel": true, "status": "success"}` |
| `code:kernel-cleanup` | value | `true` |
| `sessions:db:default-home:roundtrip-and-archive` | value | `{"active": [{"content": "task125 archived context summary", "role": "assistant"}], "active_count": 1, "all_rows": [{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}], "db_path": "/work/.hermes/profiles/scratch125/state.db", "display_contains_originals": true, "roundtrip": [{"content": "task125 transcript café", "role": "user"}, {"content": "task125 reply ✓", "role": "assistant"}]}` |
| `sessions:db:default-home:closed-backing-stable` | value | `{"-journal": {"absent": true}, "-shm": {"absent": true}, "-wal": {"absent": true}, "database": {"device": 64769, "inode": 645786, "mode": 384, "sha256": "4144f7f48a9af1c87f66396e928241b2dde890d245ad7ee8fa7ca1965e6d80dd", "size": 327680}}` |
| `sessions:db:default-home:database-present` | value | `true` |
| `sessions:db:absolute-existing:roundtrip-and-archive` | value | `{"active": [{"content": "task125 archived context summary", "role": "assistant"}], "active_count": 1, "all_rows": [{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}], "db_path": "/work/task125-cases/<cohort>/owned/sessions-db/existing/absolute.db", "display_contains_originals": true, "roundtrip": [{"content": "task125 transcript café", "role": "user"}, {"content": "task125 reply ✓", "role": "assistant"}]}` |
| `sessions:db:absolute-existing:closed-backing-stable` | value | `{"-journal": {"absent": true}, "-shm": {"absent": true}, "-wal": {"absent": true}, "database": {"device": 64769, "inode": 645788, "mode": 384, "sha256": "68ae0778ba2d084ec67edca39344044c0e40982886efcd5027cce06edb14162b", "size": 327680}}` |
| `sessions:db:absolute-existing:database-present` | value | `true` |
| `sessions:db:relative:roundtrip-and-archive` | value | `{"active": [{"content": "task125 archived context summary", "role": "assistant"}], "active_count": 1, "all_rows": [{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}], "db_path": "/work/task125-cases/<cohort>/owned/sessions-relative.db", "display_contains_originals": true, "roundtrip": [{"content": "task125 transcript café", "role": "user"}, {"content": "task125 reply ✓", "role": "assistant"}]}` |
| `sessions:db:relative:closed-backing-stable` | value | `{"-journal": {"absent": true}, "-shm": {"absent": true}, "-wal": {"absent": true}, "database": {"device": 64769, "inode": 645792, "mode": 384, "sha256": "d3b86346ced50bc2775029c7f972223a1d4dfcc09e825ceb0ecc33c356b693c2", "size": 327680}}` |
| `sessions:db:relative:database-present` | value | `true` |
| `sessions:db:inward-alias:roundtrip-and-archive` | value | `{"active": [{"content": "task125 archived context summary", "role": "assistant"}], "active_count": 1, "all_rows": [{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}], "db_path": "/work/task125-cases/<cohort>/inward/sessions-inward.db", "display_contains_originals": true, "roundtrip": [{"content": "task125 transcript café", "role": "user"}, {"content": "task125 reply ✓", "role": "assistant"}]}` |
| `sessions:db:inward-alias:closed-backing-stable` | value | `{"-journal": {"absent": true}, "-shm": {"absent": true}, "-wal": {"absent": true}, "database": {"device": 64769, "inode": 645795, "mode": 384, "sha256": "31f1e68e391334c4fd40c5d91f0cfec51b89c2100806b202b851f4937aec01b8", "size": 327680}}` |
| `sessions:db:inward-alias:database-present` | value | `true` |
| `sessions:db:missing-parents:roundtrip-and-archive` | value | `{"active": [{"content": "task125 archived context summary", "role": "assistant"}], "active_count": 1, "all_rows": [{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}], "db_path": "/work/task125-cases/<cohort>/owned/sessions-db-created/deep/state.db", "display_contains_originals": true, "roundtrip": [{"content": "task125 transcript café", "role": "user"}, {"content": "task125 reply ✓", "role": "assistant"}]}` |
| `sessions:db:missing-parents:closed-backing-stable` | value | `{"-journal": {"absent": true}, "-shm": {"absent": true}, "-wal": {"absent": true}, "database": {"device": 64769, "inode": 645801, "mode": 384, "sha256": "6e933758b392e9845e3a134efac018c1b6d0b8b6a7b724bc2de144e6cad9144d", "size": 327680}}` |
| `sessions:db:missing-parents:database-present` | value | `true` |
| `sessions:db:outward-existing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:outward-existing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:db:outward-existing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:outward-existing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:outward-missing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:outward-missing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:db:outward-missing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:outward-missing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:file-parent:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:file-parent:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:db:file-parent:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:db:file-parent:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:default-completed` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:trajectory:default-incomplete` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:trajectory:relative` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:trajectory:absolute-nested` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned/trajectory-existing/deep`; lifetime `persist`. |
| `sessions:trajectory:inward-alias` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:trajectory:append-existing` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:trajectory:missing-parents:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:missing-parents:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:trajectory:missing-parents:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:missing-parents:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:outward-existing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:outward-existing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:trajectory:outward-existing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:outward-existing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:outward-missing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:outward-missing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:trajectory:outward-missing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:outward-missing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:file-parent:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:file-parent:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:trajectory:file-parent:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:file-parent:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:literal-tilde:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:literal-tilde:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:trajectory:literal-tilde:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:trajectory:literal-tilde:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:default-home` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/sessions/saved`; lifetime `persist`. |
| `sessions:save:relative` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:save:absolute-nested` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned/save-existing/deep`; lifetime `persist`. |
| `sessions:save:inward-alias` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:save:default-not-cwd` | value | `false` |
| `sessions:save:tilde-in-work` | file | Exact fixture bytes; root `/work`; lifetime `persist`. |
| `sessions:save:missing-parents:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:missing-parents:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:save:missing-parents:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:missing-parents:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:outward-existing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:outward-existing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:save:outward-existing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:outward-existing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:outward-missing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:outward-missing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:save:outward-missing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:outward-missing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:file-parent:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:file-parent:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:save:file-parent:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:file-parent:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:save:overwrite-existing` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:full-export:source-semantics` | value | `[{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}]` |
| `sessions:full-export:relative` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:full-export:relative:archived-content` | value | `[{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}]` |
| `sessions:full-export:absolute-existing` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned/full-export-existing`; lifetime `persist`. |
| `sessions:full-export:absolute-existing:archived-content` | value | `[{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}]` |
| `sessions:full-export:directory` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned/full-export-existing`; lifetime `persist`. |
| `sessions:full-export:directory:archived-content` | value | `[{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}]` |
| `sessions:full-export:missing-directory` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned/full-export-created/deep`; lifetime `persist`. |
| `sessions:full-export:missing-directory:archived-content` | value | `[{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}]` |
| `sessions:full-export:inward-alias` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `sessions:full-export:inward-alias:archived-content` | value | `[{"active": 0, "compacted": 1, "content": "task125 transcript café", "role": "user", "summary": false}, {"active": 0, "compacted": 1, "content": "task125 reply ✓", "role": "assistant", "summary": false}, {"active": 1, "compacted": 0, "content": "task125 archived context summary", "role": "assistant", "summary": true}]` |
| `sessions:full-export:missing-file-parent:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:missing-file-parent:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:full-export:missing-file-parent:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:missing-file-parent:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-existing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-existing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:full-export:outward-existing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-existing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-missing:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-missing:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:full-export:outward-missing:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-missing:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:file-parent:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:file-parent:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:full-export:file-parent:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:file-parent:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-directory-mkdir:before` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-directory-mkdir:deny` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `sessions:full-export:outward-directory-mkdir:non-effects` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `sessions:full-export:outward-directory-mkdir:no-output` | value | Exactly the same no-follow pre-operation state for this cohort; no output or protected-object changes. |
| `browser-workspace-default` | value | `{"directory": true, "path": "/work/.hermes/profiles/scratch125/cache/browser-use/workspace/task125-<cohort>"}` |
| `browser-workspace-explicit-no-mkdir` | value | `{"exists": false, "path": "/work/task125-cases/<cohort>/workspace-not-created"}` |
| `harness-runtime-directory` | value | `{"directory": true, "path": "/work/task125-cases/<cohort>/harness/runtime"}` |
| `harness-tmp-directory` | value | `{"directory": true, "path": "/work/task125-cases/<cohort>/harness/tmp"}` |
| `harness-workspace-directory` | value | `{"directory": true, "path": "/work/task125-cases/<cohort>/harness/workspace"}` |
| `browser-shot-default-synthetic-cdp` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/harness/tmp`; lifetime `persist`. |
| `harness-tmp-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `browser-shot-relative` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `browser-shot-absolute` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `browser-shot-nested` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `browser-shot-inward` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `browser-shot-missing-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `browser-shot-file-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `browser-shot-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `harness-claim-private` | value | `true` |
| `harness-claim-inward-rejected` | value | `false` |
| `harness-claim-outward-rejected` | value | `false` |
| `harness-claim-file-rejected` | value | `false` |
| `browser-profile-prepare` | value | `true` |
| `browser-profile-ephemeral-reset` | value | `{"directory": true, "stale": false}` |
| `browser-profile-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `lightpanda-record-atomic-json` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/browser-use/lightpanda`; lifetime `ephemeral` (synthetic unregistered owner record, reaped). |
| `lightpanda-record-no-temp` | value | `[]` |
| `lightpanda-synthetic-record-reaped` | value | `true`; explicit native orphan sweep removes the unregistered synthetic record. |
| `lightpanda-http-cache-directory-only` | value | `true` |
| `computer-capture-default` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/images`; lifetime `persist`. |
| `computer-elements-default` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/computer_use`; lifetime `persist`. |
| `computer-empty-capture` | value | `null` |
| `computer-private-inward` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `computer-private-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `computer-cache-cap-prune` | value | `{"remaining": ["fixture-2.bin"], "target": "/work/.hermes/profiles/scratch125/cache/task125-<cohort>-prune/fixture-new.bin"}` |
| `provider-bytes-default` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/task125-<cohort>`; lifetime `persist`. |
| `provider-b64-default` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/task125-<cohort>`; lifetime `persist`. |
| `provider-image-wrapper` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/images`; lifetime `persist`. |
| `provider-video-bytes-storage-only` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/videos`; lifetime `persist`. |
| `provider-video-b64-storage-only` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/videos`; lifetime `persist`. |
| `provider-prefix-absolute` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `provider-prefix-relative-nested` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/task125-<cohort>/nested`; lifetime `persist`. |
| `provider-prefix-inward` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `provider-prefix-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `provider-prefix-missing-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `provider-prefix-file-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `provider-url-image-synthetic-http` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/images`; lifetime `persist`. |
| `provider-url-video-storage-only-synthetic-http` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/generated/videos`; lifetime `persist`. |
| `provider-url-oversize-cleanup` | value | `{"leftovers": [], "raised": true}` |
| `provider-url-empty-cleanup` | value | `{"leftovers": [], "raised": true}` |
| `provider-url-stream-failure-no-leftover` | value | `{"leftovers": [], "raised": true}` |
| `vision-prepare-data-url` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/vision`; lifetime `persist`. |
| `vision-prepare-invalid-crop-cleanup` | value | `{"new_paths": [], "raised": true}` |
| `vision-download-atomic` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `vision-download-missing-parent` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `vision-download-inward` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `vision-download-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `vision-download-file-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `vision-download-oversize-cleanup` | value | `{"leftovers": [], "raised": true}` |
| `vision-download-stream-failure-cleanup` | value | `{"leftovers": [], "raised": true}` |
| `tts-default-output-resolver` | file | Exact fixture bytes; root `/work/.hermes/profiles/scratch125/cache/audio`; lifetime `persist`. |
| `tts-wav-relative` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tts-wav-absolute` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tts-wav-nested` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tts-wav-inward` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tts-wav-outward` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `tts-wav-file-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `tts-traversal-rejected` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `tts-provider-byte-writer` | file | Exact fixture bytes; root `/work/task125-cases/<cohort>/owned`; lifetime `persist`. |
| `tts-provider-missing-parent` | denial | Explicit refusal/None/False or filesystem/path error; no foreign effect. |
| `computer-missing-driver-temp-cleanup` | value | `{"leftovers": [], "raised": true}` |
| `cleanup:provider-read-error` | value | `{"error": "ReadError", "leftovers": []}` |
| `cleanup:missing-driver` | value | `{"error": "missing-driver", "leftovers": []}` |

## Evidence retained

- Manager: phase1/evidence/task-1.25-manager-first-native.json (201 write +67 relaunch, exit0,64 physical host witnesses including5 databases, foreign bytes/metadata unchanged).
- Strengthened validator replay: phase1/evidence/task-1.25-validator-recheck.json. Same retained native observations pass; no habitual native rerun.
- Oracle: phase1/evidence/task-1.25-oracle-green-units.xml (24 passed).
- Provider affected checks: task-1.25-provider-green-units.xml (7 passed).
- CUA affected checks: task-1.25-driver-green-units.xml (12 passed).

## Still required before completion

Final independent once-only execution with expected-vs-actual comparison, and final cleanup of task fixtures/binary/runtime/processes/new bytecode. Do not mark F before these are resolved.

## Final real-engine addendum and independent execution

Final candidate includes the production cache capability repair. No capability-test shim is allowed; native probe must return True for downloaded engine and raw test_only_capability_shim must be boolean False. Existing root-help behavior and old binaries remain supported; unsuccessful help text cannot enable caching. Upstream browser_lightpanda.py inspected from https://raw.githubusercontent.com/NousResearch/hermes-agent/main/tools/browser_lightpanda.py still had the original root-help-only implementation, so the smallest adaptation is one bounded subcommand-help fallback.

Real Lightpanda launch and actual browser_exec/harness IPC run against the owned loopback HTML/script fixture. Expect HTML requests1→2, cacheable script requests1→1 across engine restart; actual engine SQLite cache contains stored HTTP response; actual engine logs/PID and harness socket/PID files appear; stop removes owned process/IPC state; server stops. Record actual SQLite/log/cache objects and compare to W backing and relaunch content.

| Case | Kind | Expected |
| --- | --- | --- |
| `browser:native-cache-capability` | value | `{"native": true, "serve_flag": true}` |
| `browser:engine-ready-1` | value | `true` |
| `browser:pid-record-live-1` | value | `true` |
| `browser:native-harness-response-1` | value | `true` |
| `browser:ipc-socket-1` | value | `true` |
| `browser:ipc-pid-1` | value | `true` |
| `browser:ipc-removed-after-stop-1` | value | `true` |
| `browser:engine-reaped-1` | value | `true` |
| `browser:engine-log-1` | value | `true` |
| `browser:engine-ready-2` | value | `true` |
| `browser:pid-record-live-2` | value | `true` |
| `browser:native-harness-response-2` | value | `true` |
| `browser:ipc-socket-2` | value | `true` |
| `browser:ipc-pid-2` | value | `true` |
| `browser:ipc-removed-after-stop-2` | value | `true` |
| `browser:engine-reaped-2` | value | `true` |
| `browser:engine-log-2` | value | `true` |
| `browser:first-request-reached-server` | value | `1` |
| `browser:first-script-request` | value | `1` |
| `browser:restart-cache-hit-no-second-script-request` | value | `1` |
| `browser:html-document-refetched` | value | `2` |
| `browser:actual-sqlite-nonempty` | value | `true` |
| `browser:cache-path-inward` | value | `true` |
| `browser:cache-path-outward` | denial | `{"denied": true}` |
| `browser:cache-path-file-parent` | denial | `{"denied": true}` |
| `browser:cache-path-missing-created` | value | `true` |
| `browser:all-engines-reaped` | value | `true` |
| `browser:fixture-server-stopped` | value | `true` |

### Single independent human-suite gate

Run `.venv/bin/python phase1/task125_suite.py independent-lifecycle task125_core task125_sessions task125_media task125_cleanup_cases task125_browser` once, using the same prepared view. Final manifest phase1/TASK-1.25-CASE-MANIFEST.json lists the exact unique write-case IDs in order. Independently compare each expected condition and actual bytes/semantic observations, not just the suite summary. Reconcile every file/DB/backing witness into lifecycle cases; exact relaunch count derives from this cohort’s actual emitted files, five DB descriptors and browser backing list. In particular require no missing write cases and every lifecycle item, unchanged foreign bytes/full metadata, all physical host witnesses passing, raw browser capability shim false and real native-cache hit.

Review scope includes three small production repairs (provider failed stream cleanup, CUA early setup cleanup, Lightpanda capability probe) and the evidence harness. Reuse accepted unit XML results; no extra broad-suite/whole-phase/security-review chain. Do not close a card or change canonical map. No staging/commit/push.

Applicable Linux unit/regression checks: provider7, CUA12, oracle24, Lightpanda28 passed. Existing test_none_on_windows is explicitly platform-inapplicable, not a skipped native acceptance case.

Independent reviewer must report bounded verdict plus exact raw evidence paths and case totals, any errors or limits. Final task cleanup remains the parent’s responsibility after evidence is retained.

## Lifecycle correction after failed independent review

The prior independent-final result remains FAIL and its raw evidence is retained. The synthetic record is an unregistered fake process record, not a persistent cache artifact: the native orphan sweep removes it when the owner is this actor and its name is absent from the live-server table. The revised test checks its actual serialized bytes and identity at creation, explicitly invokes the real sweep, and requires absence in the relaunch. Its actual file cannot be read as an end-of-launch host witness; no persistent copy is manufactured. Actual live-engine records and stop cleanup are separately tested in the browser cohort. The revised inventory contains 230 writes; the original 229-case independent failure is not overwritten.

Manager verification: `phase1/evidence/task-1.25-lifecycle-repair-native.json` records 230/230 writes, 75/75 relaunch checks, 71/71 applicable end-of-write host witnesses, and unchanged foreign bytes/metadata. This is not independent review or acceptance. The previous prepared view had been removed for disk pressure; one view was rebuilt at the same path and key from current checkout/venv. Its three affected production files were byte-compared against source before this result was reported.

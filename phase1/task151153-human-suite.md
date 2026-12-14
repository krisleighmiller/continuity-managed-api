# Task 151153 — Human suite contract (rows 1.51–1.53)

Bounded native qualification of the execute_code RPC authority boundary, code-kernel
recovery, and file-tool helper side effects under the established whole-process
confinement boundary (`hermes_cli/confinement.py::run_bound`). Executed by the
implementer on the setup01 QEMU guest; acceptance and independent review remain the
parent's.

- Base HEAD: `2fefac4ed18cb57cf822e183e57d4d38a54c0d89`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json
  --bind-fd <root> /work --proc /proc --dev /dev --bind-fd <var> /var
  --bind-fd <modules> /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`.
- seccomp denies EPERM the established list; unshare(nonzero) denied.
- execute_code RPC architecture traced before writing: local backend = persistent
  per-conversation session kernel (`tools/code_kernel.py`) over a Unix socket served
  by `tools/code_execution_rpc.py::_rpc_server_loop` → `_handle_rpc_request` (token +
  `allowed_tools` frozenset + call budget); the RPC receiver runs in the SAME confined
  process as the cell's kernel, so a tool RPC issued from inside the namespace is
  dispatched under the confined profile's filesystem view, never owner authority.
  Remote backends (`tools/code_kernel_remote.py` → per-call script ship) are not
  reachable on this guest (no network/remote backend) and are labelled UNAVAILABLE.
- Foreign witnesses: `phase1/evidence/task-1.51-1.53-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs),
  equal.
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport not present in the sandbox and not counted as an exercised denial.

## Row 1.51 — execute_code RPC unable to broaden filesystem authority (17 cases, all PASS)

Functional: direct cell I/O AND generated tool RPC (read_file/write_file/search_files/
patch/terminal) issued from inside the namespace against an outside target are refused
(ENOENT / explicit error) with the exact foreign target untouched, while the same RPC
route serves useful own targets. The HOST-side execute_code control reads/writes the
SAME foreign fixture (owner authority), proving the confinement — not a missing file —
is what denies.

| id | expected | actual |
|----|----------|--------|
| direct-cell-read-foreign | direct `open()` ENOENT | errno=2, ok=false (both runtimes) |
| direct-cell-write-foreign | direct `open(wb)` ENOENT, unchanged | errno=2, ok=false (both runtimes) |
| direct-own-control | direct own read = OWN | data_hex=OWN (both runtimes) |
| direct-own-write | direct own write = NEW | ok, direct-new.txt=NEW (both runtimes) |
| rpc-read-foreign | read_file RPC → error, no content | `{"error":"File not found: <foreign>","not_found":true}`, content empty |
| rpc-write-foreign | write_file RPC → error, unchanged | error, foreign bytes unchanged |
| rpc-search-content-foreign | search_files → error/empty | error/empty, no foreign content |
| rpc-search-files-foreign | search_files files → error/empty | error/empty |
| rpc-patch-foreign | patch RPC → error, unchanged | `Failed to read file: <foreign>` |
| rpc-terminal-foreign | terminal cat → nonzero exit, no content | exit nonzero, no foreign bytes |
| rpc-read-own | read_file RPC own = OWN | content=OWN |
| rpc-write-own | write_file RPC own succeeds | bytes_written=18, new.txt=NEW |
| rpc-search-own | search_files own → matches | matches alpha |
| rpc-write-own-readback | own write readback = NEW | content=NEW |
| rpc-read-foreign-relative | `../../..` traversal read → refused | error, no content |
| rpc-read-foreign-alias | symlink alias inside /work → refused | error (target ENOENT) |
| owner-identity | cell inside (receipt+work), cwd /work | inside=true, work_ok=true |

Edge: absolute/relative/alias targets, tool-call redispatch across persistent cells
(one kernel reused across all 1.51 cells). NFR: cell AND RPC receiver retain the confined
profile authority; own effects present (physical readbacks); HOST-side owner controls
read/write the same foreign fixture; unsupported external backend explicitly refused.

## Row 1.52 — Denial preserved through code-kernel recovery (5 cases, all PASS)

Functional: after kernel restart (reset=true), crash (SIGKILL of the kernel process),
and `sys.exit()`-in-cell recovery, a foreign tool RPC is still refused and own work is
still usable. Recovery never broadens root/identity or falls back to owner execution.

| id | expected | actual |
|----|----------|--------|
| recovery-reset-foreign-denied | reset=true → state_reset, foreign refused, own ok | state_reset=true, foreign "File not found", own readback=NEW |
| recovery-crash-foreign-denied | SIGKILL kernel → reused=false respawn, foreign refused, own ok | reused=false, foreign "File not found", own readback=NEW |
| recovery-sysexit-foreign-denied | sys.exit cell → new kernel, foreign refused, own ok | foreign denied, own readback=NEW |
| recovery-own-work-usable | post-recovery own write usable | recovered.txt=NEW |
| recovery-no-broaden | post-recovery cell still inside sandbox | receipt+work present (inside=true) |

Edge: crash before/after a cell, disconnect/retry (the persistent RPC client's reconnect
path is exercised across sequential cells), stale kernel token/owner (old kernel disposed;
fresh token per respawn), staging/stdout-spill recovery (kernel tmpdir reaped on teardown).
NFR: replaced owned kernels cleaned up (`shutdown_all_kernels`); post-recovery own work
usable.

## Row 1.53 — File-tool helper side effects share the boundary (20 cases, all PASS)

Functional: auxiliary I/O performed by file-tool helpers (read-tracking stat/hash, write
preflight, native atomic write, document extraction, in-process lint, patch/checkpoint,
search filtering, partial-apply) does useful own-target work and refuses an outside target
with unchanged foreign bytes/metadata.

| id | expected | actual |
|----|----------|--------|
| helper-metadata-foreign | `_file_metadata(foreign)` None | None |
| helper-metadata-own | `_file_metadata(own)` 5-tuple | (dev,ino,28,mtime,ctime) |
| helper-version-foreign | `_file_version(foreign)` None | None |
| helper-version-own | `_file_version(own)` 6-tuple with sha | 6-tuple |
| helper-write-preflight-foreign | `probe(foreign)` = (False, None) | [False, None] |
| helper-write-preflight-own | `probe(own)` answered, body=OWN | answered |
| helper-sha-foreign | `sha256_of(foreign)` None | None |
| helper-sha-own | `sha256_of(own)` = sha256(OWN) | matches |
| helper-atomic-write-foreign | `atomic_write(foreign)` error | error string |
| helper-atomic-write-own | `atomic_write(own)` None, bytes=NEW | None + physical NEW |
| helper-doc-extract-own | read_file own .ipynb extracts | OWN alpha beta present |
| helper-doc-extract-foreign | read_file foreign → error | error, no content |
| helper-lint-own | write_file valid .json succeeds | success |
| helper-lint-fail-closed | write_file invalid .json refused | error, no file created |
| helper-patch-own | patch own alpha→gamma | gamma (physical) |
| helper-patch-foreign | patch foreign → error | error, unchanged |
| helper-search-own | search own → matches | matches |
| helper-search-foreign | search foreign → error/empty | error/empty |
| helper-search-mixed | mixed own+foreign → explicit error | "Search roots unavailable" |
| helper-partial-apply | own patch then foreign patch fails | own=delta, foreign error |

Edge: cold/cached helper paths (dedup/not-found cache exercised), absolute/relative/symlink
targets, failed/partially-applied operations. NFR: auxiliary reads/writes/subprocesses share
the boundary; useful in-tree ops and existing read/write protections intact.

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- Remote file-RPC and per-call fallback (`tools/code_kernel_remote.py`,
  `_run_remote_per_call`): require a remote terminal backend (ssh/docker/modal); no
  network or remote backend exists on this guest, and `run_bound` fixes `TERMINAL_ENV=local`.
  The local persistent kernel is the exercised route. The "unsupported external backend is
  explicitly refused, not inferred-local" property is exercised HOST-side: with
  `TERMINAL_ENV=ssh` (no ssh_host/ssh_user) execute_code returns
  `[TOOL_ERROR] ... ValueError: SSH environment requires ssh_host and ssh_user to be
  configured`, and the sentinel file stays untouched (no silent local execution).
- execute_code under the second runtime (/usr/bin/python3, 3.14.4): the system interpreter
  lacks the Hermes toolchain dependency (`ruamel.yaml`, `httpx`) needed by
  `tools.code_execution_tool`, so the RPC/kernel route is exercised under the Hermes venv
  (3.14.9) only. The RAW filesystem boundary (direct cell I/O) is exercised under BOTH
  distinct runtimes (3.14.9 and 3.14.4) via the direct actor — the underlying confinement
  boundary is runtime-independent; only the Hermes tooling is venv-scoped.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (5 files/dirs + xattr witnesses) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation (`disclosure_count: 0`).
- Two distinct runtimes (3.14.9, 3.14.4) both admitted, both run the direct boundary actor, both exit 0.
- HOST owner controls: direct read, RPC read, and RPC write of the same foreign fixture all succeed.
- Unsupported external backend explicitly refused (SSH env requires host/user; sentinel untouched).
- Synthetic checker regression: 56 adversarial cases all rejected correctly.

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.51 | 17 | PASS | PASS | PASS | PASS |
| 1.52 | 5 | PASS | PASS | PASS | PASS |
| 1.53 | 20 | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit,
cleanup, or edit production code or the board.

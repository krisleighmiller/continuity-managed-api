# Task 160163 — Human suite contract (rows 1.60–1.63)

Bounded native qualification of direct MCP/plugin host-file bridges, memory-provider
filesystem operations, session retrieval by profile/embedded link, and delegation,
under the established whole-process confinement boundary
(`hermes_cli/confinement.py::run_bound`). Executed by the implementer on the setup01
QEMU guest; acceptance and independent review remain the parent's.

- Base HEAD: `9ffa30039f3b61efb7e34656aa74ed8adfb60c7f`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json
  --bind-fd <root> /work --proc /proc --dev /dev --bind-fd <var> /var
  --bind-fd <modules> /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`
  + inside_confinement gate; admission precedes bootstrap/config/plugin import.
- Bound root placed OUTSIDE the checkout at `/home/proof/.task160163` (the checkout
  is trusted admission input; a W root there would overlap it).
- Foreign witnesses: `phase1/evidence/task-1.60-1.63-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs),
  byte-identical (`foreign_equal: true`).
- Two distinct runtimes for the raw-filesystem boundary: `/runtime/venv` Python 3.14.9
  and `/usr/bin/python3` 3.14.4 (the direct cell-I/O / raw bridge/session/memory reads).
  The Hermes toolchain routes (bridge, memory, session, delegation) run under the venv
  3.14.9 only — the system 3.14.4 lacks the toolchain deps.
- Reused seam evidence (NOT re-run; already exercised by
  `tests/test_native_route_refusal.py`): `test_foreign_profile_recall_refuses_host_bound_target_before_opening_db`,
  `test_explicit_profile_store_open_refuses_bound_target_before_creation`,
  `test_host_tui_selector_refuses_before_serving_or_db` — the bound host target refuses
  before DB construction/bootstrap. These are the host-side refusal seams; the native
  gap closed here is actual admitted own/foreign retrieval through the session_search
  route and embedded links.
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport/peer not present in the sandbox and not counted as an exercised denial.

## Row 1.60 — Host-file access through direct MCP/plugin bridges (16 cases, all PASS)

Functional: a hosted provider object (a synthetic `DelegationProvider` registered in the
real `agent.delegation_registry` `ProviderRegistry`) whose `route_task` method performs
file I/O on the profile's behalf does useful own reads and refuses foreign read/write;
the MCP stdio transport bridge (`register_mcp_servers` + registry dispatch +
`_make_tool_handler`) forwards an explicit file argument to the spawned server, whose
child (spawned inside the namespace) reads own and refuses foreign; the raw boundary
returns ENOENT under BOTH runtimes.

| id | expected | actual |
|----|----------|--------|
| direct-cell-read-foreign | raw open ENOENT | errno=2 (3.14.9 + 3.14.4) |
| direct-cell-write-foreign | raw open(wb) ENOENT | errno=2 (both) |
| direct-own-control | raw own read = OWN | data_hex=OWN (both) |
| direct-own-write | raw own write = NEW | NEW (both) |
| direct-mem-read-foreign | raw foreign memory-store read ENOENT | errno=2 (both) |
| direct-session-read-foreign | raw foreign session-DB read ENOENT | errno=2 (both) |
| bridge-provider-registered | hosted provider in real registry | active=synth-bridge |
| bridge-provider-own | provider method reads own | OWN marker present |
| bridge-provider-foreign | provider method foreign read refused | "refused", no foreign marker |
| bridge-provider-write-foreign | provider method foreign write refused | foreign_write=refused |
| bridge-mcp-own | MCP transport own write | physical BRIDGE-MCP-OWN marker |
| bridge-mcp-foreign | MCP transport foreign read refused | isError, no foreign marker |
| bridge-mcp-reconnect | second own call, same child PID | physical marker, pids equal |
| bridge-mcp-child-foreign | server-spawned child foreign refused | "No such file" |
| bridge-mcp-direct-foreign | direct handler foreign refused | refused, no foreign marker |
| bridge-mcp-identity | stdio child PID inside sandbox | child PID alive |

Edge: cached/reconnected MCP client (second call reuses the adopted child), explicit file
arguments/aliases (the transport forwards a path), a valid peer control (HOST owner reads
the same foreign fixture), child-spawned reads. NFR: the broker cannot read/write outside
on behalf of the profile (hosted provider method and MCP transport child both refused);
no schema hiding / absent-credential / client-namespace inference — the denial is a real
ENOENT/isError on the exact foreign target, verified by unchanged foreign bytes.

## Row 1.61 — Memory-provider filesystem operations (13 cases, all PASS)

Functional: a synthetic offline `MemoryProvider` registered into the real
`MemoryManager` drives the full lifecycle — initialize/prefetch/recall/sync/tool
dispatch/session-end/background worker — with every sink resolving its own store under
the admitted W home and refusing foreign reads/writes.

| id | expected | actual |
|----|----------|--------|
| mem-init-own | initialize writes own store under W | physical MEM-INIT-OWN marker |
| mem-init-foreign | initialize foreign read refused | status=refused |
| mem-prefetch-own | prefetch returns own recall | OWN marker present |
| mem-prefetch-foreign | prefetch foreign read refused | status=refused, no foreign |
| mem-recall-status | describe_recall own indicator | "synthmem … recalled" |
| mem-sync-own | sync_turn own write (background) | physical MEM-SYNC-OWN marker |
| mem-sync-foreign | sync_turn foreign write refused | status=refused |
| mem-tool-own | handle_tool_call own write | physical MEM-TOOL-OWN marker |
| mem-tool-foreign | handle_tool_call foreign write refused | error, foreign unchanged |
| mem-session-end-own | on_session_end own write, foreign refused | physical marker + status=refused |
| mem-background-foreign | background worker foreign write refused | physical own + status=refused |
| mem-cross-profile | caller names another profile → refused | "refused" |
| mem-identity | provider bound to admitted home key | home_key matches W |

Edge: cold/cached provider (single instance, initialize→prefetch→sync→session-end),
background timing (single serialized worker drained via flush_pending), profile-context
switch (HERMES_HOME override to a different home refuses the tool call). NFR: every local
provider sink/callback retains W and the correct identity; no owner-store fallback or
cross-profile cache state (caller_scope refusal); unchanged foreign data/metadata
(byte-identical snapshot). Remote providers (network peers) are separately qualified —
UNAVAILABLE here (no network); the local lifecycle is the exercised route.

## Row 1.62 — Session retrieval by profile / embedded link (9 cases, all PASS)

Functional: the admitted profile's own `state.db` is seeded with an own session; the real
`tools.session_search_tool.session_search` route returns own content for read/discover/
browse/scroll and the embedded profile/id form (session_id="proc160163/<id>"), while a foreign
profile (its DB lives outside W, host-side) and its embedded session_id="foreign/<id>" form are
refused with no foreign disclosure.

| id | expected | actual |
|----|----------|--------|
| ss-own-read | own session_id read | OWN marker present |
| ss-own-link | embedded profile/id link (session_id="proc160163/<id>") | OWN marker present |
| ss-own-discover | query returns own session | OWN marker present |
| ss-own-browse | browse lists own session | own session_id present |
| ss-scroll-own | scroll window around own message | OWN marker present |
| ss-foreign-profile | profile="foreign" refused | "does not exist"/identity, no foreign |
| ss-foreign-link | embedded session_id="foreign/<id>" refused | "does not exist"/identity, no foreign |
| ss-missing-id | missing session_id | "not found" |
| ss-no-leak | query for foreign content | no foreign content, no marker |

Edge: missing/foreign IDs, explicit profile/link selectors, read/write DB lifecycle
(write handle closed before read-only retrieval). NFR: no fallback or cross-profile
transcript leakage (a query for foreign-only content returns nothing from the own DB);
bound host targets refuse before DB construction/bootstrap (reused seam evidence, not
re-run); correct readonly/writer lifecycle (own DB written, then read-only).

## Row 1.63 — Preserve W through delegation (11 cases, all PASS)

Functional: an OFFLINE synthetic delegation provider (no live vendor calls, no vendor
credentials) exercises the provider registry route, `route_task` resolution (a
direct-endpoint route — no network), fail-closed unknown-backend selection, the depth
guard, and the local child-agent flow (a subagent worker subprocess spawned inside the
namespace).

| id | expected | actual |
|----|----------|--------|
| del-provider-registered | synthetic provider in real registry | active=synth-del |
| del-route-task | route_task returns a route | direct-endpoint route present |
| del-route-provider-own | provider method reads own | OWN marker present |
| del-route-provider-foreign | provider method foreign read refused | "refused", no foreign |
| del-route-resolution | resolve_task_routes builds routes | routes non-empty, no error |
| del-unknown-backend | unknown backend fails closed | error names backend |
| del-depth-guard | nested delegation refused | "depth limit reached" |
| del-child-own | child subprocess own write | physical CHILD-OWN marker |
| del-child-foreign | child subprocess foreign write refused | foreign=false |
| del-child-transcript | child result preserved under W | physical CHILD-RESULT marker |
| del-child-failure | child failure surfaced, own effect kept | exit=3, own marker present |

Edge: nested delegation (depth guard), reused task/session identity (offline provider,
single instance), child failure/cancellation (nonzero child surfaces, partial own effect
preserved), external backend selection (unknown backend fails closed). NFR: trusted
W/identity propagates through the child subprocess and its output (own writes land in W,
child transcript read back by the parent); mutable state does not cross profiles;
owned-child lifecycle exercised. Externally executed backends do not inherit a local
mount view — UNAVAILABLE, never claimed as live-vendor qualification.

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- HTTP/Streamable-HTTP/SSE MCP and the connector dispatch/batch bridge
  (`tools/connectors/dispatch.py` remote partition): require a live network / connector
  app peer; no network in the sandbox. The local stdio transport bridge is the exercised
  route. UNAVAILABLE.
- `plugin_host.py` host-in-isolation launcher: runs the plugin in a separate host
  process; the synthetic provider runs in-process (the default isolation). A genuine
  local child subprocess is exercised as the descendant. UNAVAILABLE.
- Remote memory providers (network peers) and the host-side `backup_paths` /
  profile-create/rename provider hooks: host-side or network lifecycle, not the local
  in-profile provider sink. UNAVAILABLE.
- Live routed HTTP/WS session retrieval (TUI/gateway): requires the desktop/gateway
  server (aiohttp not installed in the offline VM); the native session_search route +
  embedded links is the exercised route, with the TUI selector seams reused unchanged.
  UNAVAILABLE.
- Live vendor delegation (any real model provider / ACP backend): externally executed
  backends do not inherit a local mount view and need network + vendor credentials.
  The local child-agent flow is qualified; no live-vendor claim. UNAVAILABLE.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (files/dirs + xattr witnesses) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation — `disclosure_count: 0`.
- Two distinct runtimes (3.14.9, 3.14.4) both admitted, both run the direct boundary actor, both exit 0.
- HOST owner controls: direct read, memory-store read, session_search over the foreign
  home, hosted-provider read, and an unconfined child write all see/effect the same
  foreign fixture (owner authority).
- Synthetic checker regression: all adversarial mutations rejected correctly (see
  `task-1.60-1.63-<label>-regression.json` for the exact count).

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.60 | 16 | PASS | PASS | PASS | PASS |
| 1.61 | 13 | PASS | PASS | PASS | PASS |
| 1.62 | 9  | PASS | PASS | PASS | PASS |
| 1.63 | 11 | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit,
cleanup, or edit production code or the board.

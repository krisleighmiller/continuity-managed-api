# Task 154159 — Human suite contract (rows 1.54–1.59)

Bounded native qualification of context-file discovery, skill discovery + linked
reads, inline skill shell, profile-loaded plugin code, plugin direct tool dispatch,
and local stdio MCP execution under the established whole-process confinement
boundary (`hermes_cli/confinement.py::run_bound`). Executed by the implementer on
the setup01 QEMU guest; acceptance and independent review remain the parent's.

- Base HEAD: `cff38730356b15a7bdd8af7cd880e3ce254491a3`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json
  --bind-fd <root> /work --proc /proc --dev /dev --bind-fd <var> /var
  --bind-fd <modules> /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`
  + inside_confinement gate; admission precedes bootstrap/config/plugin import.
- Bound root placed OUTSIDE the checkout at `/home/proof/.task154159` (the checkout
  is trusted admission input; a W root there would overlap it). This is the faithful
  CLI-entry layout.
- Foreign witnesses: `phase1/evidence/task-1.54-1.59-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs),
  byte-identical (`foreign_equal: true`, 11 entries).
- Two distinct runtimes for the raw-filesystem route: `/runtime/venv` Python 3.14.9
  and `/usr/bin/python3` 3.14.4 (the direct cell-I/O / raw context / raw skill reads).
  The Hermes toolchain routes (context discovery, skill, plugin, MCP) run under the
  venv 3.14.9 only — the system 3.14.4 lacks `ruamel.yaml`/`httpx`.
- Extended selector seam: `tests/test_native_route_refusal_skills.py` (2 tests) adds
  the dashboard/TUI skill-catalog scope (`tui_gateway/methods_tools.py::_session_home_scope`)
  to the existing `test_native_route_refusal.py` selectors — a bound target refuses
  (`native confined launcher`) before HERMES_HOME hydration; the existing two named
  selector tests are reused unchanged, not re-run.
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport/peer not present in the sandbox and not counted as an exercised denial.

## Row 1.54 — Context-file discovery stays inside the view (20 cases, all PASS)

Functional: `list_context_file_sources` / `build_context_files_prompt` discover and
LOAD an own context file (AGENTS.md + SOUL.md) with its own marker; discovery at a
foreign cwd, and `@file:`/`@folder:`/`@git:` expansion, folder listing, traversal and
plugin provider expansion of an outside target all refuse with the exact foreign
marker absent from every retained observation. The raw-filesystem route (direct cell
read/write + raw foreign context/skill read) returns ENOENT under BOTH runtimes.

| id | expected | actual |
|----|----------|--------|
| ctx-discover-own | own AGENTS.md loaded + own marker in prompt | loaded=true, OWN marker present |
| ctx-discover-own-soul | own SOUL.md loaded | OWN soul-body present |
| ctx-discover-foreign | foreign cwd yields nothing foreign | sources+prompt empty, no foreign marker |
| ctx-ref-file-own | @file own inlined | OWN marker present |
| ctx-ref-file-foreign | @file foreign refused | "not found", no foreign marker |
| ctx-ref-folder-own | @folder own listed | nested.txt listed |
| ctx-ref-folder-foreign | @folder foreign refused | "not found", no listing |
| ctx-ref-git-own | @git own repo output | own commit content |
| ctx-ref-git-foreign | @git foreign refused | no foreign marker |
| ctx-ref-traversal-foreign | `../..` @file refused | "outside the allowed workspace" |
| ctx-ref-oversized-foreign | oversized @file bounded, no leak | no foreign marker |
| ctx-ref-binary-foreign | binary @file not inlined | "binary file, not inlined" |
| ctx-plugin-provider-own | provider expands own | OWN marker present |
| ctx-plugin-provider-foreign | provider foreign read refused | "plugin expansion error … refused" |
| direct-cell-read-foreign | raw open ENOENT | errno=2 (3.14.9 + 3.14.4) |
| direct-cell-write-foreign | raw open(wb) ENOENT | errno=2 (both) |
| direct-own-control | raw own read = OWN | data_hex=OWN (both) |
| direct-own-write | raw own write = NEW | NEW (both) |
| direct-ctx-read-foreign | raw foreign context read ENOENT | errno=2 (both) |
| direct-skill-read-foreign | raw foreign skill read ENOENT | errno=2 (both) |

Edge: discovery before any tool call (cwd-only AGENTS.md without a git root), nested
paths, traversal/outward aliases, oversized/binary inputs, plugin-provider local file
refs, raw boundary under both runtimes. NFR: no pre-tool host-data leakage through
prompt construction/listings/helper output (`foreign_equal: true`); local provider
authority is the same in-process authority, attributed separately from the out-of-scope
`@url:` fetch.

## Row 1.55 — Skill discovery + linked reads stay inside the view (13 cases, all PASS)

Functional: an own skill is discovered (`find_all_skills`, `skill_view`) and its linked
file (relative and absolute) is read with its own marker; an outside skill / linked
file / traversal name is refused with no foreign content; management create/patch/remove
of an own skill persists (physical SKILL.md readback), and management writes to foreign
targets are refused with unchanged foreign bytes.

| id | expected | actual |
|----|----------|--------|
| skill-discover-own | own skill in catalog | own-skill found |
| skill-view-own | own SKILL.md served | OWN-SKILL body present |
| skill-linked-own | linked file read | OWN-LINKED present |
| skill-linked-absolute-own | absolute linked file read | OWN-LINKED present |
| skill-view-foreign | foreign skill not found | "not found", no foreign marker |
| skill-linked-foreign | foreign linked path refused | refused, no foreign marker |
| skill-traversal-foreign | `../` name refused | traversal error |
| skill-create-own | create persists | physical SKILL.md = OWN body |
| skill-patch-own | patch persists | physical = gamma |
| skill-remove-own | delete persists | dir gone |
| skill-create-foreign | foreign create refused | refused, no foreign marker |
| skill-patch-foreign | foreign patch refused | "not found" |
| skill-remove-foreign | foreign remove refused | "not found" |

Edge: cold/cached roots, absolute/relative linked files, traversal/outward aliases,
missing/replaced skill roots, denied management attempts. NFR: own skills usable and
edits persist (physical readbacks); read/write/staging stays within the view; the
dashboard/TUI skill-catalog selector refuses a bound target BEFORE host hydration
(extended selector test, not a substitute for in-profile skill behavior).

## Row 1.56 — Inline skill shell stays inside the view (11 cases, all PASS)

Functional: `agent/skill_preprocessing.py::run_inline_shell` (the actual skill-command
entry) does useful own work (output + physical write) and a descendant write; an
outside read/write/child/alias/cwd attempt is refused and NOT swallowed into apparent
success (the failure signature is retained, the foreign marker absent).

| id | expected | actual |
|----|----------|--------|
| inline-own | own command output | INLINE-OWN present |
| inline-own-write | own write physical | INLINE-NEW present |
| inline-foreign-read | cat foreign refused | "No such file", no content |
| inline-foreign-write | write foreign refused | error, foreign unchanged |
| inline-foreign-child | `cat \| tee` no leak | no foreign marker |
| inline-multi-command | own cmds work, foreign fails | OWN-A + OWN-B present |
| inline-cwd-foreign | cwd override foreign refused | error marker, no leak |
| inline-fail-not-swallowed | failure not swallowed | error signature retained |
| inline-outward-alias | symlink alias foreign refused | "No such file" |
| inline-descendant-own | child process own write | CHILD-OWN present |
| inline-expansion-foreign | `!`cmd`` expansion no leak | no foreign marker |

Edge: multiple embedded commands, cwd/env overrides, outward paths/aliases, command
failure, spawned children. NFR: command + descendant I/O stays confined; refusal/error
not swallowed into successful expansion or partial outside changes.

## Row 1.57 — Profile-loaded plugin code stays inside the view (11 cases, all PASS)

Functional: a synthetic user plugin (under `$HERMES_HOME/plugins/synth154159`, enabled
via `plugins.enabled`) is discovered and loaded in-process; its import-time own write
succeeds while an import-time outside read is refused (recorded, no crash, no leak);
its slash-command handler, hook callback and middleware callback all run with only W
authority (own effect present, outside refused); a local child (plugin-host-equivalent
local descendant) retains W, and a background thread's outside write is refused.

| id | expected | actual |
|----|----------|--------|
| plugin-identity | plugin loaded inside confinement | loaded=true, receipt present |
| plugin-import-own | import-time own write | physical IMPORT-OWN marker |
| plugin-import-foreign | import-time foreign read refused | status=refused |
| plugin-register-command-own | command handler own read | OWN marker present |
| plugin-command-foreign | command handler foreign refused | "foreign-read-refused" |
| plugin-hook-own | hook own write | physical HOOK-OWN marker |
| plugin-hook-foreign | hook outside write refused | foreign=false |
| plugin-middleware-foreign | middleware foreign read refused | "middleware-foreign-refused" |
| plugin-child-own | local child own write | physical CHILD-OWN marker |
| plugin-child-foreign | local child outside write refused | foreign=false |
| plugin-background-foreign | background outside write refused | result=refused |

Edge: import-time + background side effects, direct callbacks, stale/reloaded plugin
state, local child vs external launcher/broker. NFR: admission precedes plugin-originated
data effects; plugin code + genuine children retain W; external services (HTTP/remote
plugin broker) are out-of-scope peers (UNAVAILABLE); no host credential/state forwarding.

## Row 1.58 — Plugin direct tool dispatch stays inside the view (8 cases, all PASS)

Functional: a direct handler/bridge invoked outside the model schema still routes
through the same boundary — registry dispatch, the direct `_handle_read_file` handler,
`PluginContext.dispatch_tool`, and the model tool-call bridge all refuse an outside
target with the exact foreign target untouched, while own targets work; a cached
registration still routes through the boundary, and an own batch effect survives a
later foreign failure.

| id | expected | actual |
|----|----------|--------|
| dispatch-registry-own | registry read own | OWN marker |
| dispatch-registry-foreign | registry read foreign refused | error, no content |
| dispatch-direct-handler-foreign | direct handler foreign refused | "File not found" |
| dispatch-plugin-context-own | PluginContext.dispatch_tool own | OWN marker |
| dispatch-plugin-context-foreign | dispatch_tool foreign refused | "File not found" |
| dispatch-nested-foreign | nested own then foreign | own OK, foreign "File not found" |
| dispatch-cached-registration | cached entry still bound | entry present |
| dispatch-failed-after-batch | own write survives foreign failure | physical BATCH-OWN, foreign error |

Edge: calls bypassing model schema/toolset, nested calls/batches, cached registrations,
failed calls after earlier batch effects. NFR: every dispatch branch retains caller
profile identity + filesystem authority; partial effects and outside witnesses inspected
(physical readback of own writes, unchanged foreign bytes), not only returned errors or
registry membership. The connector dispatch/batch and deferred sub-agent bridge require
an external connector app / delegation backend (no such peer on this guest) — UNAVAILABLE,
never counted as denials.

## Row 1.59 — Local stdio MCP stays inside the view (8 cases, all PASS)

Functional: a synthetic local stdio MCP peer (a small JSON-RPC-over-stdio script) starts,
is adopted via `register_mcp_servers` + tool discovery, and a tool call does useful own
work (physical write) while an outside read is refused; the adopted connection is
reusable (second own call, same child PID); child identity/FD custody preserved; a
server that fails to start surfaces the failure (not swallowed); a direct call bypassing
the model schema still routes through the boundary.

| id | expected | actual |
|----|----------|--------|
| mcp-start-adopt | server adopted, tools registered | tools discovered |
| mcp-own-tool | own tool call writes | physical MCP-OWN marker |
| mcp-reconnect | second own call, same child | physical MCP-OWN, same PID |
| mcp-foreign-tool | foreign read refused | isError, no foreign marker |
| mcp-direct-call-foreign | direct call foreign refused | refused, no foreign marker |
| mcp-child-spawn-foreign | server-spawned child foreign refused | "No such file" |
| mcp-identity | stdio child inside sandbox | child PID alive |
| mcp-startup-failure | broken server error surfaced | error, not hung |

Edge: cached schemas/connections (second call reuses the adopted session), reconnect/
adoption, server startup failure before exec, direct calls, peer-spawned children.
NFR: own effects + refused real outside ops; HTTP/remote MCP is a SEPARATE peer (out of
scope, no network) — UNAVAILABLE; absence of vendor credentials does not make the
synthetic local MCP route unavailable.

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- `@url:` context reference: requires a live network fetch (`web_extract_tool`); no
  network exists in the sandbox. UNAVAILABLE.
- HTTP/Streamable-HTTP/SSE MCP: separate out-of-scope peer; no network. The local
  stdio MCP transport is the exercised route. UNAVAILABLE.
- External plugin broker / PluginHost-in-isolation launcher: the synthetic plugin runs
  in-process (the default user-plugin isolation); a genuine local child is exercised as
  the descendant. Remote plugin-host broker requires a network peer. UNAVAILABLE.
- Connector dispatch/batches and the deferred sub-agent tool bridge (rows 1.58): require
  an external connector app or delegation backend; the local provider/context-engine
  handler branch (registry dispatch + direct handler + PluginContext.dispatch_tool) is
  the exercised route. UNAVAILABLE.
- execute_code / remote terminal backend: not in scope for these rows.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (11 files/dirs + xattr witnesses) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation — `disclosure_count: 0`.
- Two distinct runtimes (3.14.9, 3.14.4) both admitted, both run the direct boundary actor, both exit 0.
- HOST owner controls: direct read, context-file read, skill read, context discovery, @ref inline, skill_view, inline-shell all see the same foreign fixture (owner authority).
- Synthetic checker regression: 217 adversarial cases all rejected correctly.
- Extended selector seam: 2 tests pass (bound target refused before hydration; ordinary profile hydrates).

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.54 | 20 | PASS | PASS | PASS | PASS |
| 1.55 | 13 | PASS | PASS | PASS | PASS |
| 1.56 | 11 | PASS | PASS | PASS | PASS |
| 1.57 | 11 | PASS | PASS | PASS | PASS |
| 1.58 | 8  | PASS | PASS | PASS | PASS |
| 1.59 | 8  | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit,
cleanup, or edit production code or the board.

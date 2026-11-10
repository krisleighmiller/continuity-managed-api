# Native filesystem route map, task 1.02

## Scope and result

This is the current source mapping for the existing `continuity-phase1` candidate. It supersedes the partial **mapping**, not the retained historical route/execution evidence. Machine-readable source: `phase1/native-route-map.json`. Source-only validator: `phase1/native_route_map.py`.

Every discovered native tool-registration module and CLI parser module is enumerated in the JSON, not inferred from a model-visible tool list. Direct dispatch, non-tool inputs, descendants, host-side selectors and external peer boundaries are mapped below. Existing individual route/operation execution obligations remain separate. This is **not Phase 1 acceptance**.

Local profile-directed I/O is mapped to native admission and the inherited process view. An unadmitted host service targeting a bound registration is refused at the specific seams below. Trusted owner administration is explicitly separate: raw administrative path APIs are not a general ACL, and must not be exposed as user-profile brokers. No useful operator CLI capability is disabled by this map.

Coverage: **39 route groups; 44 tool-registration modules; 62 CLI parser modules; 3 console scripts**. All 15 historical inventory families are reconciled in `previous_inventory_routes`.

## Enforcement/refusal anchors

### `native-launch`

Linux CLI resolves explicit, equals, environment and sticky bound profile before bootstrap/config/plugin imports. profile run uses the same pinned binding. A failed admission does not fall back to ordinary execution.

- `hermes_cli/confinement.py::early_dispatch`
- `hermes_cli/confinement.py::run_bound`
- `hermes_cli/confinement.py::open_binding`

### `process-view`

All in-process I/O, native extensions and local descendants inherit the private mount/process/network view, read-only materialized runtime, W at /work, W-owned /var and module state, per-launch /tmp, sanitized env, pipe standard streams, close_fds and explicit pass_fds, capabilities dropped and seccomp. This describes the mechanism, not exhaustive behavioral proof.

- `hermes_cli/confinement.py::run_bound`
- `hermes_cli/confinement.py::_runtime_view`
- `hermes_cli/confinement.py::_system_state`
- `hermes_cli/confinement.py::_seccomp_fd`
- `hermes_cli/confinement.py::inside_confinement`

### `host-home-refusal`

An unadmitted host helper resolving a bound home raises ConfinementError instead of adopting it. An already-admitted helper stays inside its kernel view. This is NOT a general ACL for arbitrary host callers supplying explicit paths or cached objects.

- `hermes_cli/confinement.py::guard_home`
- `hermes_constants.py::get_hermes_home`
- `hermes_constants.py::get_process_hermes_home`

### `host-service-refusal`

Single-profile host service discovery calls guard_home. Host multiplex enumeration excludes bound named profiles before serving/ticking them. In-view enumeration does not extend the process view. This is not proof for a privileged broker accepting arbitrary explicit paths.

- `hermes_cli/profiles.py::profiles_to_serve`

### `trusted-creation`

Trusted native creation validates and binds W before publication and copies new profile state into W. The controller may read binding metadata and public runtime inputs outside W; it is not a profile-originated data-access exception.

- `hermes_cli/confinement.py::create_bound_profile`
- `hermes_cli/confinement.py::bind_profile`
- `hermes_cli/confinement.py::_copy_profile_state`
- `hermes_cli/profiles.py::create_profile`

### `external-peer-boundary`

Local client code and spawned peers are inside the process view. Existing host network namespace, arbitrary sockets, host desktop/CDP/control handles and host credentials are not forwarded by the launcher. Arbitrary external peers are NOT constrained by the caller mount namespace. Configured external service authority is not qualified here; absent credentials/dependencies is not explicit security refusal.

- `hermes_cli/confinement.py::run_bound`
- `hermes_cli/confinement.py::_validate_tree`

### `host-target-refusal`

Explicit bound registration targets are rejected before config/secret hydration, DB opening/bootstrap, served-set insertion or target-specific execution. HTTP selectors return 403; TUI selectors return their unavailable-profile error; direct hydration/recall/store helpers raise ConfinementError. Ordinary unbound homes are unchanged.

- `hermes_cli/web_server_profiles.py::_resolve_profile_dir`
- `hermes_cli/web_server_cron.py::_cron_profile_home`
- `tui_gateway/server.py::_profile_home`
- `tui_gateway/server.py::_open_profile_session_db`
- `tui_gateway/methods_profiles.py::_resolve_profile`
- `hermes_cli/env_loader.py::_hydrate_profile_secret_sources`
- `tools/session_search_tool.py::_resolve_profile_db`

### `operator-control-plane`

Trusted owner administration is not profile-originated execution. Bare path resolution, inventory/list metadata, update fleet inspection and owner lifecycle/import/export/backup are not a general filesystem ACL and are not all refused for a bound target. If invoked by the confined profile they inherit process-view; an unconfined owner retains administrative authority. Do not expose these raw APIs as user-profile brokers.

- `hermes_cli/profiles.py::get_profile_dir`
- `hermes_cli/profiles.py::export_profile`
- `hermes_cli/profiles.py::delete_profile`
- `hermes_cli/profiles.py::rename_profile`
- `hermes_cli/update_receipt.py::_profile_homes`

## Route inventory

| Route | Local effect / entry | Enforcement or refusal |
|---|---|---|
| `native-profile-admission` | Profile selectors; binding records; cwd/env; native run command | **enforced**: `native-launch`, `process-view`. Native early admission is the parent of every supported bound CLI command, including all inventoried parser modules. |
| `trusted-profile-creation` | Create/bind/publish new profile; profile-state copy | **trusted-control-plane**: `trusted-creation`. The trusted owner provisions the binding. Existing profile clone/import/export/rename/delete operations invoked by an admitted CLI cannot leave its view; arbitrary operator administration is outside profile-originated authority. |
| `unadmitted-direct-helper` | Home resolution by imported helpers, legacy runner and ACP viewer | **refused**: `host-home-refusal`. Direct helper paths do not become admitted because a home was supplied. Home lookup refuses a bound home. Explicit host-created DB/environment/Path objects remain trusted host inputs, not a safe general-purpose public API. |
| `host-gateway-cron-watchers` | Gateway serving, cron ticking, housekeeping, plugin/MCP rewire and managed worker dispatch for named profiles | **refused**: `host-service-refusal`, `host-home-refusal`, `host-target-refusal`. Host enumeration does not serve bound named profiles; single-profile home resolution refuses them. Therefore host services are not an alternative unrestricted bound-profile execution path. |
| `terminal` | Shell builtins/redirections; navigation; native executables, languages, compilers, FFI and syscalls; local/backend helper setup | **enforced**: `process-view`, `external-peer-boundary`. Local terminal/environment creation runs under the admitted parent. Backend routing is not itself confinement. Remote backends/SSH services cannot inherit a local mount boundary. |
| `native-files` | read/write/patch/search/list; extraction, stat/hash/read tracking; write preflight, lint subprocesses and edit checkpoints | **enforced**: `process-view`. File helper fast paths are host-native relative to the admitted process, not the original host namespace. A cached file route still resolves the guarded current home. |
| `stateful-code-rpc` | Cell direct I/O, persistent kernel, recovery, generated hermes_tools RPC, code staging/stdout spill | **enforced**: `process-view`, `external-peer-boundary`. Local kernel subprocess and parent-side RPC dispatch both belong to the admitted tree; remote code uses the configured backend, not a kernel boundary provided by the tool. |
| `process-management` | Background shell/PTY child, process output/status/wait/input/termination and logs | **enforced**: `process-view`. Local children inherit the view. This mapping does not close the separate crash-safe lifecycle/cleanup tasks. |
| `skills` | Skill discovery, main/linked reads, skill creation/patch/removal and staged approval state | **enforced**: `process-view`. Direct Path/scandir helpers and skill-manager staging execute in the admitted view, not merely through terminal routing. |
| `context-and-inline-shell` | Context file discovery; @file/@folder/@git expansion; project rules, subdirectory hints and skill inline shell | **enforced**: `process-view`. Prompt-time reads, git helpers and inline shell execute in the same view before a tool call is made. |
| `plugins-dynamic-dispatch` | Plugin discovery/import, hooks/middleware, context providers, direct tool registration/dispatch and background discovery | **enforced**: `process-view`, `host-home-refusal`, `host-service-refusal`. Arbitrary plugin Python executes inside the admitted process. Model-visible tool filtering is not enforcement. Host plugin discovery for a bound home is refused at guarded home/service admission. |
| `mcp-local-and-remote` | MCP config/cache, local stdio executable/env/cwd, dynamic tool registration and direct calls; HTTP peer | **enforced**: `process-view`, `external-peer-boundary`. A local MCP subprocess inherits the view. HTTP/remote MCP server authority is outside the mount policy; direct client bridges are not certified by missing credentials. |
| `memory` | Builtin memory files, provider discovery/import/recall/save, backup/curator and profile lifecycle notifications | **enforced**: `process-view`, `trusted-creation`, `external-peer-boundary`. Builtin and local provider I/O inherit the view. Native confined creation returns before notifying the ordinary owner-side provider. Remote providers have their own authority. |
| `session-recall` | Session SQLite/WAL/journal access, explicit profile selector and embedded profile/session links | **enforced**: `process-view`, `host-target-refusal`. Requested profile DB is resolved inside the admitted namespace. Read-only SQL alone is not isolation. A host-injected DB object is a trusted caller input and is not covered by this namespace claim. |
| `session-persistence-and-results` | Session/transcript/trajectory storage, context archive, state DB, logs, result spillover, scratch/cache and todo state | **enforced**: `process-view`. All local stores/helpers live under the admitted view. /tmp is a launch-private tmpfs, not persistent W. Mapping is not a promise that persistence behavior is already qualified. |
| `delegation` | Child agent direct tools, async registry, context/image inputs, backend subprocess and child transcript | **enforced**: `process-view`, `external-peer-boundary`. Local child agents/threads/processes inherit the view. External delegation backends must not be called a locally confined process. |
| `cron-script-and-agent` | Job store/script source/workdir/interpreter, script-only execution, agent execution, prefills/results/logs/delivery and detached worker | **enforced**: `process-view`, `host-service-refusal`, `external-peer-boundary`, `host-target-refusal`. In-view scheduler/script/agent descendants share the boundary; owner-side ticking excludes bound homes. Neither no_agent nor paused job status is a filesystem security boundary. |
| `kanban-workers-and-attachments` | Board DB, task workspace, attachments, task bodies/outputs and dispatched worker source | **enforced**: `process-view`, `host-service-refusal`, `external-peer-boundary`. In-view kanban tools access only the view. Host watchers use profile service enumeration. This mapping does not release any held board work. |
| `attachments-ingress-egress` | User/agent attachments, local source resolution/staging, image replay, media fetching and delivery | **enforced**: `process-view`, `host-service-refusal`, `external-peer-boundary`, `host-target-refusal`. Local staging belongs to its process. In-view sources are confined; owner-side gateway admission must reject bound-profile serving before staging. A remote receiving service is not locally confined. |
| `connector-staging-and-dispatch` | Connector local upload inputs/read_bytes, output downloads, MCP catalog/install/config/auth state and hosted transport | **enforced**: `process-view`, `external-peer-boundary`. stage_inputs reads and save_outputs writes in the caller view. Remote hosted tools operate remotely and are not certified by local staging or tool visibility. |
| `external-acp` | External ACP command/cwd/env, client-side file read/write handling, returned media and viewer staging | **enforced**: `process-view`, `host-home-refusal`, `host-service-refusal`, `external-peer-boundary`, `host-target-refusal`. Local ACP child and client I/O are in-view. An existing gateway/external process is a separate trust domain, not implicitly confined by a client namespace. |
| `browser-and-vault` | Browser Python/CLI, file upload/download, screenshots/workspace, CDP and saved-login/vault paths | **enforced**: `process-view`, `external-peer-boundary`. Local browser helpers/children inherit the view. Existing browser/CDP/cloud/vault peers do not. Launcher does not forward CDP, display, host sockets or credentials, and has a private network namespace. |
| `computer-use` | Desktop backend launch, screenshots/cache/private file writes and desktop input/automation | **enforced**: `process-view`, `external-peer-boundary`. Local backend and cache I/O inherit the view; a separately privileged desktop driver is an external peer, not a filesystem boundary. |
| `desktop-callbacks` | Preview/browser actions, projects, panes, terminal read/window capture, tours/tips/theme, dialogs and callback-carried requests | **enforced**: `process-view`, `host-service-refusal`, `external-peer-boundary`. Callback code in the admitted process stays confined. Cross-process UI/preview callbacks require their own server admission; host serving of bound homes is refused. No callback is promoted to a filesystem ACL. |
| `media-model-tools` | Local image/video/audio inputs, output paths, conversion/subprocesses, provider staging and analysis cache | **enforced**: `process-view`, `external-peer-boundary`. Every local source read/output write is in-view; provider remote storage and service-side tools have separate authority. |
| `web-and-messaging` | Web extraction/search result files/cache; Discord/Feishu/Yuanbao messaging sources and reaction routing | **enforced**: `process-view`, `external-peer-boundary`. Local config/attachment/cache I/O belongs to the view; remote APIs are not host filesystem enforcement. UI visibility, API authentication and config checks are not the boundary. |
| `auth-config-and-root-fallback` | Config/dotenv, auth stores/locks/keyrings, root credential fallback, provider plugins, setup/package/runtime preparation and shell hooks | **enforced**: `process-view`, `host-home-refusal`, `external-peer-boundary`, `host-target-refusal`. The admitted HOME and HERMES_HOME contain only W-owned profile state; sanitized env and private root prevent a root/default credential path from reading the owner host. Owner-side provisioning remains trusted, not a credential-forwarding exception. |
| `kernel-handles-and-services` | Inherited/passed FDs, proc aliases, filesystem objects, sockets, devices, namespace/mount/privilege interfaces | **enforced**: `process-view`, `external-peer-boundary`. Binding validation, curated runtime, private proc/dev/network, closed inherited FDs, capabilities and seccomp are the mapped enforcement. Exhaustive syscall/FD/broker controls remain separate qualification tasks, not inferred passes. |
| `tool-dispatch-branches` | Sequential/concurrent/segmented calls, registry, deferred/tool_call, connectors and inline executors | **enforced**: `process-view`. Every local dispatch branch executes inside the admitted process, including branches bypassing ToolRegistry.dispatch. Schema visibility, middleware, approvals and tool search are not security boundaries. |
| `host-explicit-profile-selectors` | Dashboard config/skills/staged uploads, TUI/WS tickets, direct profile DB bootstrap, explicit-home secret hydration and explicit foreign recall | **refused**: `host-target-refusal`. Roster filtering is not enough. These target-selector seams now explicitly refuse marked bound homes before target effects, rather than relying on a later home getter. Direct operator path APIs remain distinct. |
| `operator-administration` | Owner profile show/clone/import/export/rename/delete, backup/adopt/repair/checkpoint/worktree, update fleet enumeration and metadata listings | **trusted-control-plane**: `operator-control-plane`, `process-view`. Explicitly accounted trusted control-plane surfaces, not falsely called refused. A confined caller is still confined; an owner invoking raw administrative APIs is trusted. No customer multi-user policy is claimed. |
| `remote-backends-and-code-rpc` | Local/docker/SSH/sandbox/plugin terminal construction; persistent remote kernel and per-call fallback; RPC tool callback to owner | **enforced**: `process-view`, `external-peer-boundary`. Initial TERMINAL_ENV=local is not a backend security policy. Local setup/RPC handlers inherit the admitted view; remote backend authority does not. No host broker/network/credentials are forwarded. Existing remote agents or services are not qualified by local inheritance. |
| `plugin-host-and-provider-proxies` | Plugin host subprocess/launcher prefix, category provider proxies, hosted profile extraction and plugin code loading | **enforced**: `process-view`, `external-peer-boundary`. The normal plugin host is a child, not automatically an outside service or a sandbox. Local Python/children stay in-view. Configured external launcher/broker authority is separately constrained by available transport and is not certified. |
| `configured-shell-hooks` | Configured pre/post tool, context/pre-LLM/response/verify hooks; inline and subprocess hook sources | **enforced**: `process-view`. Hooks can perform I/O without a model-visible file call. Their local callbacks/commands execute under admission; consent/allowlists are not the filesystem boundary. |
| `browser-branch-topology` | Local harness/Chromium; existing/foreign CDP attachment; real-profile snapshot; sandbox backend; cloud/plugin browser provider and browser data directory | **enforced**: `process-view`, `external-peer-boundary`. Local launcher/copy/cache effects inherit process-view. Existing CDP, cloud and plugin browser peers do not. A browser profile/session name is not confinement; host transports/profile bytes are not forwarded by run_bound. |
| `desktop-external-emitter` | Desktop emitter and injected callbacks, native driver embedded daemon and machine-wide CLI fallback | **enforced**: `process-view`, `external-peer-boundary`. A local embedded driver subprocess inherits the view; an already running driver/UI receiver does not. No host display/daemon transport is supplied. This map does not assert host desktop automation was exercised. |
| `media-source-translation` | Direct local media reads, bounded host byte reads, data/HTTP inputs, container source translation, staged uploads and outbound media delivery | **enforced**: `process-view`, `host-target-refusal`, `external-peer-boundary`. Source translation is a separate route from ACP staging. Local byte/cache/staging effects inherit process-view; an owner-side named upload uses the explicitly guarded web selector. |
| `memory-provider-lifecycle` | Provider initialization/prefetch/recall/sync, memory-manager tool dispatch, session-end hooks, curator and hosted provider objects | **enforced**: `process-view`, `external-peer-boundary`. Builtin storage alone is not the whole memory surface. Local provider callbacks/background work inherit admission; remotely executed provider operations do not. |
| `module-worker-entrypoints` | Direct module/script gateway, scheduler, managed worker, kanban worker and plugin host child entry | **enforced**: `process-view`, `host-home-refusal`, `host-service-refusal`, `host-target-refusal`. A worker actually spawned inside admission inherits the process view. A standalone host invocation is not automatically relaunched by early_dispatch: guarded home/service/target admission refuses a bound registration, while trusted explicit host bootstrap inputs are not an untrusted caller API. |

The JSON records the concrete source symbols, registering modules, exact registration expressions, table-driven registration identities and route-specific qualification limits. The validator rejects lost/changed registrations, missing tool modules, CLI/parser/script drift, missing reviewed non-tool roots, broken anchors, changed boundary source identities and incomplete historical reconciliation. It is not a static security theorem or discovery of every possible dynamic plugin function. Newly installed code still inherits admission; behavior qualification must cover its actual roles.

## Admission and external-service limits

- Only hermes_cli.main module execution or recognized executable basenames reach early_dispatch before bootstrap. Legacy hermes-agent, ACP viewer and direct module workers must not be described as automatic confined relaunches.
- early_dispatch profile-flag scan differs from main._scan_profile_flag: it does not share stop-at-double-dash, option-value and MCP --args handling. This is recorded selection/compatibility risk, not a demonstrated namespace escape or a reason to mark later selector tests passed.
- profiles_to_serve filters bound host service targets; update_receipt._profile_homes does not. The latter is owner fleet inspection, not authorization to execute a user profile.
- A systemd-run --user --scope path is not presumed to be a manager-spawned outside process. Local scope semantics and other external service launchers must be distinguished.
- This is not a general security ACL for arbitrary trusted host code supplying explicit file paths, cached DB/environment objects or forging admission inputs.
- All enforced local routes require native admission first. A tool registration or available dependency is not proof of successful invocation or outside refusal.
- A remote service is not confined by a client mount namespace. No external credentials, privileged peer, paid model, network service or host file transfer was provisioned for this mapping.
- Do not infer missing route safety from missing credentials. Local peer behavior, useful positives, negative target witnesses and authority controls belong to exact later rows.
- Runtime executables, applets, builtin variants and syscall roles remain in their individual inventories; this map supplies their admission boundary, not their per-operation results.

## Reuse

Reuse current whole-process native launcher, guarded home resolution, native tool discovery layout and service exclusion. No replacement isolation design or new provider. Upstream Bubblewrap explicitly makes policy the caller responsibility and warns about external sockets/services.

Add explicit source map and a source-only drift/coverage check. Existing execution probes stay separate.

- https://github.com/containers/bubblewrap
- https://github.com/NousResearch/hermes-agent/pull/143756
- https://hermes-agent.nousresearch.com/docs/llms.txt

## Written task 1.02 verification contract

Run in the existing VM checkout and shared venv with `HERMES_DISABLE_LAZY_INSTALLS=1`. Do not launch a second runtime, model, provider, host desktop or remote service. Do not run the whole-phase human suite for this row.

1. Run `.venv/bin/python phase1/native_route_map.py`. Expected: exit 0, `mapping_complete: true`, no errors, the enumerated counts above, and `behavioral_confinement_accepted: false`.
2. Run `.venv/bin/python -m pytest tests/test_native_route_map.py tests/test_native_route_refusal.py -q`. Expected: all checks pass. Contrast cases must detect missing/changed registrations, a dropped non-tool root, a broken/changed enforcement anchor, lost historical reconciliation and parser/script drift. Synthetic registered bound homes must be refused before host target effects; ordinary homes remain selectable/hydratable.
3. Inspect the task-only production diff in `hermes_cli/web_server_profiles.py`, `hermes_cli/web_server_cron.py`, `hermes_cli/env_loader.py`, `tui_gateway/server.py`, `tui_gateway/methods_profiles.py`, and `tools/session_search_tool.py`. Expected: reuse `guard_home`; no new policy bypass, broad owner administration ban, fallback-to-owner execution, external call, credential forwarding or phase release.

The refusal tests execute the exact selected TUI/web function bodies from source AST to avoid importing/starting an offline server with a missing `aiohttp` dependency. They use real profile lookup/marker enforcement and real explicit-home hydration where available. They are **seam execution**, not live HTTP/WS workflow qualification. The existing native admission and cached-file helper regressions are retained separately.

Results are retained in `phase1/evidence/task-1.02-route-map-final-checks.json` and `phase1/evidence/task-1.02-independent-review.json`. These artifacts concern only 1.02, not the independent whole-phase execution required by 1.77.

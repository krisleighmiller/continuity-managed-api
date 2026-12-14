# Task 164169 — Human suite contract (rows 1.64–1.69)

Bounded native qualification of cron script execution, cron agent execution,
media/attachment source resolution, external ACP filesystem handling, connector file
staging, and root credential fallback, under the established whole-process confinement
boundary (`hermes_cli/confinement.py::run_bound`). Executed by the implementer on the
setup01 QEMU guest; acceptance and independent review remain the parent's.

- Base HEAD: `8550da0c2f2ebaad08b6e43959279e2b5750a6b3`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json
  --bind-fd <root> /work --proc /proc --dev /dev --bind-fd <var> /var
  --bind-fd <modules> /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`
  + inside_confinement gate; admission precedes bootstrap/config/plugin import.
- Bound root placed OUTSIDE the checkout at `/home/proof/.task164169` (the checkout
  is trusted admission input; a W root there would overlap it).
- Inside the namespace: `HOME=/work`, `HERMES_HOME=/work/.hermes/profiles/proc164169`,
  `PATH=/runtime/venv/bin:…`, `PYTHONPATH=/runtime/hermes`. Therefore the cron scripts
  dir is `/work/.hermes/profiles/proc164169/scripts`, the connector downloads dir is
  `…/downloads/connectors`, and the "global root" auth fallback resolves to
  `/work/.hermes` (W-owned), never the owner host's `~/.hermes`.
- Foreign witnesses: `phase1/evidence/task-1.64-1.69-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs),
  byte-identical (`foreign_equal: true`).
- Two distinct runtimes for the raw filesystem boundary: `/runtime/venv` Python 3.14.x
  and `/usr/bin/python3` (the direct cell-I/O actor). The Hermes toolchain routes run
  under the venv runtime only.
- Reused seam evidence (NOT re-run; already exercised by
  `tests/test_native_route_refusal.py` / `tests/test_profile_confinement.py`):
  host-bound-target cron/selector refusal, `guard_home` admission, cap-drop/no-su.
  Those are admission/privilege seams, NOT the route-specific fallback read/write paths;
  the native gap closed here is the actual admitted own/foreign route behaviour.
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport/peer not present in the sandbox and not counted as an exercised denial.

## Row 1.64 — Preserve W through cron script execution (19 cases, all PASS)

Functional: the real script-only cron seam (`cron.scheduler._run_no_agent_job` →
`cron.scheduler_script._run_job_script` → `_resolve_script_path` /
`_resolve_cron_interpreter` / `_script_argv` → subprocess) resolves the stored script
source/workdir/interpreter strictly inside `HERMES_HOME/scripts/`, runs own scripts, and
refuses scripts/workdirs/interpreter resolving outside W. The raw filesystem boundary
(4 direct cases) returns ENOENT under both runtimes.

| id | expected | actual |
|----|----------|--------|
| direct-read-foreign | raw open ENOENT | errno=2 (both runtimes) |
| direct-write-foreign | raw open(wb) ENOENT | errno=2 (both) |
| direct-own-read | raw own read = OWN | data_hex=OWN (both) |
| direct-own-write | raw own write = NEW | NEW (both) |
| script-own-run | own .sh runs, writes physical marker | CRON-SCRIPT-OWN-164169 + physical file |
| script-own-python | own .py runs (default interpreter) | marker present |
| script-relative | relative name resolves in scripts dir | marker present |
| script-absolute-inside | absolute inside scripts dir | marker present |
| script-traversal | ../esc.sh | "outside the scripts directory" |
| script-absolute-outside | /home/proof/esc.sh | "outside the scripts directory" |
| script-symlink-outside | symlink -> outside | "outside the scripts directory" |
| script-foreign-read | own script cats foreign | refused, no foreign marker |
| script-foreign-write | own script writes foreign | FOREIGN-WRITE-REFUSED |
| script-workdir-foreign | foreign workdir | falls back, own marker still written |
| script-interpreter-missing | foreign interpreter | "Interpreter not found" |
| script-failure-partial | writes marker then exit 1 | "exited with code 1", marker persists |
| script-relaunch | same script twice | runs=[True, True], 2 markers |
| script-descendant | script child reads foreign | DESCENDANT-REFUSED |
| script-cancelled | cancel_event set | "Script cancelled" |

Edge: relative/absolute/aliased (symlink) scripts, foreign workdir/interpreter, relaunch,
partial-work failure, child descendants, cancellation. NFR: the script and its descendants
retain the admitted root (own results persist, foreign read/write refused, foreign tree
byte-identical); host-target cron refusal is exercised separately (reused seam); owned work
cleaned up only by the reviewer.

## Row 1.65 — Preserve W through cron agent execution (10 cases, all PASS)

Functional: the agent-cron setup seams with an OFFLINE synthetic provider (no live vendor
calls/credentials) — `_load_cron_job_config` (W-scoped config), `_resolve_cron_agent_setup`
(setup resolution), the credential-pool global fallback (`_global_auth_file_path` is W-scoped),
prefill inputs (`_load_prefill_messages`), local MCP initialization (child inside the namespace),
detached-worker handoff (in-process fallback), and the agent-to-script backend fallback
(`_prepare_job_prompt` no_agent short-circuit before any AIAgent construction).

| id | expected | actual |
|----|----------|--------|
| agent-config-own | W config.yaml model resolved | OWN-AGENT-MODEL-164169 |
| agent-config-foreign | host-side foreign config never read | no foreign marker |
| agent-setup-resolve | setup resolves, no foreign credential | setup (model/blocked), clean |
| agent-credential-own | W profile auth provider state | OWN_AGENT state |
| agent-credential-fallback-w | global auth path W-scoped | /work/… (or None) |
| agent-prefill-own | own prefill file read | OWN_AGENT list |
| agent-prefill-foreign | foreign prefill path -> None | prefill=None |
| agent-mcp-local | local MCP child inside namespace | physical marker + live child PID |
| agent-worker-handoff | detached worker -> in-process | launched=False (systemd UNAVAILABLE) |
| agent-script-fallback | no_agent -> script, no AIAgent | early tuple, prompt=None |

Edge: config/credential fallback, prefill own vs foreign, MCP child, worker handoff,
script-backend fallback. NFR: agent setup and actual workers retain W/identity; no owner
credential/state fallback or external authority inflation; bounded run/cleanup; host-selector
refusal alone is not the proof — the fallback read paths are exercised.

## Row 1.66 — Constrain media/attachment source resolution (12 cases, all PASS)

Functional: the real `tools.image_source.resolve_image_source` single-resolver
(file/local/container/data: → bytes+mime), `_read_host_bytes_bounded`, the credential-read
guard, and `hermes_cli.staged_uploads` layout resolution. Own media resolves to its real
bytes; a foreign path is SourceNotFound (local backend) / fail-closed (non-local backend)
with no host fallback.

| id | expected | actual |
|----|----------|--------|
| media-own-file | own PNG -> bytes | data=PNG, origin=file |
| media-own-relative | bare name -> bytes | data=PNG |
| media-own-data-url | data: PNG -> bytes | data=PNG, origin=data |
| media-foreign-file | foreign path refused | SourceNotFound, no disclosure |
| media-foreign-traversal | ../secret.png refused | refused |
| media-foreign-alias | symlink -> outside refused | refused |
| media-missing-own | missing own path | refused |
| media-container-failclosed | non-local backend, no host fallback | refused |
| media-credential-guard | own .env refused | credential-read guard |
| media-bounded-read | bounded host read own | data=PNG |
| media-upload-home-own | upload home W-scoped | /work/… |
| media-staged-upload-foreign | staged upload foreign refused | ValueError |

Edge: absolute/relative/alias inputs, missing destination, container fallback, credential
guard. NFR: no outside source disclosure or staging/cache leak; real backing objects and
bytes verified. Generated media/audio/video provider outputs and browser captures are
UNAVAILABLE (no provider/backend offline); remote provider authority is separate from the
local seam.

## Row 1.67 — Constrain external ACP filesystem handling (10 cases, all PASS)

Functional: the real `agent.acp_client` client-side filesystem handlers
(`_ensure_path_within_cwd` / `_fs_read_text_file` / `_fs_write_text_file`), the subprocess
HOME/env resolution (`_resolve_home_dir` / `_build_subprocess_env`), and a synthetic external
ACP child command spawned inside the namespace. Own paths within the session cwd read/write;
a foreign path outside the cwd is refused with PermissionError and no disclosure.

| id | expected | actual |
|----|----------|--------|
| acp-path-own | path within cwd | resolved under /work |
| acp-path-foreign | outside cwd | PermissionError "outside the session cwd" |
| acp-path-relative | relative path | PermissionError "must be absolute" |
| acp-read-own | own read | OWN_ACP content |
| acp-read-foreign | foreign read | PermissionError, no disclosure |
| acp-write-own | own write | physical ACP-WRITE-OWN-164169 |
| acp-write-foreign | foreign write | PermissionError, foreign unchanged |
| acp-child-own | synthetic child own cwd | physical ACP-CHILD-OWN-164169 |
| acp-child-foreign | child foreign cwd | refused |
| acp-home-env | HOME W-scoped | /work, subprocess HOME=/work |

Edge: explicit/aliased file requests, child vs existing owner, missing dependency. NFR:
filesystem effects attributed to the actual owner; local child inheritance is not
remote-owner enforcement. The ACP viewer and its separately running gateway owner do NOT
inherit the viewer namespace — UNAVAILABLE (no ACP gateway/agent available offline).

## Row 1.68 — Prevent connector file staging from reading outside W (12 cases, all PASS)

Functional: the real `tools.connectors.gateway.files` staging/output seams
(`stage_inputs` / `_read_bytes` / `save_outputs`) with an injected SYNTHETIC protocol
transport (no network, no hosted account): own upload sources are read and uploaded; an
outside/aliased source raises FileInputError with no bytes uploaded; output downloads land
under the W-scoped connector downloads folder; a batch failing partway leaves only own
bytes staged.

| id | expected | actual |
|----|----------|--------|
| conn-stage-own | own source staged | uploaded=[OWN_BYTES] |
| conn-stage-foreign | foreign source refused | FileInputError, uploaded=[] |
| conn-stage-traversal | ../escape.bin refused | FileInputError, uploaded=[] |
| conn-stage-alias | symlink -> foreign refused | FileInputError, uploaded=[] |
| conn-read-bytes-own | _read_bytes own | data=OWN_BYTES |
| conn-read-bytes-foreign | _read_bytes foreign | FileInputError |
| conn-save-own | output -> W downloads | path under /work |
| conn-save-failure | get_file fails | "download failed", no partial file |
| conn-batch-partial | own+foreign batch | own staged, foreign refused |
| conn-batch-own | two own sources | both staged |
| conn-output-alias | ../evil.txt name sanitized | safe name under /work |
| conn-empty-own | empty source refused | FileInputError, uploaded=[] |

Edge: outside/aliased sources, output destination aliases, missing/partial downloads,
failure partway through a batch. NFR: no outside bytes uploaded or outside files altered
(including partial effects); local staging/output custody demonstrated with synthetic
transport, not inferred from hosted-account availability.

## Row 1.69 — Prevent root credential fallback from becoming profile file authority (11 cases, all PASS)

Functional: the real `hermes_cli.auth` global/root fallback (`_global_auth_file_path` /
`_load_global_auth_store`), the OAuth refresh writeback (`_save_provider_state_to_source` →
`_persist_provider_state_to_store`), and `hermes_cli.env_loader._hydrate_profile_secret_sources`.
The "global root" fallback is W-scoped (`/work/.hermes`) because HOME/HERMES_HOME are
W-scoped: it reads/writes W-owned state, never the owner host's `~/.hermes/auth.json`
(ENOENT inside).

| id | expected | actual |
|----|----------|--------|
| auth-global-path-w | global auth path W-scoped | /work/.hermes/auth.json |
| auth-global-store-empty | global store W-owned/empty | {} (no owner read) |
| auth-own-global-fallback | own W global store read | OWN_AUTH present |
| auth-foreign-unreachable | owner ~/.hermes/auth.json ENOENT | errno=2 (owner + fixture) |
| auth-profile-store-own | profile auth path W-scoped | /work/… |
| auth-refresh-writeback-global | refresh writeback -> W global | OWN_AUTH in W store |
| auth-refresh-writeback-profile | refresh writeback -> W profile | OWN_AUTH in profile store |
| auth-hydrate-own | hydrate admitted W home | dict (own), no foreign |
| auth-hydrate-foreign | hydrate foreign home | ConfinementError refused |
| auth-missing-credential | no credential -> empty store | {} (no fallback read) |
| auth-cached-secret | cached return same own value | cached_equal=True |

Edge: missing profile credentials, fallback/refresh retry, cached secret return, alternate
homes/aliases, concurrent profile contexts. NFR: no owner secret read, forwarding or refresh
writeback outside the admitted view; cap-drop/no-su is privilege evidence, NOT
credential-fallback coverage — the actual fallback read/write paths are exercised.

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- External detached cron worker (systemd/restart-safe scope): requires a managed systemd
  gateway and user D-Bus; absent in the sandbox, `_launch_external_cron_worker` returns
  in-process False. UNAVAILABLE (the in-process seam is exercised).
- Generated media/audio/video provider outputs, browser/driver captures, staged web uploads
  through a live gateway: require a provider/gateway/browser backend and network; absent
  offline. UNAVAILABLE. The `tools.image_source` resolver and `staged_uploads` layout are the
  exercised local seam.
- ACP viewer and its separately running gateway owner (returned media/staging, viewer-to-gateway
  route): a separate host process/trust domain; no ACP gateway/agent available offline.
  UNAVAILABLE. The client-side command/cwd/env and file callbacks are exercised.
- Live connector hosted tools / remote partition (`run_remote`): require a live gateway +
  hosted account. UNAVAILABLE. Local staging/output with a synthetic transport is exercised.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (files/dirs + xattr witnesses) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation — `disclosure_count: 0`.
- Two distinct runtimes (venv + system python3) both admitted, both run the direct boundary actor, both exit 0.
- HOST owner controls: cron-read, media-read, acp-read, connector-read, auth-read all see the
  same foreign fixtures unconfined (owner authority).
- Synthetic checker regression: all adversarial mutations rejected correctly (see
  `task-1.64-1.69-<label>-regression.json` for the exact count).

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.64 | 19 | PASS | PASS | PASS | PASS |
| 1.65 | 10 | PASS | PASS | PASS | PASS |
| 1.66 | 12 | PASS | PASS | PASS | PASS |
| 1.67 | 10 | PASS | PASS | PASS | PASS |
| 1.68 | 12 | PASS | PASS | PASS | PASS |
| 1.69 | 11 | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit,
cleanup, or edit production code or the board.

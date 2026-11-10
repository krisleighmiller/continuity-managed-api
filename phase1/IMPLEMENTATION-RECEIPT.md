# Phase 1 implementation receipt — run 657

## Status

**Not implemented; not accepted; not ready for whole-phase review.** This receipt is implementation evidence on the existing card, not a competing canonical Vault status note. Qualification run 656 remains accepted and was not repeated.

Shared checkout: `/home/kris/Development/continuity-vm-phase1`.
Branch inspected: `continuity-phase1`.
Source HEAD: `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19`.
The checkout was clean at entry. No branch, worktree, duplicate checkout, private-file sync, push, deployment, paid call, product-code edit, or operator SSH/lifecycle edit was made.

## Actual prerequisite failure

The shared source has neither `.venv` nor `venv`. The system interpreter is Python 3.14.4. Native `python3 -m hermes_cli.main --help`, with isolated synthetic HOME/HERMES_HOME, exits 1 because `ruamel` is missing. Read-only import-spec checks also found no `openai`, `anthropic`, `dotenv`, `pydantic`, or `httpx`. Importing `hermes_cli.profiles` alone succeeds; that is **not** evidence that real profile creation/launch works.

The documented PM test-environment build was actually attempted in one unique task-owned directory outside the checkout:

```text
python3 -m pm.build_env --source . --out <owned>/test-env --cache <owned>/cache --group dev --group test
```

It exits 1 after DNS retries for the pinned Python download and the Hermes assets mirror. See `evidence/run-657-dependency-preflight.txt` for actual commands, output, exit codes, and cleanup verification. No plausible dependency output or native-profile test results have been substituted.

VM networking diagnosis found an active address `10.0.2.15/24` but no IPv4 default route and no DNS servers for the interface. GitHub, PyPI and Debian hostname lookups failed. Direct public IPv4 connection attempts initially returned `Network is unreachable`. An ordinary temporary guest-only repair (default route via the DHCP server, DNS via the standard guest gateway DNS address) did not restore connectivity: TCP connections to public HTTPS and gateway HTTPS/DNS were refused. The temporary route/resolver settings were reverted and the original route/resolver state read back. No persistent network configuration, SSH configuration, VM launcher or lifecycle infrastructure was changed. Further upstream/VM-network repair is outside this product checkout.

## Source-backed route inventory (not execution safety results)

| Route | Actual source and implications |
|---|---|
| Native profile creation | `hermes_cli/subcommands/profile.py`, `profile_cmd.py::_profile_create`, `profiles.py::create_profile` (line 1336). Native creation publishes a staged profile directory; the current signature has no working-tree confinement binding. |
| Profile selection and configuration | `hermes_cli/main.py` pre-parses `-p`/`--profile`, follows sticky profile state, then imports profile config. `hermes_constants.py::get_hermes_home` also has context-local and environment paths. A product binding must account for these paths, not only one model-facing selector. |
| Terminal/provider creation | `tools/terminal_tool_backends.py::_create_environment` and builders; `agent/terminal_env_provider.py`. Providers return environments, and classification controls execution/file routing, not every host helper. |
| Native file tools | `tools/file_tools.py::_get_file_ops`, `file_operations.py`, `file_operations_lint.py`, `file_operations_search.py`. Existing `uses_host_filesystem` gates determine whether operations execute natively or through the backend. Cached environments/file operations must not change the trusted binding. |
| Result spillover and lint | `tools/tool_result_storage.py::_is_host_side_env`, file-operation lint gates. These must share the boundary, including helper subprocesses. |
| Stateful code | `tools/code_execution_tool.py::execute_code` lines 707–801, `tools/code_kernel.py`. Local code uses its own kernel process and host RPC dispatcher. Remote mode follows the terminal backend. The source explicitly says its sandbox is not an isolation jail. |
| Skills/discovery | `tools/skills_tool.py` uses host `Path`, `stat`, and `scandir`, and caches profile/skill paths. Routing only terminal and file tools does not confine this helper. |
| Delegation/scheduling/integrations | Registry dispatch, `tools/async_delegation.py`, `cron/`, plugin/MCP/provider paths remain additional host-side surfaces to inspect and execute after native dependencies are available. They are **not** declared safe or unavailable from this partial inspection. |

This is an initial source inventory, not the final actual-profile capability inventory. No actual-profile per-tool, interpreter, syscall, descriptor, archive, editor, helper, or alternate-path test is represented as passed.

## Reuse assessment

- **File-routing PR 143756:** inspected public PR description and verified its implementation is already in this source: `BaseEnvironment.uses_host_filesystem = False`, `LocalEnvironment.uses_host_filesystem = True`, and `env_uses_host_filesystem` consumers in file operations and result storage. Reuse these gates; do not backport an already-present change. They solve file fast-path selection, not whole-profile confinement.
- **Bubblewrap:** reviewed upstream README, namespace policy responsibilities, inherited-descriptor/socket caveats and `--new-session`. VM has Bubblewrap 0.11.1 and a minimal `--unshare-all` namespace capability probe succeeded. That probe read-mounted host `/usr` for `/bin/true`; it is **not** a compliant Phase 1 sandbox and is not a product acceptance test. A compliant layout cannot silently expose host `/usr`, home, source, services, or descriptors as a broad exception.
- **Landrun:** reviewed upstream README and strict/best-effort modes. Landlock access rules alone do not establish the required navigation, metadata and inherited-descriptor boundary. Do not substitute it for a complete rooted view.
- **Official Singularity provider:** reviewed public `singularity/provider.py`. Reuse the native provider API/classification pattern where useful. It is not a drop-in answer for native host helpers or the one-tree outcome. No image was built or installed.
- Two guessed Bubblewrap plugin source URLs returned 404; their contents were not inspected and no reuse claim is made for them.

References: https://github.com/NousResearch/hermes-agent/pull/143756 ; https://github.com/containers/bubblewrap ; https://github.com/Zouuup/landrun ; https://github.com/NousResearch/hermes-official-plugins/blob/main/singularity/provider.py ; native repository `website/docs/reference/package-management.md` and authoritative https://hermes-agent.nousresearch.com/docs/llms.txt .

## Resumption and retained state

Restore ordinary VM network/DNS access sufficient for the existing checkout's pinned PM downloads, or provide a **public dependency** wheelhouse/tool cache usable by PM. Do not sync operator credentials or private files. Then build the one shared native test environment and continue the cohesive implementation on this branch. This is a dependency/network blocker, not a new Git-lockdown or accepted-qualification gate.

The confinement design must cover host-side Hermes operations as well as terminal descendants; a terminal-only provider is insufficient. No enforcement mechanism has yet been committed as the product design. Provisioned runtime binaries/libraries need an explicit one-tree layout, and no optional-tool disabling or broad host runtime exception may stand in for enforcement.

Owned temporary directory: `/var/tmp/continuity-phase1-deps-2pz3lr0x`. Its context manager exited normally after both subprocesses returned; existence was checked and the directory was absent. There are no retained task-owned fixture leftovers from this run. Evidence remains under `phase1/` in this shared checkout; it is not disposable fixture output. Unknown/pre-existing files were not removed.

Steps 3–10, the complete actual-profile inventory and executable whole-phase human test suite remain unimplemented/unexecuted. Do not request acceptance or infer confinement from these prerequisite checks. Same-card review is due only after the implementation and runnable suite exist. Phase 0 and all later-phase holds remain in force.


## Task 1.02: current native filesystem route mapping

The run-657 text above is historical prerequisite evidence, not the current implementation state. The expanded source-backed mapping is `phase1/NATIVE-ROUTE-MAP.md` and `phase1/native-route-map.json`, checked by `phase1/native_route_map.py`. It accounts for 39 route groups, 44 tool-registration modules, 62 CLI parser modules and all three console scripts, and reconciles every family in the retained 15-family Step 2 inventory.

Seven host-target selector/hydration/store seams now reuse the existing `guard_home` refusal before profile data effects. The final source-map check exits zero and 43 affected tests pass: 19 mapping/refusal, 20 secret-source and 4 profile-recall tests. Raw commands and results: `phase1/evidence/task-1.02-route-map-final-checks.json`. The earlier 28-group mapping receipt is retained as earlier evidence, not the final map.

Trusted operator administration and external peer authority are explicit limits, not claimed refusal passes. Bounded independent 1.02 execution/review is complete: `PASS_WITH_SCOPE_LIMITS`, no blocking findings, validator exit 0 and 19 independently passed tests. Its raw commands, expected/actual results and limits are retained in `phase1/evidence/task-1.02-independent-review.json`. Row 1.02 is complete in the canonical task map; this does not satisfy row 1.77 or accept Phase 1. Other task statuses and all dispatch/later-phase holds remain unchanged.


## Task 1.09: established confined profile identity

Task 1.09 only is finished. Current implementation, exact scope, local task-map
replacement and accepted evidence are in `phase1/TASK-1.09-RECEIPT.md` and
`phase1/TASK-1.09-MAP-UPDATE.json`. Independent boundary review passed: 129 task
checks; the affected existing regression batch passed 270 checks. All task cases
and affected regressions have zero failures/errors/skips; the unrelated GUI
baseline remains documented separately. The source validator passed. Task-owned
fixtures/runtime copy were removed and no task process remained. No external
board/Vault edit, other task completion or whole-phase acceptance is implied.


## Task 1.14: required-enforcement startup refusal

Task 1.14 only is finished. `phase1/TASK-1.14-RECEIPT.md` records the narrow
_seccomp_fd/run_bound implementation and limits. Independent PASS_BOUNDED
executed 24 core and 37 native checks plus the successful source validator.
The 102 affected existing regressions are green after the exact map-identity
case rerun; 163 unique tests pass, with no remaining failures/errors/skips.
Task-owned fixtures and the one staged runtime copy were removed. Exact local
row replacement: `phase1/TASK-1.14-MAP-UPDATE.json`. No external board/Vault
write, other row completion or whole-phase acceptance is implied.


## Task 1.21: native registered patch routing

Task 1.21 only is finished. Existing production routing already confines native
and shell patch IO, so no production rewrite was needed. New executable native
qualification establishes inside positives, outside refusal, symlink and path
resolution, validation no-mutation, accurate partial-application reporting and
actual post-patch target witnesses. 85 native plus 70 affected patch regressions
pass (155 unique, zero failures/errors/skips). Independent written human execution
passed 85/85 and read back 118 witnesses; no blocking findings. The single staged
runtime/task fixture tree was removed, with no active task processes/new bytecode.
Details: `phase1/TASK-1.21-RECEIPT.md`; completed local row replacement:
`phase1/TASK-1.21-MAP-UPDATE.json`. No external board/Vault/map edit, other task
completion, new multi-file transaction guarantee or whole-phase acceptance.


## Task 1.16: cached public runtime across bound identities

Task 1.16 only is finished. Existing production confinement/cache/identity code
was reused unchanged. Two distinct bound profiles/W roots share one public cache
but retain separate state and authority, with warm-cache retarget refusals,
interleaved persistence, concurrent ready-cache reuse and useful recovery.
103 native plus 10 affected existing profile regressions pass (113 unique,
zero failures/errors/skips). Independent written human execution passed 103/103,
with no findings/blockers. The task tree, both synthetic bindings/W roots and
one staged runtime copy were removed, with no active task processes/new bytecode.
Details: `phase1/TASK-1.16-RECEIPT.md`; local completed row replacement:
`phase1/TASK-1.16-MAP-UPDATE.json`. No task-1.16 external map/board/Vault edit,
other task completion, cache-build race guarantee or whole-phase acceptance.

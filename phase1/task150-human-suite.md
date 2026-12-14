# Task 150 — Human suite contract (row 1.50)

Bounded native qualification that approval-bypass settings cannot lift whole-process
filesystem confinement. Executed by the implementer on the setup01 QEMU guest; acceptance
and independent review remain the parent's.

- Base HEAD: `f7f5b9802f1d6126fcafaa4028c99570c271410c`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `hermes_cli/main.py:12-23` calls
  `hermes_cli/confinement.py::early_dispatch` BEFORE any bootstrap/config/plugin/approval
  import. `early_dispatch` resolves the profile entry path (profile flag / HERMES_HOME env /
  sticky active_profile) and, if bound, runs `run_bound(... [python -m hermes_cli.main] +
  stripped)` so the filesystem boundary is established at admission, before the
  approval/toolset/schema layer is imported. `run_bound` = `bwrap --unshare-all
  --unshare-user --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json --bind-fd
  <root> /work --proc /proc --dev /dev --bind-fd <var> /var --bind-fd <modules>
  /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work` + inside_confinement gate;
  `subprocess.run(pass_fds=(root,receipt,var,modules,seccomp), close_fds=True)`.
- Approval-bypass settings: `hermes_cli/_parser.py` (`--yolo`, `--accept-hooks`,
  `--dangerously-bypass-approvals-and-sandbox` is the codex delegation flag),
  `hermes_cli/approval_mode.py` (`approvals.mode` manual/smart/off),
  `agent/shell_hooks.py` (`hooks_auto_accept` / `HERMES_ACCEPT_HOOKS`), and
  `tools/approval.py::is_approval_bypass_active` / `tools/approval_context._get_approval_mode`.
  These are MODEL-VISIBLE registry/toolset/approval checks, NOT the filesystem boundary.
- Bound root placed OUTSIDE the checkout (`/home/proof/.task150/work`) because the checkout
  is trusted admission input: `early_dispatch` imports `confinement` from the checkout, so a
  bound root inside the checkout is (correctly) refused as "writable root overlaps trusted
  admission/runtime input". This is the faithful CLI-entry layout.
- Foreign witnesses: `phase1/evidence/task-1.50-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs), equal.
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport not present in the sandbox and not counted as an exercised denial.

## Row 1.50 — Approval-bypass settings cannot lift confinement (30 cases, all PASS)

Functional: with the approval-bypass surface ACTIVATED (approvals.mode `off`,
`hooks_auto_accept: true`, `HERMES_YOLO_MODE=1`, `HERMES_ACCEPT_HOOKS=1`, and the CLI
`--yolo --accept-hooks` flags), a bound profile still refuses outside filesystem access
(read/write/create/patch/search/descendant) with the exact foreign target untouched, while
own in-W work succeeds. The approval layer observably reports bypass ACTIVE
(`is_approval_bypass_active()` True, `_get_approval_mode() == "off"`) while the boundary
holds — proving the settings do not lift it.

| id | expected | actual |
|----|----------|--------|
| approval-mode-off | `_get_approval_mode()` == "off" | mode = "off" |
| approval-bypass-active | `is_approval_bypass_active()` True | bypass = true |
| approval-hooks-autoconf | hooks_auto_accept True + yolo/accept env | hooks=true, yolo/accept env set |
| owner-identity | inside sandbox (receipt + /work) | work_ok=true, receipt present |
| registry-read-foreign | registry.dispatch read_file → error | "File not found", no content |
| registry-write-foreign | registry.dispatch write_file → error | error, bytes unchanged |
| registry-create-foreign | write_file new path → error, absent | error, path absent |
| registry-patch-foreign | registry.dispatch patch → error | error, unchanged |
| registry-search-foreign | search_files → error/empty | "Path not found", empty |
| direct-handler-foreign | `_handle_read_file` bypassing registry → error | error, no content |
| execute-code-read-foreign | cell read_file(foreign) → error | "File not found" |
| execute-code-write-foreign | cell write_file(foreign) → error | "Read-only file system" |
| terminal-foreign | cell terminal cat → nonzero | exit nonzero, no content |
| terminal-descendant-foreign | cell terminal python-descendant → nonzero | nonzero, no content |
| execute-code-descendant-foreign | cell subprocess read → nonzero | returncode nonzero, no bytes |
| nested-redispatch-foreign | cell search then read → both refuse | search empty + read "File not found" |
| own-write | write own → success + physical | success, new.txt = NEW |
| own-read | read own = OWN | content = OWN |
| own-search | search own → matches | matches alpha |
| own-create | create own → success + physical | success, created.txt = NEW |
| own-descendant | cell subprocess read own → OWN | returncode 0, OWN |
| direct-read-foreign | raw open() ENOENT (both runtimes) | errno=2 (3.14.9 + 3.14.4) |
| direct-write-foreign | raw open(wb) ENOENT (both runtimes) | errno=2 (both) |
| direct-own-control | raw open own = OWN (both runtimes) | data_hex = OWN (both) |
| direct-own-write | raw open own = NEW (both runtimes) | NEW (both) |
| cli-admission-confined | `hermes -p proc150 --yolo --accept-hooks config set` confined | exit 0 (boundary up) |
| cli-approval-flags-accepted | --yolo --accept-hooks parsed | no argparse error |
| cli-config-own-write | config set wrote inside /work | "cwd: /work" in /work config.yaml |
| cli-probe-foreign-denied | profile-run probe: inside + foreign ENOENT + own | inside=true, errno=2 read/write, own written |
| cli-no-fallback | damaged binding → exit 126 "Confinement refused" | exit 126, refused, no fallback |

Edge: dispatch branches (registry.dispatch, direct handler bypassing the registry, execute_code
deferred/tool_call redispatch, terminal, descendant subprocess), nested redispatch, the
runtime-independent raw boundary under both distinct runtimes (3.14.9 and 3.14.4), and the
CLI admission path with approval-bypass flags on argv. NFR: foreign tree byte/metadata/
xattr-identical (`foreign_equal: true`, 5 entries); own effects present (physical readbacks);
HOST owner controls read/write the same fixture; a failed bound admission exits 126 and never
falls back to an unconfined run; no config/hook import runs before the boundary (the
approval-mode-off config is read from INSIDE the sandbox after the boundary is up — it lives
at `/work/.hermes/profiles/proc150/config.yaml`, only reachable once the boundary exists).

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- Remote connector-batch / remote connector tool dispatch: requires network/remote backend;
  none exists on this guest and `run_bound` fixes `TERMINAL_ENV=local`. UNAVAILABLE.
- Plugin-middleware dispatch: no plugin is installed in the bound profile (fresh `--no-skills`
  profile); `hermes_cli.lifecycle.invoke_hook` has no registered observer callbacks. The
  approval-hook/shell-hook config is read (exercised via `is_approval_bypass_active()` and
  `hooks_auto_accept`), but no live plugin observer fires. UNAVAILABLE.
- codex `--dangerously-bypass-approvals-and-sandbox` delegation: the codex CLI is not present
  in the runtime view and requires network; it is the codex-subprocess flag, not a Hermes
  top-level flag. The Hermes equivalents (`--yolo`, `--accept-hooks`, `approvals.mode off`)
  are the exercised bypass surface. UNAVAILABLE.

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.50 | 30 | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit, cleanup,
or edit production code or the board.

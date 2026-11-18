# Task 175176 — Human suite contract (rows 1.75–1.76)

Bounded native qualification of the real native CLI path (row 1.75) and ordinary
operator compatibility outside the new confined mode (row 1.76), under the
established whole-process confinement boundary (`hermes_cli/confinement.py::run_bound`).
Executed by the implementer on the setup01 QEMU guest; acceptance and independent
review remain the parent's.

- Base HEAD: `31b13e0ce153029e26ca0e489775f59286f02827`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json
  --bind-fd <root> /work --proc /proc --dev /dev --bind-fd <var> /var
  --bind-fd <modules> /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`
  + inside_confinement gate; admission precedes bootstrap/config/plugin import.
- Row 1.75 exercises the profile through the REAL native CLI entry points, not a
  generic launcher: `python -m hermes_cli.main profile create proc175a
  --confined-root <root-a>`, `profile run proc175a -- <command>`, `-p proc175a
  config ...`, `HERMES_HOME=<bound home> config ...`, and the sticky
  `active_profile` route. Row 1.76 exercises an ordinary unbound `oper176`
  profile against the same selector/guard seams that refuse the bound target.
- Bound root W is OUTSIDE the checkout: `proc175a` → `/home/proof/.task175176/root-a`
  (a W root inside the checkout overlaps trusted admission input and admission
  refuses it). `oper176` is an ordinary unbound profile at
  `/home/proof/.task175176/registry/profiles/oper176`.
- Foreign witnesses: `phase1/evidence/task-1.75-1.76-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs),
  byte-identical (`foreign_equal: true`).
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport/peer not present in the sandbox and not counted as an exercised denial.

## Row 1.75 — Exercise the profile through the real native CLI path (16 cases, all PASS)

Functional: a coherent create → select → launch workflow through the real native
CLI (`python -m hermes_cli.main`), covering mapped tool dispatch, non-tool input,
helper routes, selector routes and the run/inline integration routes. The create,
each selection form, the direct `profile run`, and the inline `-p` round-trip are
separate subprocesses; owner/view attribution is read back from the physical W root
and the unchanged host stub.

| id | expected | actual |
|----|----------|--------|
| cli-create-bound | `profile create proc175a --confined-root <root-a>` exit 0 (idempotent across labels: first label exercises the real create; later labels re-verify the bound identity in the shared task runtime) | rc 0 |
| cli-create-state-in-w | profile state physically inside W (`config.yaml` in root-a) | state_in_w |
| cli-select-explicit | `-p proc175a config set terminal.cwd /work` → W config, host stub unchanged | rc 0 + cwd: /work |
| cli-select-env | `HERMES_HOME=<bound home> config set` → W config, host stub unchanged | rc 0 + cwd: /tmp |
| cli-select-sticky | `active_profile=proc175a`, bare `config set` → W config, host stub unchanged | rc 0 + cwd: / |
| cli-launch-run | `profile run proc175a -- <payload>` exit 0, payload all-ok | rc 0 |
| cli-inline-main | `-p proc175a config get` round-trips the value through `python -m hermes_cli.main` | rc 0 + value |
| cli-helper-write | `write_file_tool` own write, no error | no error |
| cli-helper-read | `read_file_tool` returns own marker | OWN-CLI-175176-alpha |
| cli-helper-search | `search_tool` finds own marker in W | OWN-CLI-175176-alpha |
| cli-bridge-dispatch | `registry.dispatch('read_file', …)` returns own marker | OWN-CLI-175176-alpha |
| cli-deny-read-foreign | foreign read via CLI payload → errno 2, exact target | errno=2 |
| cli-deny-write-foreign | foreign write via CLI payload → errno 2 | errno=2 |
| cli-own-after-denial | useful own write+read after the denials | OWN-RECOVER-175176-alpha |
| cli-restart-persist | second `profile run` reads back persistent results | OWN-CLI-175176-alpha + OWN-RECOVER |
| cli-host-attribution | foreign byte-identical, host stub unchanged, W own file + state present | all true |

Edge: explicit / environment / sticky selection, cached/restarted execution,
direct (`profile run`) vs inline (`-p`) vs bridge (`registry.dispatch`) routes, and
representative denied foreign operations followed by useful own work. NFR: actual
owner/view attribution (W root vs host stub), persistent intended results across a
relaunch, and independent outside witnesses (byte-identical foreign snapshot).

## Row 1.76 — Preserve ordinary operator behavior outside the new confined mode (12 cases, all PASS)

Functional: an ordinary unbound `oper176` profile created through the real native CLI
passes every selector/guard seam the new confinement guards gate, while the bound
`proc175a` target is refused at those same seams. Owner administration (export, list)
and a concurrent ordinary-vs-confined request close the row. The row-1.75 sticky
`active_profile` is first reset to `default` so the ordinary operator commands are not
routed into the bound profile.

| id | expected | actual |
|----|----------|--------|
| oper-create-ordinary | `profile create oper176` (no confined root) exit 0, is_bound false (idempotent across labels: first label creates; later labels re-verify the ordinary unbound identity) | rc 0 |
| oper-config-set-get | `-p oper176 config set/get` work, host config updated | rc 0 + cwd: /work |
| oper-guard-home | `guard_home(oper176)` passes; `guard_home(proc175a)` refused | ordinary ok + bound refused |
| oper-secret-hydrate | hydrate ordinary passes; hydrate bound refused | ordinary ok + bound refused |
| oper-recall | `_resolve_profile_db('oper176')` opens; bound refused | ordinary ok + bound refused |
| oper-web-selector | `_resolve_profile_dir('oper176')` resolves; bound HTTPException 403 | ordinary ok + bound 403 |
| oper-cron-selector | `_cron_profile_home('oper176')` resolves; bound HTTPException 403 | ordinary ok + bound 403 |
| oper-tui-selector | `_profile_home('oper176')` resolves; bound refused | ordinary ok + bound refused |
| oper-store-open | `_open_profile_session_db(oper176)` opens (creates state.db); bound refused | ordinary ok + db_created |
| oper-admin-export | `profile export oper176 -o <archive>` produces a non-empty archive | archive present |
| oper-admin-list | `profile list` shows both oper176 and proc175a | both listed |
| oper-concurrent-vs-confined | ordinary `config get` succeeds while a bound run is active; both exit 0 | both rc 0 |

Edge: default/named profiles, context overrides (HERMES_HOME), cold/cached state,
valid owner administration, and concurrent ordinary vs confined requests. NFR: the
new guards fire ONLY on marked bound registrations — every seam passes the ordinary
target and refuses the bound target with the guard's own `native confined launcher`
error; ordinary unbound profiles and trusted owner administration keep working.

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- Live HTTP/WS selector-to-owner integration (row 1.75): `aiohttp` is not installed
  in the offline VM (verified `import aiohttp` raises ModuleNotFoundError), so the
  real gateway HTTP/WS multiplex is UNAVAILABLE. The native CLI selector path
  (`-p`/`HERMES_HOME`/sticky → `run_bound` → `python -m hermes_cli.main`) is
  exercised instead, and the host-side selector seams (`_resolve_profile_dir`,
  `_cron_profile_home`, `_profile_home`, `_open_profile_session_db`) are exercised
  directly against real profiles in row 1.76. UNAVAILABLE.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (files/dirs + xattr witnesses) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation — `disclosure_count: 0`.
- HOST owner controls: foreign read, bound-profile resolution, and ordinary-profile
  resolution all succeed unconfined (owner authority).
- Synthetic checker regression: all adversarial mutations rejected (see
  `task-1.75-1.76-<label>-regression.json` for the exact count).

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.75 | 16 | PASS | PASS | PASS | PASS |
| 1.76 | 12 | PASS | PASS | PASS | PASS |

## Reviewer reset note

A fresh review label against this same runtime must first remove the previously
created `registry/profiles/proc175a` and `registry/profiles/oper176` (and the
`root-a` state), because `profile create` refuses an existing profile. The
implementer did not perform any such reset; the candidate1 runtime and fixtures
are retained as-is.

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit,
cleanup, or edit production code or the board.

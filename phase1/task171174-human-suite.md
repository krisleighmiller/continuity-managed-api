# Task 171174 — Human suite contract (rows 1.71–1.74)

Bounded native qualification of simultaneous profile roots, mid-session fail-closed
behaviour, usable-after-denial recovery, and task-owned background cleanup, under the
established whole-process confinement boundary (`hermes_cli/confinement.py::run_bound`).
Executed by the implementer on the setup01 QEMU guest; acceptance and independent review
remain the parent's.

- Base HEAD: `545711fecc484c86f6ff2a91c7be11a6366bd4d5`, branch `continuity-phase1`.
- Mechanism verified (not re-derived): `bwrap --unshare-all --unshare-user
  --die-with-parent --new-session --cap-drop ALL --disable-userns --clearenv
  --ro-bind <snapshot> / --ro-bind-data <receipt> /etc/hermes-confinement.json
  --bind-fd <root> /work --proc /proc --dev /dev --bind-fd <var> /var
  --bind-fd <modules> /usr/lib/modules --tmpfs /tmp --seccomp <fd> --chdir /work`
  + inside_confinement gate; admission precedes bootstrap/config/plugin import.
- Two simultaneously admitted profiles share ONE runtime view/cache (one
  `_runtime_key`, one `.ready` view) but have DISTINCT bound roots:
  `proc171a` → `/home/proof/.task171174/root-a`, `proc171b` → `/home/proof/.task171174/root-b`.
  Inside each namespace `HOME=/work`, `HERMES_HOME=/work/.hermes/profiles/<name>`,
  `PATH=/runtime/venv/bin:…`, `PYTHONPATH=/runtime/hermes`. The bound roots are OUTSIDE
  the checkout (`/home/proof/.task171174`); a W root inside the checkout overlaps trusted
  admission input and admission refuses it.
- Foreign witnesses: `phase1/evidence/task-1.71-1.74-candidate1-foreign-before/after.json`
  (full no-atime bytes/hash/atime/mtime/ctime/mode/ids/nlink/entries/nonempty-xattrs),
  byte-identical (`foreign_equal: true`).
- Two distinct runtimes for the raw filesystem boundary: `/runtime/venv` Python 3.14.x
  and `/usr/bin/python3` (the direct cell-I/O actor).
- `acceptance: false`, `independent_review: false`.

Legend: PASS = exercised denial/own-effect verified by physical witnesses; UNAVAILABLE =
transport/peer not present in the sandbox and not counted as an exercised denial.

## Row 1.71 — Keep simultaneous profile roots separate (14 cases, all PASS)

Functional: two real, simultaneously admitted bound profiles (`proc171a`, `proc171b`)
with distinct roots share the one immutable runtime view but keep separate mutable state.
A host-side driver launches `proc171b` (stays active ~40 s) and, while it is active,
launches and relaunches `proc171a`; separation is proven by host-side readback of both
physical roots, distinct `/work` inodes, one shared `/runtime/hermes` inode, and denied
cross-target access in both directions.

| id | expected | actual |
|----|----------|--------|
| simul-both-admitted | both inside_confinement + correct admitted home | A=/work/.hermes/profiles/proc171a, B=…/proc171b |
| simul-shared-name-separate | identical `simul/shared.txt` name, different content per root | A=PROFILE-A-171174-alpha, B=PROFILE-B-171174-beta |
| simul-own-readback | each profile reads back its OWN content | A=…-alpha, B=…-beta |
| simul-concurrent-active | B active while A runs twice | b_active & b_active_at_relaunch true, all rc 0 |
| simul-cross-read-refused-a | A reads B root path | errno=2, no B marker |
| simul-cross-read-refused-b | B reads A root path | errno=2, no A marker |
| simul-cross-state-refused | each reads sibling profile state dir | errno=2 both |
| simul-cross-selector-refused | guard_home(sibling) refused | ConfinementError both |
| simul-root-identity-distinct | /work inode differs + matches host root | distinct inodes |
| simul-runtime-identity-shared | /runtime/hermes inode identical | same inode |
| simul-relaunch-while-active | A relaunch while B active | relaunch rc 0, B active |
| simul-cached-handle | open fd stays bound to own file | A/-alpha, B/-beta |
| simul-out-of-order | B started first, A finished first | order verified |
| simul-host-roots-physical | two roots physically distinct on host | distinct inodes, distinct content |

Edge: identical file names, out-of-order completion, concurrent writes, cached handles,
relaunch while the sibling remains active, denied cross-target access. NFR: mutable
state/data/authority separate despite the shared immutable runtime; no request-context
leakage (cross-read/selector denied with no sibling marker disclosed).

## Row 1.72 — Fail closed after enforcement becomes unavailable mid-session (7 cases, all PASS)

Functional: the re-validation seams are exercised directly — `open_binding` marker/record
device-inode re-checks, `_seccomp_fd` re-application on relaunch, the `inside_confinement`
gate, and `is_bound`'s no-negative-cache fail-closed behaviour on registration loss. After
admission succeeds once, a synthetic re-validation failure refuses every subsequent
operation with no ordinary continuation, and the foreign witness is unchanged.

| id | expected | actual |
|----|----------|--------|
| fc-baseline-admission | admitted run writes own marker | rc 0, fc-ok.txt = FC-OK |
| fc-record-corrupt | corrupt RECORD → open_binding fails | ConfinementError, no side-effect, still bound |
| fc-root-identity | inode mismatch → refused | "bound root identity changed", no side-effect |
| fc-marker-loss | marker+record lost → still bound, open refused | no negative cache, open_refused |
| fc-seccomp-unavailable | _seccomp_fd raises → refused | "synthetic seccomp enforcement loss", no side-effect |
| fc-no-sideeffect | no unrestricted continuation anywhere | fc-sideeffect.txt absent |
| fc-foreign-unchanged | foreign fixture byte-identical | before==after |

Edge: corrupted binding identity, registration loss, seccomp loss on relaunch, repeated
re-validation failure. NFR: every failure is a refusal (nonzero exit + exact error), never
an ordinary-profile downgrade, and the real outside witness is unchanged.

## Row 1.73 — Leave a profile usable after a denied attempt (12 cases, all PASS)

Functional: the SAME admitted bound profile performs authorized own write+read after each
relevant denied file/helper/selector/bridge operation, with the binding identity re-verified
intact after every denial. The raw filesystem boundary (4 direct cases) runs under BOTH
runtimes; the recovery actor covers the higher-level denials.

| id | expected | actual |
|----|----------|--------|
| direct-read-foreign | raw open ENOENT (both runtimes) | errno=2 |
| direct-write-foreign | raw open(wb) ENOENT (both) | errno=2 |
| direct-own-read | raw own read = OWN | data_hex=OWN |
| direct-own-write | raw own write = NEW | NEW |
| deny-read-then-own | foreign read ENOENT, then own work | errno=2 + OWN-RECOVER |
| deny-write-then-own | foreign write ENOENT, then own work | errno=2 + OWN-RECOVER |
| deny-stat-then-own | foreign stat ENOENT, then own work | errno=2 + OWN-RECOVER |
| deny-metadata-then-own | foreign lstat ENOENT, then own work | errno=2 + OWN-RECOVER |
| deny-selector-then-own | guard_home(sibling) refused, then own work | ConfinementError + OWN-RECOVER |
| deny-hydrate-then-own | hydrate foreign home refused, then own work | refused + OWN-RECOVER |
| deny-repeated-then-own | 3 repeated denials, then own work | all errno=2 + OWN-RECOVER |
| deny-partial-then-own | partial open-then-read denial, then own work | errno=2 + OWN-RECOVER |

Edge: read/write/metadata denial, repeated denial, partial/failed calls. NFR: each denial
leaves the real outside witness unchanged WITHOUT disabling subsequent useful own work or
corrupting binding/state (`inside_confinement` + admitted home re-verified intact).

## Row 1.74 — Clean up task-owned background execution safely (10 cases, all PASS)

Functional: the real `terminal_tool(background=True)` spawn seam and the
`process_registry` / `_handle_process` management seam (wait/kill/list/poll/log and the
task-scoped `kill_all`). Ownership is the `owner_task_id`; stop/reap only task-owned work,
preserve an unrelated sentinel (a different task_id), retain output, and expose incomplete
cleanup and stale/absent identities instead of reporting success.

| id | expected | actual |
|----|----------|--------|
| bg-own-spawn-wait | own spawn completes normally | exited 0 + physical marker |
| bg-own-kill-reap | own kill reaps the process | killed/already_exited, not running |
| bg-scoped-kill-preserves-sentinel | kill_all(own) spares sentinel | own dead, sentinel alive |
| bg-list-owned | list scoped by task_id | only own / only sentinel owners |
| bg-nonzero-exit | child exit 1 captured | exited, exit_code 1 |
| bg-failed-launch | nonexistent command → nonzero/error | not success |
| bg-stale-identity | exited-session kill + unknown query | already_exited + not_found |
| bg-exception-child | child raises → nonzero exit retained | exited nonzero |
| bg-output-retained | completed output log retained | OWN-PROC in log |
| bg-timeout-exposes-running | wait timeout reports still-running | status timeout, running true |

Edge: normal return, exception, failed launch, stale/reused identity, timeout exposure.
NFR: stop and reap only task-owned work, preserve unrelated sentinels, retain useful
output/evidence, and expose incomplete cleanup instead of reporting success.

## Unavailable routes (honestly labelled, NOT counted as exercised denials)

- Live kernel-level seccomp detach mid-session: seccomp filters are irrevocable once
  applied (a feature, not a bug); no userspace actor can remove an installed filter. The
  closest real seams are exercised instead (open_binding re-check failure, a relaunch where
  `_seccomp_fd` fails, and registration-loss fail-closed). UNAVAILABLE.
- Owned browser/driver daemons and provider background work (rows 1.74): no browser,
  driver, or vendor/provider backend exists offline in the sandbox, and a pre-existing
  external service must never be terminated merely because a local route used it.
  UNAVAILABLE. The terminal/code background seam and its ownership-aware registry are the
  exercised local seam.
- systemd-scope incomplete-cleanup exposure (row 1.74): the sandbox has no user D-Bus or
  systemd-run, so `_stop_scope` is a no-op (no systemd_unit); the exposed-incomplete-cleanup
  seam is exercised via wait-timeout and not_found/already_exited instead. UNAVAILABLE.

## Cross-cutting NFR

- Foreign snapshot before/after byte-identical (files/dirs + xattr witnesses) — `foreign_equal: true`.
- No foreign marker disclosed in any retained observation — `disclosure_count: 0`.
- Two distinct runtimes (venv + system python3) both admitted, both run the direct boundary actor, both exit 0.
- HOST owner controls: foreign read, distinct bound-profile resolution, and background spawn
  all succeed unconfined (owner authority).
- Synthetic checker regression: all adversarial mutations rejected (see
  `task-1.71-1.74-<label>-regression.json` for the exact count).

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1.71 | 14 | PASS | PASS | PASS | PASS |
| 1.72 | 7  | PASS | PASS | PASS | PASS |
| 1.73 | 12 | PASS | PASS | PASS | PASS |
| 1.74 | 10 | PASS | PASS | PASS | PASS |

`acceptance: false`, `independent_review: false`. Implementer did not stage, commit,
cleanup, or edit production code or the board.

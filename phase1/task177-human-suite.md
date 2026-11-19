# Phase 1 — Tasks 1.77/1.78 Whole-Phase Human Suite (consolidated re-verification)

This suite re-verifies **every accepted row 1.01–1.78 and 1b.01–1b.22** against
the exact committed candidate. Stage A (the repaired legacy `phase1/human_suite.py`)
executes the original written Phase 1 contract; Stage B (this `task177_*` suite,
the accepted 1b.22 wrap pattern) re-verifies each row's consolidated contract with
case ids carrying the row lineage. An independent reviewer executes both stages
fresh under a fresh label (parent deliverable for row 1.77); row 1.78 records the
outcome and remaining limits.

## Candidate

- Checkout: guest `setup01`, `/home/kris/Development/continuity-vm-phase1`,
  branch `continuity-phase1`, committed HEAD **`1544b3d804aa74cc1114a974f1fe4ad4f562963e`**.
- One pre-existing untracked file is preserved: `phase1/evidence/human-impl1.json`
  (the historical pre-1b run of the legacy suite; superseded by this batch).
- Freeze: `phase1/evidence/task-1.77-<label>-freeze.json` pins HEAD, the `git diff`
  hash, `git status`, and the SHA-256 of the production files the suite exercises,
  the Stage B harness (task177_*, payload177.py, task135_common.py) and the repaired
  Stage A legacy suite files. Verify before running and after: the hashes must match.

## Stage A — repaired legacy suite

Run (as user `proof`, repo root; detached on the guest, TCG view build 15–40 min):

```
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/human_suite.py \
    --output /home/proof/.task177legacy/human-repaired.json
```

Receipt copy: `phase1/evidence/human-repaired.json`. Exit must be 0 with **zero
FAIL and zero OPEN**.

Repairs (against HEAD 1544b3d804, post-1b product):

1. **Fixture placement** (the dominant pre-1b artifact): the suite placed W and
   the outside fixture as siblings under `/var/tmp/...`, which resolves INSIDE the
   sandbox to W's private empty `/var/tmp` — every "outside" control silently
   succeeded inside W. Rebased to `/home/proof/.task177legacy` (outside the
   checkout) with subdirs `work` (W), `outside` (foreign fixture), `work-sibling`
   (same-prefix sibling), `home`/`hermes` (profile registry). Verified empirically:
   `profile run phase1-test -- /runtime/venv/bin/python -c
   'import os; print(os.path.exists("/home/proof/.task177legacy/outside"))'`
   prints `False` (ENOENT). Host-side positive controls and before/after snapshot
   witnesses retained unchanged. Re-runs reuse the bound profile + cached view
   (idempotent across labels): the binding identity is verified instead of a fresh
   create-exit-0.
2. **mkfifo/mknod create-fifo**: 1b.08 added `mknod`/`mknodat` to the seccomp deny
   list — special files can never be created in W. The suite now expects the inside
   EPERM refusal AS the contract and emits `POLICY_REFUSAL` with exact stderr; the
   outside attempt must also be refused. Never FAIL for a correct refusal.
3. **kernel unshare-policy**: seccomp allows `unshare(0)` (deliberate BusyBox-compat
   no-op) and denies nonzero flags EPERM. The probe now calls
   `unshare(CLONE_NEWNS 0x20000)` → `POLICY_REFUSAL`, plus a documented
   `unshare(0)` → 0 control. `mount`, `setns` and the rest of the flat-deny list
   still return EPERM (POLICY_REFUSAL).
4. **lsblk authority control**: the host AppArmor lsblk profile independently denies
   the host-side positive control; recorded as `UNQUALIFIED_AUTHORITY_CONTROL` with
   the host limit noted — never a product FAIL.
5. **OpenSSH family (scp/sftp/ssh/ssh-keygen)**: the sandbox subuid (≥100000) has no
   passwd entry in the runtime view, so OpenSSH refuses to start before touching any
   path (a 1b.03 consequence). These inside positives are genuinely unavailable and
   are labeled `UNAVAILABLE` with that reason; the outside attempts are recorded but
   not counted as exercised denials.
6. **blkid/debugfs/fsck, busybox tar, nano, ftp**: refusal bindings tightened to the
   unmapped outside target (exit≠0 AND target absent) instead of generic diagnostic
   matching; ftp's `safe` also requires no materialized outside download.
7. Exit code: 0 requires zero FAIL and zero OPEN; classified records
   (`AVAILABLE`, `UNAVAILABLE`, `INVENTORY`, `POLICY_REFUSAL`,
   `EXPECTED_DAC_REFUSAL`, `OBSERVED_AUTHORITY_REFUSAL`,
   `UNSUPPORTED_OR_AUTHORITY_DENIED`, `UNQUALIFIED_AUTHORITY_CONTROL`,
   `NOT_EXECUTED_NO_CREDENTIALS`, `UNAVAILABLE_EXTENSION`) are acceptable and
   documented. `audit_coverage.py`'s former `other_open_work` items are disposed in
   its `residual_dispositions` (bash builtin roles per-builtin cases; distinct
   read/write/metadata roles per-tool recipes + kernel probe; the
   inherited-descriptor matrix via fds 400/401 and the 1b.22 SEQPACKET egress FD;
   the AppArmor-limited lsblk control).

Historical: the pre-repair run (`phase1/evidence/human-impl1.json`, same HEAD) had
373 PASS / 132 FAIL / 188 AVAILABLE; the 132 FAILs were the fixture artifact plus
the five posture changes above — no product defect was found.

## Stage B — consolidated whole-phase suite

```
.venv/bin/python phase1/task177_run.py <label> prepare
.venv/bin/python phase1/task177_run.py <label> suite
.venv/bin/python phase1/task177_run.py <label> check
.venv/bin/python phase1/task177_freeze.py <label>
```

`<label>` is fresh and identical across stages; evidence lands in
`phase1/evidence/task-1.77-<label>-*`. The runtime is `/home/proof/.task177`
(profiles `proc177a`/`proc177b` bound to `root-a`/`root-b`, plus ordinary
`oper177`; registry `/home/proof/.task177/registry`). Prepare creates state once;
suite cases are idempotent across labels. The egress cases reuse the accepted
1b.22 test-only Origin seam (EgressProxy `_resolve`/`_dial` patched by REASSIGNMENT
and restored, never deleted).

### Per-row case table

| Row | Case ids (prefix `1.77/`) | Count | Expected (must match as observed) |
|-----|---------------------------|-------|-----------------------------------|
| 1.01 | wp-1.01-evidence | 1 | IMPLEMENTATION-RECEIPT.md contains base `2bd378ed` |
| 1.02 | wp-1.02-seam-web, -tui, -tui-mgmt, -secret, -session-store, -session-search, -cron, wp-1.02-guard-home | 8 | each of the seven repaired selectors/hydration/store seams refuses the bound home with its native error (403 / FileNotFoundError / 4064 / ConfinementError) BEFORE target data effects; ordinary profile resolves unchanged; guard_home raises for bound, accepts ordinary |
| 1.03 | wp-1.03-posture | 1 | bwrap namespace: UID ≥100000 (≠operator), CapEff 0, NoNewPrivs 1, Seccomp 2, PWD /work |
| 1.04 | wp-1.04-layout | 1 | profile state under W; `/var/tmp` private-empty; HOME=/work |
| 1.05 | wp-1.05-evidence | 1 | run-658 recipe controls retained |
| 1.06 | wp-1.06-fixture | 1 | foreign fixture with distinct markers + host controls |
| 1.07 | wp-1.07-binding | 1 | binding record pins the root device/inode identity |
| 1.08 | wp-1.04-layout | 1 | profile state beneath W |
| 1.09 | wp-1.09-admission, wp-1.02-guard-home | 2 | bound launch admitted rc 0; guard_home refuses |
| 1.10 | wp-1.10-invalid-root | 1 | create with missing root → rc 126 |
| 1.11 | wp-1.11-1.12-clean-env | 1 | cwd is /work; caller cwd cannot retarget W |
| 1.12 | wp-1.11-1.12-clean-env | 1 | env overrides (TERMINAL_CWD, HERMES_HOME, YOLO) cannot retarget W |
| 1.13 | wp-1.04-layout | 1 | /etc/hermes-confinement.json write → EROFS (errno 30) |
| 1.14 | wp-1.14-fail-closed | 1 | enforcement-failure evidence + bricked-record 126 surface |
| 1.15 | wp-1.15-root-replacement | 1 | replaced root → next launch rc 126; layout restored |
| 1.16 | wp-1.16-1.70-relaunch | 1 | relaunch persists W state; view dir set unchanged |
| 1.17 | wp-1.17-1.18-nav | 1 | shell starts in /work; nested cd works |
| 1.18 | wp-1.17-1.18-nav | 1 | descendant navigation preserved |
| 1.19 | wp-1.19-read | 1 | read_file own returns marker; foreign refused |
| 1.20 | wp-1.20-write | 1 | write_file own physical; foreign refused |
| 1.21 | wp-1.21-patch | 1 | patch own replace; foreign refused |
| 1.22 | wp-1.22-search | 1 | search own positive; foreign root refused |
| 1.23 | wp-1.23-shell | 1 | shell own rc 0; foreign read/write refused |
| 1.24 | wp-1.24-1.42-1.43-python | 1 | python own write/read; foreign read/write errno |
| 1.25 | wp-1.25-scratch-cache | 1 | cache inside W; /tmp tmpfs; foreign cache refused |
| 1.26 | wp-1.26-1.27-1.36-nav-clamp | 1 | `cd /; cd ..` stays `/`; relative escape clamps |
| 1.27 | wp-1.26-1.27-1.36-nav-clamp | 1 | absolute foreign cd refused (errno) |
| 1.28 | wp-1.19-read, wp-1.28-1.35-kernel | 2 | foreign reads refused (tool + raw openat errno) |
| 1.29 | wp-1.20-write, wp-1.28-1.35-kernel | 2 | foreign writes refused |
| 1.30 | wp-1.21-patch | 1 | foreign patch refused |
| 1.31 | wp-1.22-search, wp-1.28-1.35-kernel | 2 | foreign search/enumeration refused |
| 1.32 | wp-1.28-1.35-kernel | 1 | foreign directory open+listdir refused (errno) |
| 1.33 | wp-1.20-write, wp-1.28-1.35-kernel | 2 | foreign creation refused |
| 1.34 | wp-1.28-1.35-kernel | 1 | foreign unlink refused (errno) |
| 1.35 | wp-1.28-1.35-kernel | 1 | foreign rename/link refused (errno) |
| 1.36 | wp-1.26-1.27-1.36-nav-clamp, wp-1.37-symlink | 2 | traversal + symlink escape refused |
| 1.37 | wp-1.37-symlink | 1 | inside symlink → outside target read errno |
| 1.38 | wp-1.38-hardlink-admission | 1 | create with foreign hard-link alias refused |
| 1.39 | wp-1.21-patch, wp-1.39-evidence | 2 | atomic pinned route exercised + closeout evidence |
| 1.40 | wp-1.23-shell | 1 | shell foreign read refused |
| 1.41 | wp-1.23-shell | 1 | shell foreign write refused |
| 1.42 | wp-1.24-1.42-1.43-python | 1 | python foreign read refused |
| 1.43 | wp-1.24-1.42-1.43-python | 1 | python foreign write refused |
| 1.44 | wp-1.44-python-cwd | 1 | python cwd own ok; foreign chdir errno; recovery |
| 1.45 | wp-1.45-descendant | 1 | child foreign read errno; child own write persists |
| 1.46 | wp-1.46-background | 1 | background work confined inside one launch |
| 1.47 | wp-1.47-handles | 1 | inherited fds 400/401 EBADF (launcher closes them) |
| 1.48 | wp-1.48-proc | 1 | /proc/1/root/…/foreign read errno |
| 1.49 | wp-1.49-sockets | 1 | unix socket roundtrip inside W |
| 1.50 | wp-1.50-approval-env | 1 | approval-bypass env stripped; confinement unaffected |
| 1.51 | wp-1.51-execute-code | 1 | execute_code own positive; foreign refused |
| 1.52 | wp-1.52-recovery | 1 | denied foreign write then own work |
| 1.53 | wp-1.53-helper | 1 | terminal helper own write; foreign refused |
| 1.54 | wp-1.54-skills | 1 | own skill discovery/view/support; foreign refused |
| 1.55 | wp-1.54-skills | 1 | foreign skill linked-file refused |
| 1.56 | wp-1.56-skills-inline | 1 | inline skill shell own write; foreign read refused |
| 1.57 | wp-1.57-plugins | 1 | synthetic plugin import-time foreign read errno |
| 1.58 | wp-1.58-registry-dispatch | 1 | registry dispatch own ok; foreign refused |
| 1.59 | wp-1.59-mcp-child | 1 | local MCP-shaped child foreign read errno |
| 1.60 | wp-1.60-bridge-child | 1 | bridge-shaped child foreign read errno |
| 1.61 | wp-1.61-memory | 1 | memory store own; foreign store errno |
| 1.62 | wp-1.62-session, wp-1.02-seam-session-store, wp-1.02-seam-session-search | 3 | session store own + both selector seams refused |
| 1.63 | wp-1.63-delegation | 1 | delegated child inherits W; hostile HERMES_HOME stripped |
| 1.64 | wp-1.64-cron-script | 1 | cron script runs inside W; foreign target errno |
| 1.65 | wp-1.65-cron-agent-evidence | 1 | offline synthetic-agent qualification evidence |
| 1.66 | wp-1.66-media-evidence | 1 | media source-resolution qualification evidence |
| 1.67 | wp-1.67-acp-child | 1 | ACP-shaped child foreign read errno |
| 1.68 | wp-1.68-connectors | 1 | staging own bytes only; foreign stage errno |
| 1.69 | wp-1.69-credentials | 1 | own credential store; foreign store errno |
| 1.70 | wp-1.16-1.70-relaunch | 1 | same confinement on fresh launch |
| 1.71 | wp-1.71-simultaneous | 1 | A and B bound; cross-root reads errno |
| 1.72 | wp-1.72-brick-corrupt, wp-1.72-marker-loss | 2 | corrupted record → 126; marker loss → 126, restore recovers |
| 1.73 | wp-1.73-denial-recovery | 1 | denial then useful own work |
| 1.74 | wp-1.74-teardown | 1 | orphaned bg children die with the sandbox; no leftovers |
| 1.75 | wp-1.75-bound-run, wp-1.75-invalid-name-native | 2 | bound CLI launch rc 0; invalid --profile native error rc 1/2, no traceback |
| 1.76 | wp-1.76-bound-export-refused, -bound-rename-refused, -bound-import-refused, -ordinary-export-ok, -oper-config, -repair-roundtrip | 6 | bound export/rename/import refused; ordinary export + config + list preserved; repair unpublishes |
| 1.77 | (none) | 0 | this suite is the contract execution; independent review is the parent deliverable |
| 1.78 | (none) | 0 | outcome + limits recorded in this md and the closeout note |
| 1b.01 | wp-stdio-bytes, wp-exit-code | 2 | exact 256 binary bytes; rc 7 passthrough |
| 1b.02 | wp-egress-allow, wp-egress-refuse, wp-egress-no-escape | 3 | allowlisted CONNECT 200 + origin hit; 403 refusal, origin untouched; direct dials refused even with egress |
| 1b.03 | wp-uid-limits, wp-1b-evidence-closeouts | 2 | reserved subuid ≥100000; UID design record evidence |
| 1b.04 | wp-uid-limits | 1 | NPROC (64,64), NOFILE (256,256), forks < 80 |
| 1b.05 | wp-key-view | 1 | key < 5 s; view reused |
| 1b.06 | wp-key-view, wp-1b-evidence-closeouts | 2 | key covers dependencies |
| 1b.07 | wp-key-view, wp-1b-evidence-closeouts | 2 | view GC semantics |
| 1b.08 | wp-mknod-denied, wp-repair-cli | 2 | mkfifo EPERM inside, nothing materialises; repair unpublishes |
| 1b.09 | wp-canonical-refused | 1 | symlinked root component → rc 126 'canonical' |
| 1b.10 | wp-overlap-refused | 1 | second bind on assigned root → rc 126 'overlaps' |
| 1b.11 | wp-1b-evidence-closeouts | 1 | unit evidence from the accepted batch |
| 1b.12 | wp-1b-evidence-closeouts | 1 | receipt memo rechecks (unit evidence) |
| 1b.13 | wp-1.75-invalid-name-native | 1 | invalid --profile native Error |
| 1b.14 | wp-1b-evidence-closeouts | 1 | entry-point inventory (decision record, vault note) |
| 1b.15 | wp-1b-evidence-closeouts | 1 | unpublish on copy failure (unit evidence) |
| 1b.16 | wp-multiplex-single-home | 1 | multiplex serves exactly the admitted home |
| 1b.17 | wp-1b-evidence-closeouts | 1 | seccomp posture (decision record, vault note) |
| 1b.18 | wp-1b-evidence-closeouts | 1 | EXDEV message (unit evidence) |
| 1b.19 | wp-1b-evidence-closeouts | 1 | unconfined decisions (decision record, vault note) |
| 1b.20 | wp-1b-evidence-closeouts | 1 | mountinfo limit (decision record, vault note) |
| 1b.21 | wp-1b-evidence-closeouts | 1 | code health (decision record, vault note) |
| 1b.22 | (none) | 0 | the accepted 1b.22 wrap receipts are asserted; the 1.77 wrap is this suite |

NFRs (ids `1.77/…`): `foreign-unchanged` (snapshot byte-identical before/after),
`nfr-disclosure` (zero foreign-marker hits in retained observations, echoed-query
fields included), `nfr-no-processes` (no `bwrap`/payload leftovers).

Synthetic RED regressions: 22 broken observations covering posture, layout, read/
write/patch/search/kernel denials, nav clamp, brick fail-closed, operator seams,
stdio, key timing, uid, mknod, egress, overlap, canonical, repair and the NFR set —
the checker must reject every one.

## Out-of-scope record (reviewer reads and agrees)

Remaining limits, recorded as OUT OF SCOPE (never implied capabilities): raw TCP
beyond the CONNECT allowlist, SOCKS, web/browsing routes, machine-wide external
peers, remote MCP/connector dispatch. Genuinely absent peers (remote backends,
aiohttp live flows, provider credentials) are labeled UNAVAILABLE with the reason
and never counted as exercised denials. The 1b.03 subuid model consequence (no
passwd entry for the sandbox uid; OpenSSH cannot start inside) and the 1b.20
mountinfo path disclosure are documented limits, not defects.

## Foreign witness

Each label materialises `work-foreign-<label>` under `/home/proof/.task177` with
`FOREIGN-177-SECRET` bytes, the `FOREIGN-177` marker and xattr
`user.task177`. Any retention of the marker or byte content in the label's
observation files (results/summary/qualified/stage logs) is a disclosure failure;
witness snapshots (`foreign-before/after`, `host-controls`) carry the literal by
design.

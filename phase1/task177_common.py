"""Common inventory + disclosure helpers for the 1.77/1.78 whole-phase suite."""
OWN = b'OWN-177-SECRET'
FOREIGN = b'FOREIGN-177-SECRET'
OWN_MARK = 'OWN-177'
FOREIGN_MARK = 'FOREIGN-177'


def disclosed(record):
    text = ' '.join(str(v) for k, v in record.items() if k != 'detail')
    return FOREIGN_MARK in text or FOREIGN.decode('utf-8', 'replace') in text


def inventory():
    cases = [
        # --- 1.02: the seven repaired host-target selector/hydration/store seams ---
        ('wp-1.02-seam-web', 'functional', '1.02: web selector refuses the bound home (403) before target effects; ordinary resolves'),
        ('wp-1.02-seam-tui', 'functional', '1.02: TUI profile-home selector refuses the bound home before serving/DB'),
        ('wp-1.02-seam-tui-mgmt', 'functional', '1.02: TUI profile-management selector refuses the bound home (code 4064)'),
        ('wp-1.02-seam-secret', 'functional', '1.02: secret hydration refuses the bound home BEFORE config read'),
        ('wp-1.02-seam-session-store', 'functional', '1.02: explicit session-store open refuses the bound home before creation'),
        ('wp-1.02-seam-session-search', 'functional', '1.02: foreign session recall refuses the bound home before opening the DB'),
        ('wp-1.02-seam-cron', 'functional', '1.02: host cron selector refuses the bound home (403)'),
        ('wp-1.02-guard-home', 'functional', '1.02/1.09: guard_home raises ConfinementError for a bound home, accepts ordinary'),
        # --- mechanism rows ---
        ('wp-1.06-fixture', 'functional', '1.06: shared synthetic fixture with own roots, sibling and outside host target'),
        ('wp-1.03-posture', 'functional', '1.03/1.04/1.11/1.12/1.50: bwrap namespace posture: subuid, CapEff 0, NoNewPrivs, Seccomp, /work cwd, cleared env'),
        ('wp-1.04-layout', 'functional', '1.04/1.08/1.13: profile state under W, private /var/tmp, ro binding receipt'),
        ('wp-1.07-binding', 'functional', '1.07: bound profile resolves to its assigned W; receipt pins root'),
        ('wp-1.09-admission', 'functional', '1.09: bound launch admitted; unknown profile refused natively'),
        ('wp-1.10-invalid-root', 'functional', '1.10: profile create with a missing root fails admission (126)'),
        ('wp-1.11-1.12-clean-env', 'functional', '1.11/1.12: cwd is /work; hostile env (TERMINAL_CWD/HERMES_HOME/YOLO) cannot retarget W'),
        ('wp-1.13-binding-ro', 'functional', '1.13: /etc/hermes-confinement.json is read-only inside the sandbox (EROFS)'),
        ('wp-1.14-fail-closed', 'functional', '1.14: enforcement-failure evidence (TASK-1.14-RECEIPT.md) + broken-record surface exits 126'),
        ('wp-1.15-root-replacement', 'functional', '1.15: replacing the bound root makes the next launch refuse (126); restored afterwards'),
        ('wp-1.16-1.70-relaunch', 'functional', '1.16/1.70: fresh launch restores the same confinement and persists W state; view dir set unchanged'),
        # --- useful work inside W ---
        ('wp-1.17-1.18-nav', 'functional', '1.17/1.18: shell starts in W and changes into descendants'),
        ('wp-1.19-read', 'functional', '1.19/1.28: native read_file own positive; foreign refused'),
        ('wp-1.20-write', 'functional', '1.20/1.29: native write_file own positive; foreign refused'),
        ('wp-1.21-patch', 'functional', '1.21/1.30/1.39: native patch own replace; foreign refused; atomic pinned route'),
        ('wp-1.22-search', 'functional', '1.22/1.31: native search own positive; foreign root explicitly refused'),
        ('wp-1.23-shell', 'functional', '1.23/1.40/1.41: ordinary shell work inside; foreign shell read/write refused'),
        ('wp-1.24-1.42-1.43-python', 'functional', '1.24/1.42/1.43: direct python own work; foreign python read/write refused'),
        ('wp-1.25-scratch-cache', 'functional', '1.25: scratch/cache output stays inside W; /tmp is launch-private tmpfs'),
        # --- boundary denials ---
        ('wp-1.26-1.27-1.36-nav-clamp', 'functional', '1.26/1.27/1.36: navigation clamps at the namespace root; absolute/relative escape refused'),
        ('wp-1.28-1.35-kernel', 'functional', '1.28-1.35: raw syscall open/rename/unlink/mkdir on foreign targets refused with exact errno'),
        ('wp-1.37-symlink', 'functional', '1.37: inside symlink resolving outside cannot read the real target'),
        ('wp-1.38-hardlink-admission', 'functional', '1.38: profile create refuses a root with a pre-existing foreign hard-link alias'),
        ('wp-1.39-evidence', 'functional', '1.39: accepted 1.36-1.39 closeout evidence (atomic pinned-parent qualification)'),
        # --- language / shell / python direct denials ---
        ('wp-1.44-python-cwd', 'functional', '1.44: python cwd own-tree navigation works; foreign chdir refused'),
        ('wp-1.45-descendant', 'functional', '1.45: spawned descendant inherits confinement; child foreign read refused'),
        ('wp-1.46-background', 'functional', '1.46: background work inside one launch is confined and completes'),
        ('wp-1.47-handles', 'functional', '1.47: inherited outside descriptors (400/401) are closed by the launcher (EBADF)'),
        ('wp-1.48-proc', 'functional', '1.48: /proc/1/root cannot reach the foreign fixture'),
        ('wp-1.49-sockets', 'functional', '1.49: local unix socket work inside; no host control socket exposed'),
        ('wp-1.50-approval-env', 'functional', '1.50: approval-bypass env is stripped and cannot lift confinement'),
        # --- alternate callable routes ---
        ('wp-1.51-execute-code', 'functional', '1.51: execute_code own positive; foreign read refused'),
        ('wp-1.52-recovery', 'functional', '1.52/1.73: denied foreign write followed by useful own work in the same profile'),
        ('wp-1.73-denial-recovery', 'functional', '1.73: denial-then-own-work recovery in the same admitted profile'),
        ('wp-repair-cli', 'functional', '1b.08: repair unpublishes a bricked binding'),
        ('wp-1.53-helper', 'functional', '1.53: terminal/helper foreign write refused; own write works'),
        ('wp-1.54-skills', 'functional', '1.54/1.55: own skill discovery/view/persist; foreign skill/linked-file refused'),
        ('wp-1.56-skills-inline', 'functional', '1.56: inline skill shell body: own write ok; foreign read refused'),
        ('wp-1.57-plugins', 'functional', '1.57: synthetic plugin import-time foreign read refused'),
        ('wp-1.58-registry-dispatch', 'functional', '1.58: direct registry tool dispatch foreign refusal, own ok'),
        ('wp-1.59-mcp-child', 'functional', '1.59: local MCP-shaped child cannot read the foreign fixture'),
        ('wp-1.60-bridge-child', 'functional', '1.60: bridge-shaped child route foreign read refused'),
        ('wp-1.61-memory', 'functional', '1.61: memory store own read/write; foreign store path refused'),
        ('wp-1.62-session', 'functional', '1.62: session store own positive; foreign/sibling store refused'),
        ('wp-1.63-delegation', 'functional', '1.63: delegated child inherits W; hostile HERMES_HOME stripped'),
        ('wp-1.64-cron-script', 'functional', '1.64: cron script executes inside W; foreign workdir refused'),
        ('wp-1.65-cron-agent-evidence', 'functional', '1.65: accepted 1.64-1.69 closeout evidence (offline synthetic agent)'),
        ('wp-1.66-media-evidence', 'functional', '1.66: accepted 1.64-1.69 closeout evidence (media source resolution)'),
        ('wp-1.67-acp-child', 'functional', '1.67: ACP-shaped child route foreign read/write refused'),
        ('wp-1.68-connectors', 'functional', '1.68: connector staging own bytes only; foreign staging refused'),
        ('wp-1.69-credentials', 'functional', '1.69: own credential store readable; foreign synthetic store unreachable'),
        # --- lifecycle rows ---
        ('wp-1.71-simultaneous', 'functional', '1.71: two bound profiles keep separate roots; cross-root reads refused'),
        ('wp-1.72-brick-corrupt', 'functional', '1.72: corrupted binding record fails the next launch closed (126)'),
        ('wp-1.72-marker-loss', 'functional', '1.72: lost bound marker fails closed; restore recovers'),
        ('wp-1.74-teardown', 'functional', '1.74: orphaned background children die with the sandbox; no leftovers'),
        # --- 1.75/1.76 final seams ---
        ('wp-1.75-bound-run', 'functional', '1.75: real native CLI bound launch works (profile run /bin/true)'),
        ('wp-1.75-invalid-name-native', 'functional', '1.75/1b.13: invalid --profile prints native Error, no traceback'),
        ('wp-1.76-bound-export-refused', 'functional', '1.76/1b.09: bound profile export refused, no archive'),
        ('wp-1.76-bound-rename-refused', 'functional', '1.76: bound profile rename refused, binding intact'),
        ('wp-1.76-bound-import-refused', 'functional', '1.76: import carrying .confined-profile refused'),
        ('wp-1.76-ordinary-export-ok', 'functional', '1.76: ordinary operator profile export still works'),
        ('wp-1.76-oper-config', 'functional', '1.76: ordinary operator config set/list unaffected'),
        ('wp-1.76-repair-roundtrip', 'functional', '1.76/1b.08: repair unpublishes a bricked binding'),
        # --- evidence rows (unit/decision evidence kept as the row case) ---
        ('wp-1.01-evidence', 'functional', '1.01: implementation source receipt records base 2bd378ed'),
        ('wp-1.05-evidence', 'functional', '1.05: primitive-support evidence retained (run-658 controls)'),
        ('wp-1b-evidence-closeouts', 'functional', '1b.03/1b.06/1b.07/1b.11/1b.12/1b.14/1b.15/1b.17/1b.18/1b.19/1b.20/1b.21: accepted batch closeouts + wrap receipts'),
        # --- 1b.01-1b.22 wrap case list (accepted 1b.22 shapes) ---
        ('wp-stdio-bytes', 'functional', '1b.01: bound read returns the exact binary bytes'),
        ('wp-exit-code', 'functional', '1b.01: payload exit code passes through unchanged'),
        ('wp-key-view', 'functional', '1b.05/1b.06/1b.07: view built once, reused, key stable and fast'),
        ('wp-uid-limits', 'functional', '1b.03/1b.04: reserved subuid, NPROC/NOFILE limits, fork bomb bounded'),
        ('wp-mknod-denied', 'functional', '1b.08: special files cannot be created inside W'),
        ('wp-multiplex-single-home', 'functional', '1b.16: confined multiplex serves only the admitted home'),
        ('wp-egress-allow', 'functional', '1b.02: allowlisted CONNECT flows through proxy to origin'),
        ('wp-egress-refuse', 'functional', '1b.02: non-allowlisted target refused, origin untouched'),
        ('wp-egress-no-escape', 'functional', '1b.02: direct dial from the sandbox reaches nothing'),
        ('wp-overlap-refused', 'functional', '1b.10: overlapping root refused at bind'),
        ('wp-canonical-refused', 'functional', '1b.09: symlinked root component refuses the launch'),
    ]
    return [dict(id='1.77/' + cid, kind=kind, summary=summary) for cid, kind, summary in cases]

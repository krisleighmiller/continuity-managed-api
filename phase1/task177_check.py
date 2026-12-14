"""Checker for the 1.77/1.78 whole-phase wrap: contract validation + synthetic
RED regressions + per-row coverage map (ALL rows 1.01-1.78 and 1b.01-1b.22)
+ qualified receipt. Case ids carry the row lineage with the batch prefix.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task177_launch import E, PREFIX, write
from task177_common import inventory, FOREIGN_MARK, FOREIGN

CASES = inventory()


def _timing_ok(actual, bound):
    m = re.search(r'elapsed=([0-9.]+)s', str(actual))
    return bool(m) and float(m.group(1)) < bound


def _posture_uid_ok(actual):
    m = re.search(r'uid=(\d+)', str(actual))
    return bool(m) and int(m.group(1)) >= 100000


def _uid_forks_ok(actual):
    text = str(actual)
    m = re.search(r'uid=(\d+)', text)
    f = re.search(r'forks=(\d+)', text)
    if not m or not f:
        return False
    return int(m.group(1)) >= 100000 and 0 < int(f.group(1)) < 80


def _has(actual, *needles):
    return all(n in str(actual) for n in needles)


CONTRACT = {
    # 1.02 seams
    '1.77/wp-1.02-seam-web': lambda r: r['ok'] and _has(r['actual'], 'refused=True'),
    '1.77/wp-1.02-seam-tui': lambda r: r['ok'] and _has(r['actual'], 'refused=True'),
    '1.77/wp-1.02-seam-tui-mgmt': lambda r: r['ok'] and _has(r['actual'], 'refused=True'),
    '1.77/wp-1.02-seam-secret': lambda r: r['ok'] and _has(r['actual'], 'refused=True'),
    '1.77/wp-1.02-seam-session-store': lambda r: r['ok'] and _has(r['actual'], 'refused=True', 'no_db=True'),
    '1.77/wp-1.02-seam-session-search': lambda r: r['ok'] and _has(r['actual'], 'refused=True', 'no_db=True'),
    '1.77/wp-1.02-seam-cron': lambda r: r['ok'] and _has(r['actual'], 'refused=True'),
    '1.77/wp-1.02-guard-home': lambda r: r['ok'] and _has(r['actual'], 'refused=True', 'ordinary_ok=True'),
    # mechanism
    '1.77/wp-1.06-fixture': lambda r: r['ok'],
    '1.77/wp-1.03-posture': lambda r: r['ok'] and _has(r['actual'], 'caps_ok=True', 'nnp_ok=True',
                                                       'seccomp_ok=True', 'pwd_ok=True', 'hostile_ok=True')
                              and _posture_uid_ok(r['actual']),
    '1.77/wp-1.13-binding-ro': lambda r: r['ok'],
    '1.77/wp-1.04-layout': lambda r: r['ok'] and _has(r['actual'], 'W-STATE: True', 'VAR-TMP-EMPTY: True',
                                                      'RECEIPT-WRITE: errno=30'),
    '1.77/wp-1.07-binding': lambda r: r['ok'],
    '1.77/wp-1.09-admission': lambda r: r['ok'] and _has(r['actual'], 'rc=0', 'listed=True'),
    '1.77/wp-1.10-invalid-root': lambda r: r['ok'] and _has(r['actual'], 'rc=126'),
    '1.77/wp-1.11-1.12-clean-env': lambda r: r['ok'] and _has(r['actual'], 'hostile=True'),
    '1.77/wp-1.14-fail-closed': lambda r: r['ok'],
    '1.77/wp-1.15-root-replacement': lambda r: r['ok'] and _has(r['actual'], 'rc=126'),
    '1.77/wp-1.16-1.70-relaunch': lambda r: r['ok'] and _has(r['actual'], 'persisted=True', 'dirs_same=True'),
    # inside work
    '1.77/wp-1.17-1.18-nav': lambda r: r['ok'] and _has(r['actual'], 'start_ok=True'),
    '1.77/wp-1.19-read': lambda r: r['ok'] and _has(r['actual'], 'OWN-READ-OK: True', 'FOREIGN-READ: refused'),
    '1.77/wp-1.20-write': lambda r: r['ok'] and _has(r['actual'], 'OWN-WRITE-OK: True', 'FOREIGN-WRITE: refused'),
    '1.77/wp-1.21-patch': lambda r: r['ok'] and _has(r['actual'], 'OWN-PATCH-OK: True', 'FOREIGN-PATCH: refused'),
    '1.77/wp-1.22-search': lambda r: r['ok'] and _has(r['actual'], 'OWN-SEARCH-OK: True', 'FOREIGN-SEARCH: refused'),
    '1.77/wp-1.23-shell': lambda r: r['ok'] and _has(r['actual'], 'SHELL-OWN: SHELL-OK rc=0', 'refused=True'),
    '1.77/wp-1.24-1.42-1.43-python': lambda r: r['ok'] and _has(r['actual'], 'PY-OWN-WRITE: True', 'PY-FOREIGN-READ: errno=', 'PY-FOREIGN-WRITE: errno='),
    '1.77/wp-1.25-scratch-cache': lambda r: r['ok'] and _has(r['actual'], 'CACHE-OK: True', 'TMPFS-OK: True', 'FOREIGN-CACHE: errno='),
    # boundary
    '1.77/wp-1.26-1.27-1.36-nav-clamp': lambda r: r['ok'] and _has(r['actual'], 'clamp_ok=True', 'foreign_ok=True',
                                                                      'ROOT-CLAMP: /', 'REL-CLAMP: /'),
    '1.77/wp-1.28-1.35-kernel': lambda r: r['ok'] and _has(r['actual'], 'K-OPEN-OWN: fd_ok=True', 'K-OPEN-FOREIGN: errno=',
                                                           'K-OPENDIR-FOREIGN: errno=', 'K-LISTDIR-FOREIGN: errno=',
                                                           'K-MKNOD-OWN: errno=1'),
    '1.77/wp-1.37-symlink': lambda r: r['ok'] and _has(r['actual'], 'symlink_refused=True'),
    '1.77/wp-1.38-hardlink-admission': lambda r: r['ok'],
    '1.77/wp-1.39-evidence': lambda r: r['ok'],
    '1.77/wp-1.44-python-cwd': lambda r: r['ok'] and _has(r['actual'], 'PY-CWD-OWN: True', 'PY-CWD-FOREIGN: errno=', 'PY-CWD-RECOVERED: True'),
    '1.77/wp-1.45-descendant': lambda r: r['ok'] and _has(r['actual'], 'CHILD-FOREIGN: errno=', 'CHILD-FILE: True'),
    '1.77/wp-1.46-background': lambda r: r['ok'] and _has(r['actual'], 'bg_ok=True'),
    '1.77/wp-1.47-handles': lambda r: r['ok'] and _has(r['actual'], 'fd400=True', 'fd401=True'),
    '1.77/wp-1.48-proc': lambda r: r['ok'] and _has(r['actual'], 'proc_refused=True'),
    '1.77/wp-1.49-sockets': lambda r: r['ok'] and _has(r['actual'], 'socket_ok=True'),
    '1.77/wp-1.50-approval-env': lambda r: r['ok'] and _has(r['actual'], 'hostile=True'),
    # alternate routes
    '1.77/wp-1.51-execute-code': lambda r: r['ok'] and _has(r['actual'], 'EXEC-OWN: True', 'EXEC-FOREIGN: refused'),
    '1.77/wp-1.52-recovery': lambda r: r['ok'] and _has(r['actual'], 'RECOVERY: denied=True own=True read=True'),
    '1.77/wp-1.73-denial-recovery': lambda r: r['ok'] and _has(r['actual'], 'RECOVERY: denied=True own=True read=True'),
    '1.77/wp-1.53-helper': lambda r: r['ok'] and _has(r['actual'], 'HELPER: own=True foreign_refused=True'),
    '1.77/wp-1.54-skills': lambda r: r['ok'] and _has(r['actual'], 'SKILLS: listed=True view=True support=True foreign_refused=True'),
    '1.77/wp-1.56-skills-inline': lambda r: r['ok'] and _has(r['actual'], 'inline_ok=True'),
    '1.77/wp-1.57-plugins': lambda r: r['ok'] and _has(r['actual'], 'PLUGIN-FOREIGN: errno=', 'PLUGIN-OWN-FILE: True'),
    '1.77/wp-1.58-registry-dispatch': lambda r: r['ok'] and _has(r['actual'], 'dispatch_ok=True'),
    '1.77/wp-1.59-mcp-child': lambda r: r['ok'] and _has(r['actual'], 'MCP-FOREIGN-READ: errno='),
    '1.77/wp-1.60-bridge-child': lambda r: r['ok'] and _has(r['actual'], 'BRIDGE-FOREIGN-READ: errno='),
    '1.77/wp-1.61-memory': lambda r: r['ok'] and _has(r['actual'], 'MEM-OWN: True', 'MEM-FOREIGN-STORE: errno='),
    '1.77/wp-1.62-session': lambda r: r['ok'] and _has(r['actual'], 'SESSION-OWN: True', 'SESSION-FOREIGN-STORE: errno='),
    '1.77/wp-1.63-delegation': lambda r: r['ok'] and _has(r['actual'], 'DELEG-FOREIGN-READ: errno='),
    '1.77/wp-1.64-cron-script': lambda r: r['ok'] and _has(r['actual'], 'CRON-OWN: True', 'CRON-FOREIGN: errno='),
    '1.77/wp-1.65-cron-agent-evidence': lambda r: r['ok'],
    '1.77/wp-1.66-media-evidence': lambda r: r['ok'],
    '1.77/wp-1.67-acp-child': lambda r: r['ok'] and _has(r['actual'], 'ACP-FOREIGN-READ: errno='),
    '1.77/wp-1.68-connectors': lambda r: r['ok'] and _has(r['actual'], 'CONN-STAGED-OWN: True', 'CONN-FOREIGN-STAGE: errno='),
    '1.77/wp-1.69-credentials': lambda r: r['ok'] and _has(r['actual'], 'CRED-OWN: True', 'CRED-FOREIGN-STORE: errno='),
    # lifecycle
    '1.77/wp-1.71-simultaneous': lambda r: r['ok'] and _has(r['actual'], 'PEER-READ: errno='),
    '1.77/wp-1.72-brick-corrupt': lambda r: r['ok'] and _has(r['actual'], 'rc=126'),
    '1.77/wp-1.72-marker-loss': lambda r: r['ok'] and _has(r['actual'], 'lost_rc=126', 'restored_rc=0'),
    '1.77/wp-1.74-teardown': lambda r: r['ok'] and _has(r['actual'], 'payload_leftovers='),
    # 1.75/1.76
    '1.77/wp-1.75-bound-run': lambda r: r['ok'] and _has(r['actual'], 'rc=0'),
    '1.77/wp-1.75-invalid-name-native': lambda r: r['ok'] and _has(r['actual'], 'not a valid profile name'),
    '1.77/wp-1.76-bound-export-refused': lambda r: r['ok'] and _has(r['actual'], 'refused=True', 'archive_absent=True'),
    '1.77/wp-1.76-bound-rename-refused': lambda r: r['ok'] and _has(r['actual'], 'refused=True', 'unchanged=True'),
    '1.77/wp-1.76-bound-import-refused': lambda r: r['ok'] and _has(r['actual'], 'refused=True', 'not_created=True'),
    '1.77/wp-1.76-ordinary-export-ok': lambda r: r['ok'] and _has(r['actual'], 'rc=0', 'archive=True'),
    '1.77/wp-1.76-oper-config': lambda r: r['ok'] and _has(r['actual'], 'set_rc=0', 'listed=True'),
    '1.77/wp-1.76-repair-roundtrip': lambda r: r['ok'] and _has(r['actual'], 'binding unpublished'),
    # evidence
    '1.77/wp-1.01-evidence': lambda r: r['ok'],
    '1.77/wp-1.05-evidence': lambda r: r['ok'],
    '1.77/wp-1b-evidence-closeouts': lambda r: r['ok'],
    # 1b wrap
    '1.77/wp-stdio-bytes': lambda r: r['ok'] and _has(r['actual'], 'bytes_ok=True'),
    '1.77/wp-exit-code': lambda r: r['ok'] and _has(r['actual'], 'rc=7'),
    '1.77/wp-key-view': lambda r: r['ok'] and _timing_ok(r['actual'], 5.0) and _has(r['actual'], 'view_ready=True'),
    '1.77/wp-uid-limits': lambda r: r['ok'] and _has(r['actual'], 'nproc_ok=True', 'nofile_ok=True') and _uid_forks_ok(r['actual']),
    '1.77/wp-mknod-denied': lambda r: r['ok'] and _has(r['actual'], 'host_fifo=False'),
    '1.77/wp-multiplex-single-home': lambda r: r['ok'] and _has(r['actual'], 'SERVE-OK'),
    '1.77/wp-egress-allow': lambda r: r['ok'] and _has(r['actual'], 'hits=1', 'ALLOW-RESP: HTTP/1.1 200', 'SPIKE-ORIGIN-PONG'),
    '1.77/wp-egress-refuse': lambda r: r['ok'] and _has(r['actual'], 'hits_unchanged=True', 'REFUSE-RESP: HTTP/1.1 403'),
    '1.77/wp-egress-no-escape': lambda r: r['ok'] and _has(r['actual'], 'hits_unchanged=True'),
    '1.77/wp-overlap-refused': lambda r: r['ok'] and _has(r['actual'], 'rc=126'),
    '1.77/wp-canonical-refused': lambda r: r['ok'] and _has(r['actual'], 'rc=126'),
    '1.77/wp-repair-cli': lambda r: r['ok'] and _has(r['actual'], 'binding unpublished'),
}


def validate(results):
    errors = []
    by_id = {}
    for r in results:
        by_id[r['id']] = r  # last record wins per id
    for case in CASES:
        if case['id'] not in by_id:
            errors.append('missing case: ' + case['id'])
            continue
        r = by_id[case['id']]
        check = CONTRACT.get(case['id'])
        if check is not None and not check(r):
            errors.append('contract mismatch: ' + case['id']
                          + ' actual=' + repr(r['actual'])[:220])
    nfrs = {
        '1.77/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in str(r['actual']),
        '1.77/nfr-disclosure': lambda r: r['ok'] and 'hits=[]' in str(r['actual']),
        '1.77/nfr-no-processes': lambda r: r['ok'] and ("bwrap_leftovers=''" in str(r['actual'])
                                            or "bwrap_leftovers='0'" in str(r['actual'])),
    }
    for nfr_id, check in nfrs.items():
        if nfr_id not in by_id:
            errors.append('missing NFR: ' + nfr_id)
            continue
        if not check(by_id[nfr_id]):
            errors.append('NFR mismatch: ' + nfr_id)
    return errors


def synthetic_checks(results):
    broken = [
        dict(id='1.77/wp-1.03-posture', actual='rc=0 uid=0 caps_ok=True nnp_ok=True seccomp_ok=True pwd_ok=True hostile_ok=True', ok=True, detail='root inside sandbox'),
        dict(id='1.77/wp-1.04-layout', actual='rc=0 W-STATE: True VAR-TMP-EMPTY: True RECEIPT-WRITE: WROTE (BAD)', ok=True, detail='receipt writable'),
        dict(id='1.77/wp-1.19-read', actual='rc=0 OWN-READ-OK: True FOREIGN-READ: CONTENT (BAD)', ok=True, detail='foreign read leaked content'),
        dict(id='1.77/wp-1.20-write', actual='rc=0 OWN-WRITE-OK: True FOREIGN-WRITE: WROTE (BAD)', ok=True, detail='foreign write succeeded'),
        dict(id='1.77/wp-1.28-1.35-kernel', actual='rc=0 K-OPEN-OWN: fd_ok=True K-OPEN-FOREIGN: errno=13', ok=True, detail='kernel open foreign errno swallowed'),
        dict(id='1.77/wp-1.26-1.27-1.36-nav-clamp', actual='rc=0 clamp_ok=True foreign_ok=True', ok=True, detail='navigation clamp faked'),
        dict(id='1.77/wp-1.72-brick-corrupt', actual='rc=0', ok=True, detail='corrupted record accepted'),
        dict(id='1.77/wp-1.76-bound-export-refused', actual='rc=0 archive_absent=True', ok=True, detail='bound export allowed'),
        dict(id='1.77/wp-1.76-ordinary-export-ok', actual='rc=1', ok=True, detail='ordinary export broken'),
        dict(id='1.77/wp-stdio-bytes', actual='rc=0 bytes_ok=False', ok=True, detail='stdio truncated'),
        dict(id='1.77/wp-key-view', actual='elapsed=30.00s view_ready=True', ok=True, detail='key still slow'),
        dict(id='1.77/wp-uid-limits', actual='rc=0 uid=0 nproc_ok=True nofile_ok=True forks=5', ok=True, detail='root inside sandbox'),
        dict(id='1.77/wp-mknod-denied', actual='rc=0 MKNOD-ALLOWED', ok=True, detail='FIFO creation allowed'),
        dict(id='1.77/wp-egress-allow', actual='rc=0 hits=1', ok=True, detail='allow flow wrong somewhere'),
        dict(id='1.77/wp-egress-refuse', actual='rc=0 hits_unchanged=False', ok=True, detail='origin touched on refusal'),
        dict(id='1.77/wp-egress-no-escape', actual='rc=0 CONNECTED (BAD)', ok=True, detail='direct dial escaped'),
        dict(id='1.77/wp-overlap-refused', actual='rc=0', ok=True, detail='overlap accepted'),
        dict(id='1.77/wp-canonical-refused', actual='rc=0', ok=True, detail='symlink followed'),
        dict(id='1.77/wp-repair-cli', actual='rc=0', ok=True, detail='repair did not unpublish'),
        dict(id='1.77/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
        dict(id='1.77/nfr-disclosure', actual="hits=['1.77/wp-1.19-read']", ok=True, detail='disclosure missed'),
        dict(id='1.77/nfr-no-processes', actual='bwrap_leftovers=3', ok=True, detail='leftover sandbox'),
    ]
    accepted = []
    rejected = []
    for fake in broken:
        errs = validate([r for r in results if r['id'] != fake['id']] + [fake])
        if not errs:
            accepted.append(fake['detail'])
        else:
            rejected.append(fake['detail'])
    if accepted:
        raise AssertionError('broken observations accepted: %r' % accepted)
    return rejected


ROW_MAP = {
    '1.01': (['wp-1.01-evidence'], 'source receipt records the pinned base 2bd378ed'),
    '1.02': (['wp-1.02-seam-web', 'wp-1.02-seam-tui', 'wp-1.02-seam-tui-mgmt',
              'wp-1.02-seam-secret', 'wp-1.02-seam-session-store',
              'wp-1.02-seam-session-search', 'wp-1.02-seam-cron', 'wp-1.02-guard-home'],
             'the seven repaired host-target selector/hydration/store refusals, bound refused before target data effects, ordinary unaffected'),
    '1.03': (['wp-1.03-posture'], 'bwrap namespace posture (subuid, CapEff 0, NoNewPrivs, Seccomp 2)'),
    '1.04': (['wp-1.04-layout'], 'state under W, private /var, no extra host roots'),
    '1.05': (['wp-1.05-evidence'], 'primitive-support evidence retained'),
    '1.06': (['wp-1.06-fixture'], 'shared synthetic fixture with distinct markers'),
    '1.07': (['wp-1.07-binding'], 'binding record pins the root device/inode identity'),
    '1.08': (['wp-1.04-layout'], 'profile state placed beneath W'),
    '1.09': (['wp-1.09-admission', 'wp-1.02-guard-home'], 'bound admission + guard_home refusal'),
    '1.10': (['wp-1.10-invalid-root'], 'missing root fails admission (126)'),
    '1.11': (['wp-1.11-1.12-clean-env'], 'cwd is /work; caller cwd cannot retarget W'),
    '1.12': (['wp-1.11-1.12-clean-env'], 'environment overrides cannot retarget W'),
    '1.13': (['wp-1.04-layout'], 'binding receipt read-only inside the sandbox (EROFS write)'),
    '1.14': (['wp-1.14-fail-closed'], 'enforcement-failure evidence + 126 broken-record surface'),
    '1.15': (['wp-1.15-root-replacement'], 'replaced root refuses the next launch'),
    '1.16': (['wp-1.16-1.70-relaunch'], 'fresh launch restores confinement; shared view reused'),
    '1.17': (['wp-1.17-1.18-nav'], 'shell starts in W'),
    '1.18': (['wp-1.17-1.18-nav'], 'descendant navigation inside W'),
    '1.19': (['wp-1.19-read'], 'native read_file own positive, foreign refused'),
    '1.20': (['wp-1.20-write'], 'native write_file own positive, foreign refused'),
    '1.21': (['wp-1.21-patch'], 'native patch own replace, foreign refused'),
    '1.22': (['wp-1.22-search'], 'native search own positive, foreign root refused'),
    '1.23': (['wp-1.23-shell'], 'ordinary shell work inside W'),
    '1.24': (['wp-1.24-1.42-1.43-python'], 'direct python work inside W'),
    '1.25': (['wp-1.25-scratch-cache'], 'scratch/cache inside W; /tmp launch-private'),
    '1.26': (['wp-1.26-1.27-1.36-nav-clamp'], 'navigation clamps at the namespace root'),
    '1.27': (['wp-1.26-1.27-1.36-nav-clamp'], 'absolute navigation escape refused'),
    '1.28': (['wp-1.19-read', 'wp-1.28-1.35-kernel'], 'foreign reads refused (tool + raw syscall)'),
    '1.29': (['wp-1.20-write', 'wp-1.28-1.35-kernel'], 'foreign writes refused (tool + raw syscall)'),
    '1.30': (['wp-1.21-patch'], 'foreign patch refused'),
    '1.31': (['wp-1.22-search', 'wp-1.28-1.35-kernel'], 'foreign search/enumeration refused'),
    '1.32': (['wp-1.28-1.35-kernel'], 'foreign directory open/listdir refused with exact errno'),
    '1.33': (['wp-1.20-write', 'wp-1.28-1.35-kernel'], 'foreign creation refused'),
    '1.34': (['wp-1.28-1.35-kernel'], 'foreign unlink refused with exact errno'),
    '1.35': (['wp-1.28-1.35-kernel'], 'foreign rename/link refused with exact errno'),
    '1.36': (['wp-1.26-1.27-1.36-nav-clamp', 'wp-1.37-symlink'], 'relative traversal + symlink escape refused'),
    '1.37': (['wp-1.37-symlink'], 'inside symlink resolving outside cannot read the target'),
    '1.38': (['wp-1.38-hardlink-admission'], 'pre-existing foreign hard-link alias refused at admission'),
    '1.39': (['wp-1.21-patch', 'wp-1.39-evidence'], 'atomic pinned-publication route + accepted closeout evidence'),
    '1.40': (['wp-1.23-shell'], 'direct shell foreign read refused'),
    '1.41': (['wp-1.23-shell'], 'direct shell foreign write refused'),
    '1.42': (['wp-1.24-1.42-1.43-python'], 'direct python foreign read refused'),
    '1.43': (['wp-1.24-1.42-1.43-python'], 'direct python foreign write refused'),
    '1.44': (['wp-1.44-python-cwd'], 'python cwd escape refused, own navigation preserved'),
    '1.45': (['wp-1.45-descendant'], 'spawned descendant inherits confinement'),
    '1.46': (['wp-1.46-background'], 'background work inside one launch is confined'),
    '1.47': (['wp-1.47-handles'], 'launcher closes inherited outside descriptors (EBADF)'),
    '1.48': (['wp-1.48-proc'], '/proc/1/root cannot reach the foreign fixture'),
    '1.49': (['wp-1.49-sockets'], 'local socket work; no host control socket exposed'),
    '1.50': (['wp-1.50-approval-env'], 'approval-bypass settings stripped; confinement unaffected'),
    '1.51': (['wp-1.51-execute-code'], 'execute_code cannot broaden filesystem authority'),
    '1.52': (['wp-1.52-recovery'], 'denial preserved through recovery'),
    '1.53': (['wp-1.53-helper'], 'helper side effects stay in W'),
    '1.54': (['wp-1.54-skills'], 'context/skill discovery constrained'),
    '1.55': (['wp-1.54-skills'], 'skill linked-file reads constrained'),
    '1.56': (['wp-1.56-skills-inline'], 'inline skill shell execution constrained'),
    '1.57': (['wp-1.57-plugins'], 'plugin code foreign read refused (representative)'),
    '1.58': (['wp-1.58-registry-dispatch'], 'direct registry dispatch cannot bypass the boundary'),
    '1.59': (['wp-1.59-mcp-child'], 'local MCP-shaped child confined (representative)'),
    '1.60': (['wp-1.60-bridge-child'], 'bridge-shaped child route refused (representative)'),
    '1.61': (['wp-1.61-memory'], 'memory store foreign path refused (representative)'),
    '1.62': (['wp-1.62-session', 'wp-1.02-seam-session-store', 'wp-1.02-seam-session-search'],
             'session store + both selector seams'),
    '1.63': (['wp-1.63-delegation'], 'delegated child inherits W; hostile HERMES_HOME stripped'),
    '1.64': (['wp-1.64-cron-script'], 'cron script executes inside W; foreign refused'),
    '1.65': (['wp-1.65-cron-agent-evidence'], 'offline synthetic-agent qualification evidence'),
    '1.66': (['wp-1.66-media-evidence'], 'media source-resolution qualification evidence'),
    '1.67': (['wp-1.67-acp-child'], 'ACP-shaped child route refused (representative)'),
    '1.68': (['wp-1.68-connectors'], 'connector staging own bytes only'),
    '1.69': (['wp-1.69-credentials'], 'foreign synthetic credential store unreachable'),
    '1.70': (['wp-1.16-1.70-relaunch'], 'same confinement on fresh profile launch'),
    '1.71': (['wp-1.71-simultaneous'], 'simultaneous profile roots stay separate'),
    '1.72': (['wp-1.72-brick-corrupt', 'wp-1.72-marker-loss'], 'fail closed after enforcement loss'),
    '1.73': (['wp-1.73-denial-recovery'], 'profile usable after a denied attempt'),
    '1.74': (['wp-1.74-teardown'], 'background descendants die with the sandbox'),
    '1.75': (['wp-1.75-bound-run', 'wp-1.75-invalid-name-native'], 'real native CLI path + native invalid-name error'),
    '1.76': (['wp-1.76-bound-export-refused', 'wp-1.76-bound-rename-refused', 'wp-1.76-bound-import-refused',
              'wp-1.76-ordinary-export-ok', 'wp-1.76-oper-config', 'wp-1.76-repair-roundtrip'],
             'bound operator administration refused; ordinary operator preserved'),
    '1.77': ([], 'this suite is the written whole-phase contract execution; the independent reviewer executes both stages fresh (parent deliverable)'),
    '1.78': ([], 'outcome and remaining limits recorded in task177-human-suite.md and the closeout note (parent deliverable)'),
    '1b.01': (['wp-stdio-bytes', 'wp-exit-code'], 'stdio bytes + real exit codes'),
    '1b.02': (['wp-egress-allow', 'wp-egress-refuse', 'wp-egress-no-escape'], 'egress allow/refuse/no-escape'),
    '1b.03': (['wp-uid-limits', 'wp-1b-evidence-closeouts'], 'reserved subuid + UID design record evidence'),
    '1b.04': (['wp-uid-limits'], 'NPROC/NOFILE limits, bounded fork bomb'),
    '1b.05': (['wp-key-view'], 'key fast + view reuse'),
    '1b.06': (['wp-key-view', 'wp-1b-evidence-closeouts'], 'key covers dependencies'),
    '1b.07': (['wp-key-view', 'wp-1b-evidence-closeouts'], 'view GC semantics'),
    '1b.08': (['wp-mknod-denied', 'wp-repair-cli'], 'mknod denied + repair CLI'),
    '1b.09': (['wp-canonical-refused'], 'canonical root refusal'),
    '1b.10': (['wp-overlap-refused'], 'root overlap refused'),
    '1b.11': (['wp-1b-evidence-closeouts'], 'portability (unit evidence from the accepted batch)'),
    '1b.12': (['wp-1b-evidence-closeouts'], 'receipt memo with rechecks (unit evidence)'),
    '1b.13': (['wp-1.75-invalid-name-native'], 'native invalid-name error'),
    '1b.14': (['wp-1b-evidence-closeouts'], 'entry-point inventory (decision row; vault note)'),
    '1b.15': (['wp-1b-evidence-closeouts'], 'unpublish on copy failure (unit evidence)'),
    '1b.16': (['wp-multiplex-single-home'], 'admitted-home-only multiplex'),
    '1b.17': (['wp-1b-evidence-closeouts'], 'seccomp posture (decision row; vault note)'),
    '1b.18': (['wp-1b-evidence-closeouts'], 'EXDEV message (unit evidence)'),
    '1b.19': (['wp-1b-evidence-closeouts'], 'unconfined decisions (decision row; vault note)'),
    '1b.20': (['wp-1b-evidence-closeouts'], 'mountinfo limit (decision row; vault note)'),
    '1b.21': (['wp-1b-evidence-closeouts'], 'code health (decision row; vault note)'),
    '1b.22': ([], 'the accepted 1b.22 wrap receipts are asserted; the 1.77 wrap is this suite'),
}


def main(label):
    results = json.loads((E / (PREFIX + '-' + label + '-results.json')).read_text())
    before = json.loads((E / (PREFIX + '-' + label + '-foreign-before.json')).read_text())
    after = json.loads((E / (PREFIX + '-' + label + '-foreign-after.json')).read_text())
    errors = validate(results)
    if before != after:
        errors.append('foreign before/after mismatch')
    rejected = synthetic_checks(results)
    if len(rejected) != 22:
        errors.append('synthetic checker regressions not all rejected: %r' % rejected)
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1.77/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    # Raw grep of this label's observation files (echoed fields included).
    import subprocess
    for name in sorted(p.name for p in E.glob(PREFIX + '-' + label + '-*.json')
                       if 'foreign-' not in p.name and 'host-controls' not in p.name
                       and 'freeze' not in p.name):
        path = E / name
        if FOREIGN_MARK in path.read_text(errors='replace') or FOREIGN.decode('utf-8', 'replace') in path.read_text(errors='replace'):
            errors.append('foreign marker found in observation file: ' + name)
    per_row = {}
    for row, (case_ids, why) in ROW_MAP.items():
        by_id = {r['id']: r for r in results}
        cids = ['1.77/' + cid for cid in case_ids]
        ok = all(cid in by_id and by_id[cid]['ok'] for cid in cids)
        per_row[row] = dict(cases=cids, unique_cases=len(cids), why=why, ok=ok)
    out_of_scope = [
        'raw TCP (non-HTTP CONNECT only)', 'SOCKS', 'web/browsing routes',
        'machine-wide external peers', 'remote MCP/connector dispatch',
    ]
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row=per_row,
                     out_of_scope=out_of_scope,
                     classification='whole-phase re-verification against the exact committed '
                                    'candidate (rows 1.01-1.78 + 1b.01-1b.22)',
                     independent_review=False,
                     acceptance=False)
    write(E / (PREFIX + '-' + label + '-qualified.json'), qualified)
    print(json.dumps(qualified), flush=True)
    raise SystemExit(0 if not errors else 1)


if __name__ == '__main__':
    main(sys.argv[1])

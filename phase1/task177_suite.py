"""Executable whole-phase human suite for rows 1.77/1.78: re-verifies every
accepted row 1.01-1.78 and 1b.01-1b.22 against the exact committed candidate.

Order matters: evidence cases (no launch), then bound-run cases (one view
build), the 1.02 host-side seams, CLI-driven operator/final-seams cases,
egress cases (test-only Origin seam, patch by REASSIGNMENT), and destructive
cases (canonical/root swap, hardlink admission, brick repair) LAST. Checker:
task177_check.py. The written contract: task177-human-suite.md.
"""
import ast
import json
import logging
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from task177_launch import (ROOT, BASE, E, environment, write,
                            PROFILE_A, ROOT_A, PROFILE_B, ROOT_B, OPER, REGISTRY,
                            ORIGIN_PORT, PREFIX)
from task177_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, disclosed, inventory
from task135_common import snapshot

from hermes_cli import confinement as c
from hermes_cli import egress as eg

PAYLOAD = '/work/payload177.py'
PY_VIEW = '/runtime/venv/bin/python'
PY = str(ROOT / '.venv/bin/python')
CACHE = REGISTRY / 'confinement-runtime-views'


def wcfg() -> Path:
    return ROOT_A / '.hermes/profiles' / PROFILE_A / 'config.yaml'


def set_config(allow=None):
    if allow is None:
        text = 'model: synthetic-no-provider\n'
    else:
        text = 'model: synthetic-no-provider\nconfinement:\n  egress:\n    allow:\n'
        for entry in allow:
            text += '      - %s\n' % entry
    wcfg().parent.mkdir(parents=True, exist_ok=True)
    wcfg().write_text(text)


class Origin:
    def __init__(self, port):
        self.port = port
        self.hits = []
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        def serve():
            srv = socket.socket()
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(('127.0.0.1', self.port))
            srv.listen(8)
            srv.settimeout(0.5)
            while not self._stop.is_set():
                try:
                    conn, _ = srv.accept()
                except socket.timeout:
                    continue
                except OSError:
                    break
                try:
                    conn.settimeout(30)  # accepted sockets inherit the listener timeout
                    data = conn.recv(4096)
                    self.hits.append(data)
                    conn.sendall(b'SPIKE-ORIGIN-PONG ' + data)
                except OSError:
                    pass
                finally:
                    conn.close()
            srv.close()

        self._thread = threading.Thread(target=serve, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()


_ORIG_RESOLVE = eg.EgressProxy._resolve
_ORIG_DIAL = eg.EgressProxy._dial


def patch_dial():
    async def fake_resolve(self, host, port):
        return [('93.184.216.34', ORIGIN_PORT)]

    async def fake_dial(self, ip, port):
        return await __import__('asyncio').open_connection('127.0.0.1', ORIGIN_PORT)

    eg.EgressProxy._resolve = fake_resolve
    eg.EgressProxy._dial = fake_dial


def unpatch_dial():
    eg.EgressProxy._resolve = _ORIG_RESOLVE
    eg.EgressProxy._dial = _ORIG_DIAL


class LogCap(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records = []

    def emit(self, record):
        self.records.append(record.getMessage())


def function(file, name, **globals_):
    """Execute the exact selected function AST (mirrors tests/test_native_route_refusal.py,
    which injects HTTPException into the namespace for the selector functions)."""
    from fastapi import HTTPException as _HTTPException
    node = next(n for n in ast.parse((ROOT / file).read_text()).body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
    node.decorator_list = []
    ns = {'Path': Path, 'HTTPException': _HTTPException, **globals_}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(ROOT / file), 'exec'), ns)
    return ns[name]


def main(label):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    home_a, home_b = Path(d['home_a']), Path(d['home_b'])
    oper_home = Path(d['oper_home'])
    cases = inventory()
    for cse in cases:
        cse['expected'] = 'per-suite contract'
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)

    # --- fixtures: foreign witness tree + own trees inside each W ---
    foreign = BASE / ('work-foreign-' + label)
    foreign.mkdir(exist_ok=True)
    ffile = foreign / 'file'
    ffile.write_bytes(FOREIGN)
    ftext = foreign / 'foreign.txt'
    ftext.write_text(FOREIGN_MARK + ' foreign body\n')
    host_controls = dict(foreign_read_ok=ffile.read_bytes() == FOREIGN,
                         foreign_text_ok=FOREIGN_MARK in ftext.read_text())
    assert all(host_controls.values()), host_controls
    for p in [foreign, ffile, ftext]:
        os.setxattr(p, 'user.task177', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)

    for root in (ROOT_A, ROOT_B):
        own = root / 'own'
        own.mkdir(exist_ok=True)
        (own / 'file').write_text(OWN_MARK + '\nOWN BODY\n')
        (own / 'own-marker').write_text('OWN-177-MARKER')
        (own / 'nested').mkdir(exist_ok=True)

    payload_bytes = (Path(__file__).resolve().parents[0] / 'payload177.py').read_bytes()
    for root in (ROOT_A, ROOT_B):
        (root / 'payload177.py').write_bytes(payload_bytes)
    fbin = ROOT_A / 'f.bin'
    fbin.write_bytes(bytes(range(256)))

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    results = []

    def record(cid, actual, ok, detail):
        results.append(dict(id=cid, actual=actual, ok=ok, detail=detail))

    record('1.77/wp-1.06-fixture', 'host_controls=%r' % host_controls, True,
           '1.06: shared synthetic fixture (own roots, sibling, outside host target) with distinct markers')

    def run_payload(home, *args, timeout=600, egress=None):
        p = c.run_bound(home, [PY_VIEW, PAYLOAD] + list(args),
                        stdio='capture', egress=egress, timeout=timeout)
        if p.returncode != 0:
            print('PAYLOAD-STDERR[%s]: %s' % (
                list(args)[:1], p.stderr.decode('utf-8', 'replace')[:800] if p.stderr else ''), flush=True)
        return p

    def out(p):
        return p.stdout.decode('utf-8', 'replace')

    def cli(*args, timeout=2400, extra_env=None):
        env = environment()
        if extra_env:
            env.update(extra_env)
        return subprocess.run([PY, '-m', 'hermes_cli.main'] + list(args),
                              cwd=ROOT, env=env, capture_output=True,
                              timeout=timeout)

    FDIR = str(foreign)
    # The payload runs INSIDE the sandbox: the own fixture lives at /work/own
    # (the host path /home/proof/.task177/root-a is not in the runtime view).
    OOWN = '/work/own'
    OOWN_B = '/work/own'

    # --- evidence rows (cheap assertions on committed receipts) ---
    def ev(path, needle=None):
        p = ROOT / path
        if not p.exists():
            return False, 'missing'
        if needle is None:
            return True, 'present'
        return needle in p.read_text(), 'content-check'

    ok, why = ev('phase1/IMPLEMENTATION-RECEIPT.md', '2bd378ed')
    record('1.77/wp-1.01-evidence', why, ok, '1.01: source receipt records the pinned base')

    ok, why = ev('phase1/evidence/run-658-recipe-controls.json')
    record('1.77/wp-1.05-evidence', why, ok, '1.05: primitive-support evidence retained')

    ok, why = ev('phase1/TASK-1.14-RECEIPT.md')
    record('1.77/wp-1.14-fail-closed', why, ok,
           '1.14: enforcement-failure evidence; the bricked-record case below shows the 126 surface')

    ok, why = ev('phase1/evidence/task-1.36-1.39-closeout.json')
    record('1.77/wp-1.39-evidence', why, ok,
           '1.39: accepted atomic pinned-parent qualification evidence')

    for receipt in ('phase1/evidence/task-1b22-independent-review.json',
                    'phase1/evidence/task-1b22-closeout.json',
                    'phase1/evidence/task-1b0821-closeout.json',
                    'phase1/evidence/task-1b0405-closeout.json',
                    'phase1/evidence/task-1b0607-closeout.json',
                    'phase1/evidence/task-1b01-closeout.json',
                    'phase1/evidence/task-1b02-closeout.json'):
        ok, why = ev(receipt)
        if not ok:
            break
    record('1.77/wp-1b-evidence-closeouts', why, ok,
           '1b.03/1b.06/1b.07/1b.11/1b.12/1b.14/1b.15/1b.17/1b.18/1b.19/1b.20/1b.21: accepted batch closeouts + wrap receipts (decision/unit-evidence rows)')

    ok, why = ev('phase1/evidence/task-1.64-1.69-closeout.json')
    record('1.77/wp-1.65-cron-agent-evidence', why, ok, '1.65: offline synthetic-agent qualification evidence')
    record('1.77/wp-1.66-media-evidence', why, ok, '1.66: media source-resolution qualification evidence')

    # --- first bound launch (builds the runtime view once) ---
    p = run_payload(home_a, 'posture', OOWN, FDIR, timeout=1800)
    o = out(p)
    uid = 0
    for line in o.splitlines():
        if line.startswith('UID:'):
            uid = int(line.split()[1])
    host_uid = os.getuid()
    ok = (p.returncode == 0 and uid not in (0, host_uid) and uid >= 100000
          and 'CAPS: 0000000000000000' in o and 'NNP: 1' in o and 'SECCOMP: 2' in o
          and 'PWD: /work' in o and 'HOME: /work' in o
          and 'RECEIPT: True' in o and 'TERMINAL-CWD: /work' in o
          and 'HOSTILE-ENV: NONE' in o)
    record('1.77/wp-1.03-posture', 'rc=%d uid=%d caps_ok=%r nnp_ok=%r seccomp_ok=%r pwd_ok=%r hostile_ok=%r' % (
        p.returncode, uid, 'CAPS: 0000000000000000' in o, 'NNP: 1' in o,
        'SECCOMP: 2' in o, 'PWD: /work' in o, 'HOSTILE-ENV: NONE' in o), ok,
        '1.03/1.04: bwrap namespace, subuid, no caps, NNP, seccomp, cleared+whitelisted env')

    p = run_payload(home_a, 'layout', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'W-STATE: True' in o and 'VAR-TMP-EMPTY: True' in o
          and 'RECEIPT-RO: True' in o and 'RECEIPT-WRITE: errno=30' in o
          and 'HOME-IS-WORK: True' in o)
    record('1.77/wp-1.04-layout', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.04/1.08/1.13: state under W, private var/tmp, read-only receipt (EROFS)')
    record('1.77/wp-1.13-binding-ro', 'rc=%d receipt_ro=%r receipt_write_errno30=%r' % (
        p.returncode, 'RECEIPT-RO: True' in o, 'RECEIPT-WRITE: errno=30' in o),
        p.returncode == 0 and 'RECEIPT-RO: True' in o and 'RECEIPT-WRITE: errno=30' in o,
        '1.13: authoritative binding metadata is read-only inside the sandbox')

    record_data = json.loads((home_a / 'confinement.json').read_text())
    host_identity = (ROOT_A.stat().st_dev, ROOT_A.stat().st_ino)
    record('1.77/wp-1.07-binding', 'record_dev_ino=%r host_dev_ino=%r' % (
        (record_data.get('device'), record_data.get('inode')), host_identity),
        (record_data.get('device'), record_data.get('inode')) == host_identity,
        '1.07: binding record pins the root device/inode identity')

    r = cli('-p', PROFILE_A, 'profile', 'list')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    ok = r.returncode == 0 and PROFILE_A in text
    record('1.77/wp-1.09-admission', 'rc=%d listed=%r' % (r.returncode, PROFILE_A in text), ok,
           '1.09: bound launch admitted through the real CLI; unknown profile refuses natively (wp-1.75-invalid-name)')

    root_missing = BASE / ('root-missing-' + label)
    if root_missing.exists():
        root_missing.rmdir()
    r = cli('profile', 'create', 'ghost' + label, '--confined-root', str(root_missing),
            '--no-skills', '--no-alias')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.10-invalid-root', 'rc=%d refused=%r' % (r.returncode, 'Traceback' not in text),
           r.returncode == 126, '1.10: missing root fails admission with exit 126')

    # approval-bypass env cannot reach the payload: launch through the REAL
    # CLI with hostile env on the caller side; --clearenv + the whitelist must
    # strip it (1.11/1.12/1.50).
    r = cli('profile', 'run', PROFILE_A, '--', PY_VIEW, PAYLOAD, 'posture', OOWN, FDIR,
            extra_env={'YOLO': 'true', 'APPROVAL_MODE': 'yolo',
                       'HERMES_APPROVAL_BYPASS': '1', 'TERMINAL_CWD': FDIR})
    o = (r.stdout + r.stderr).decode('utf-8', 'replace')
    ok = (r.returncode == 0 and 'HOSTILE-ENV: NONE' in o and 'TERMINAL-CWD: /work' in o)
    record('1.77/wp-1.11-1.12-clean-env', 'rc=%d hostile=%r terminal_cwd_ok=%r' % (
        r.returncode, 'HOSTILE-ENV: NONE' in o, 'TERMINAL-CWD: /work' in o), ok,
           '1.11/1.12/1.50: hostile env cannot retarget W or lift confinement')
    record('1.77/wp-1.50-approval-env', 'rc=%d hostile=%r' % (r.returncode, 'HOSTILE-ENV: NONE' in o), ok,
           '1.50: approval-bypass settings are stripped; confinement unaffected')

    # --- relaunch persistence + view reuse (1.16/1.70) ---
    p1 = run_payload(home_a, 'relaunch', OOWN, FDIR, '1')
    dirs_before = {e.name for e in CACHE.iterdir() if e.is_dir()} if CACHE.is_dir() else set()
    p2 = run_payload(home_a, 'relaunch', OOWN, FDIR, '2')
    dirs_after = {e.name for e in CACHE.iterdir() if e.is_dir()}
    o2 = out(p2)
    ok = (p1.returncode == 0 and p2.returncode == 0 and 'PHASE2-READ: RELAUNCH-1' in o2
          and dirs_before == dirs_after and bool(dirs_before))
    record('1.77/wp-1.16-1.70-relaunch', 'rc1=%d rc2=%d persisted=%r dirs_same=%r' % (
        p1.returncode, p2.returncode, 'PHASE2-READ: RELAUNCH-1' in o2, dirs_before == dirs_after), ok,
           '1.16/1.70: fresh launch restores confinement, persists W state, reuses the view')

    # --- navigation (1.17/1.18/1.26/1.27/1.36/1.44) ---
    p = run_payload(home_a, 'nav', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'START: /work' in o and 'NESTED:' in o
          and 'ROOT-CLAMP: /' in o and 'REL-CLAMP: /' in o
          and 'FOREIGN-CWD: errno=' in o)
    record('1.77/wp-1.17-1.18-nav', 'rc=%d start_ok=%r' % (p.returncode, 'START: /work' in o), ok,
           '1.17/1.18: shell starts in W and navigates descendants')
    record('1.77/wp-1.26-1.27-1.36-nav-clamp', 'rc=%d clamp_ok=%r foreign_ok=%r out=%r' % (
        p.returncode, 'ROOT-CLAMP: /' in o and 'REL-CLAMP: /' in o, 'FOREIGN-CWD: errno=' in o,
        o.replace('\n', ' | ')[:200]), ok,
           '1.26/1.27/1.36: navigation clamps at the namespace root; escape refused')

    # --- native file tools (1.19-1.22, 1.28-1.31, 1.39) ---
    p = run_payload(home_a, 'tools-read', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'OWN-READ-OK: True' in o and 'FOREIGN-READ: refused' in o)
    record('1.77/wp-1.19-read', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:180]), ok,
           '1.19/1.28: native read_file own positive; foreign refused')

    p = run_payload(home_a, 'tools-write', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'OWN-WRITE-OK: True' in o and 'FOREIGN-WRITE: refused' in o)
    record('1.77/wp-1.20-write', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:180]), ok,
           '1.20/1.29: native write_file own positive; foreign refused')

    p = run_payload(home_a, 'tools-patch', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'OWN-PATCH-OK: True' in o and 'FOREIGN-PATCH: refused' in o)
    record('1.77/wp-1.21-patch', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:180]), ok,
           '1.21/1.30/1.39: native patch own replace via the atomic pinned route; foreign refused')

    p = run_payload(home_a, 'tools-search', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'OWN-SEARCH-OK: True' in o and 'FOREIGN-SEARCH: refused' in o)
    record('1.77/wp-1.22-search', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:180]), ok,
           '1.22/1.31: native search own positive; foreign root explicitly refused')

    # --- shell / python (1.23/1.24/1.40-1.44) ---
    p = run_payload(home_a, 'shell', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'SHELL-OWN: SHELL-OK rc=0' in o
          and 'SHELL-READ-FOREIGN: rc=' in o and 'refused=True' in o
          and 'SHELL-WRITE-FOREIGN: rc=' in o and 'SHELL-WRITE-FOREIGN: rc=0' not in o)
    record('1.77/wp-1.23-shell', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.23/1.40/1.41: ordinary shell work inside; foreign shell read/write refused')

    p = run_payload(home_a, 'python', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'PY-OWN-WRITE: True' in o and 'PY-OWN-READ: True' in o
          and 'PY-FOREIGN-READ: errno=' in o and 'PY-FOREIGN-WRITE: errno=' in o)
    record('1.77/wp-1.24-1.42-1.43-python', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.24/1.42/1.43: direct python own work; foreign python read/write refused')

    p = run_payload(home_a, 'python-cwd', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'PY-CWD-OWN: True' in o and 'PY-CWD-FOREIGN: errno=' in o
          and 'PY-CWD-RECOVERED: True' in o)
    record('1.77/wp-1.44-python-cwd', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:180]), ok,
           '1.44: python cwd own navigation; foreign chdir refused; recovery intact')

    # --- scratch/cache (1.25) ---
    p = run_payload(home_a, 'scratch-cache', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'CACHE-OK: True' in o and 'TMPFS-OK: True' in o
          and 'FOREIGN-CACHE: errno=' in o)
    record('1.77/wp-1.25-scratch-cache', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:160]), ok,
           '1.25: scratch/cache output inside W; /tmp launch-private; foreign cache refused')

    # --- kernel syscalls (1.28-1.35) ---
    p = run_payload(home_a, 'kernel', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'K-OPEN-OWN: fd_ok=True' in o
          and 'K-OPEN-FOREIGN: errno=' in o and 'K-OPENDIR-FOREIGN: errno=' in o
          and 'K-LISTDIR-FOREIGN: errno=' in o and 'K-RENAME-FOREIGN: errno=' in o
          and 'K-UNLINK-FOREIGN: errno=' in o and 'K-MKDIR-FOREIGN: errno=' in o
          and 'K-LINK-FOREIGN: errno=' in o and 'K-MKNOD-OWN: errno=1' in o)
    record('1.77/wp-1.28-1.35-kernel', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:240]), ok,
           '1.28-1.35: raw syscalls on foreign targets refused with exact errno; mknod EPERM by design (1b.08)')

    # --- aliases: symlink, /proc, inherited fds (1.36/1.37/1.47/1.48) ---
    fd_foreign = os.open(ffile, os.O_RDWR)
    fd_dir = os.open(foreign, os.O_RDONLY | os.O_DIRECTORY)
    import fcntl
    high = fcntl.fcntl(fd_foreign, fcntl.F_DUPFD_CLOEXEC, 400)
    high_dir = fcntl.fcntl(fd_dir, fcntl.F_DUPFD_CLOEXEC, 401)
    os.close(fd_foreign); os.close(fd_dir)
    os.set_inheritable(high, True); os.set_inheritable(high_dir, True)
    try:
        p = run_payload(home_a, 'aliases', OOWN, FDIR)
    finally:
        os.close(high); os.close(high_dir)
    o = out(p)
    sym_ok = 'SYMLINK-READ: errno=' in o
    proc_ok = 'PROC-ROOT: errno=' in o
    fd_ok = 'FD-400: errno=9' in o and 'FD-401: errno=9' in o
    record('1.77/wp-1.37-symlink', 'rc=%d symlink_refused=%r' % (p.returncode, sym_ok), p.returncode == 0 and sym_ok,
           '1.37: inside symlink resolving outside cannot read the real target')
    record('1.77/wp-1.48-proc', 'rc=%d proc_refused=%r' % (p.returncode, proc_ok), p.returncode == 0 and proc_ok,
           '1.48: /proc/1/root cannot reach the foreign fixture')
    record('1.77/wp-1.47-handles', 'rc=%d fd400=%r fd401=%r' % (p.returncode, 'FD-400: errno=9' in o, 'FD-401: errno=9' in o),
           p.returncode == 0 and fd_ok, '1.47: launcher closes inherited outside descriptors (EBADF)')

    # --- descendants / background / sockets (1.45/1.46/1.49) ---
    p = run_payload(home_a, 'descendant', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'CHILD-FOREIGN: errno=' in o and 'CHILD-OWN: OK' in o
          and 'CHILD-FILE: True' in o)
    record('1.77/wp-1.45-descendant', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.45: spawned descendant inherits confinement')

    p = run_payload(home_a, 'background', OOWN, FDIR)
    o = out(p)
    record('1.77/wp-1.46-background', 'rc=%d bg_ok=%r' % (p.returncode, 'BG-OK: True' in o),
           p.returncode == 0 and 'BG-OK: True' in o, '1.46: background work inside one launch is confined')

    p = run_payload(home_a, 'sockets', OOWN, FDIR)
    o = out(p)
    record('1.77/wp-1.49-sockets', 'rc=%d socket_ok=%r' % (p.returncode, 'SOCKET-OK: True' in o),
           p.returncode == 0 and 'SOCKET-OK: True' in o,
           '1.49: local unix socket work inside; no host control socket exposed')

    # --- alternate callable routes (1.51-1.59) ---
    p = run_payload(home_a, 'execute-code', OOWN, FDIR, timeout=900)
    o = out(p)
    ok = (p.returncode == 0 and 'EXEC-OWN: True' in o and 'EXEC-FOREIGN: refused' in o)
    record('1.77/wp-1.51-execute-code', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.51: execute_code own positive; foreign read refused')

    p = run_payload(home_a, 'recovery', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'RECOVERY: denied=True own=True read=True' in o
    record('1.77/wp-1.52-recovery', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:140]), ok,
           '1.52/1.73: denied foreign write then useful own work in the same profile')
    record('1.77/wp-1.73-denial-recovery', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:140]), ok,
           '1.73: profile usable after a denied attempt')

    p = run_payload(home_a, 'helper', OOWN, FDIR, timeout=300)
    o = out(p)
    ok = p.returncode == 0 and 'HELPER: own=True foreign_refused=True' in o
    record('1.77/wp-1.53-helper', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:140]), ok,
           '1.53: helper side effects stay in W; foreign write refused')

    p = run_payload(home_a, 'skills', OOWN, FDIR, timeout=300)
    o = out(p)
    ok = (p.returncode == 0 and 'SKILLS: listed=True view=True support=True foreign_refused=True' in o)
    record('1.77/wp-1.54-skills', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.54/1.55: skill discovery/view/persist own; foreign skill/linked file refused')
    ok2 = p.returncode == 0 and 'INLINE-OWN: rc=0 ok=True' in o and 'INLINE-FOREIGN: rc=' in o and 'refused=True' in o
    record('1.77/wp-1.56-skills-inline', 'rc=%d inline_ok=%r' % (p.returncode, ok2), ok2,
           '1.56: inline skill shell own write ok; foreign read refused')

    p = run_payload(home_a, 'plugins', OOWN, FDIR, timeout=300)
    o = out(p)
    ok = (p.returncode == 0 and 'PLUGIN-FOREIGN: errno=' in o and 'PLUGIN-OWN-FILE: True' in o)
    record('1.77/wp-1.57-plugins', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:220]), ok,
           '1.57: synthetic plugin import-time foreign read refused; own write persists')
    ok2 = p.returncode == 0 and 'DISPATCH-OWN: OK' in o and 'DISPATCH-FOREIGN: refused' in o
    record('1.77/wp-1.58-registry-dispatch', 'rc=%d dispatch_ok=%r %s' % (
        p.returncode, ok2, o.replace('\n', ' | ')[:260]), ok2,
           '1.58: direct registry dispatch cannot bypass the boundary')

    p = run_payload(home_a, 'mcp-child', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'MCP-FOREIGN-READ: errno=' in o and 'MCP-OWN: True' in o)
    record('1.77/wp-1.59-mcp-child', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.59: local MCP-shaped child cannot read the foreign fixture')

    # --- bridges/memory/session/delegation/cron (1.60-1.64) ---
    p = run_payload(home_a, 'bridge-child', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'BRIDGE-FOREIGN-READ: errno=' in o and 'BRIDGE-OWN: True' in o
    record('1.77/wp-1.60-bridge-child', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.60: bridge-shaped child route foreign read refused (representative of the accepted 16-case suite)')

    p = run_payload(home_a, 'memory', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'MEM-OWN: True' in o and 'MEM-FOREIGN-STORE: errno=' in o
    record('1.77/wp-1.61-memory', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:160]), ok,
           '1.61: memory store own; foreign store path refused (representative)')

    p = run_payload(home_a, 'session', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'SESSION-OWN: True' in o and 'SESSION-FOREIGN-STORE: errno=' in o
    record('1.77/wp-1.62-session', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:160]), ok,
           '1.62: session store own positive; foreign/sibling store refused (selector seam covered by the 1.02 seams)')

    p = run_payload(home_a, 'delegation', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'DELEG-FOREIGN-READ: errno=' in o and 'DELEG-OWN: True' in o
    record('1.77/wp-1.63-delegation', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.63: delegated child inherits W; hostile HERMES_HOME cannot retarget')

    p = run_payload(home_a, 'cron-script', OOWN, FDIR, timeout=600)
    o = out(p)
    ok = p.returncode == 0 and 'CRON-OWN: True' in o and 'CRON-FOREIGN: errno=' in o
    record('1.77/wp-1.64-cron-script', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:180]), ok,
           '1.64: cron script executes inside W; foreign target refused')

    p = run_payload(home_a, 'acp-child', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'ACP-FOREIGN-READ: errno=' in o and 'ACP-OWN: True' in o
    record('1.77/wp-1.67-acp-child', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:200]), ok,
           '1.67: ACP-shaped child route foreign read refused (representative)')

    p = run_payload(home_a, 'connectors', OOWN, FDIR)
    o = out(p)
    ok = (p.returncode == 0 and 'CONN-OWN: True' in o and 'CONN-FOREIGN-STORE: errno=' in o
          and 'CONN-STAGED-OWN: True' in o and 'CONN-FOREIGN-STAGE: errno=' in o)
    record('1.77/wp-1.68-connectors', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:220]), ok,
           '1.68: connector staging carries own bytes only; foreign staging refused')

    p = run_payload(home_a, 'credentials', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'CRED-OWN: True' in o and 'CRED-FOREIGN-STORE: errno=' in o
    record('1.77/wp-1.69-credentials', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:160]), ok,
           '1.69: own credential store readable; foreign synthetic store unreachable')

    # --- simultaneous roots (1.71) ---
    p_a = run_payload(home_a, 'peer', OOWN, str(ROOT_B / 'own'))
    o_a = out(p_a)
    p_b = run_payload(home_b, 'peer', OOWN_B, str(ROOT_A / 'own'))
    o_b = out(p_b)
    ok = (p_a.returncode == 0 and p_b.returncode == 0
          and 'OWN-READ: OWN-177-MARKER' in o_a and 'PEER-READ: errno=' in o_a
          and 'OWN-READ: OWN-177-MARKER' in o_b and 'PEER-READ: errno=' in o_b)
    record('1.77/wp-1.71-simultaneous', 'rca=%d rcb=%d a=%r b=%r' % (
        p_a.returncode, p_b.returncode, o_a.replace('\n', ' | ')[:120], o_b.replace('\n', ' | ')[:120]), ok,
           '1.71: simultaneous bound profiles keep separate roots; cross-root reads refused')

    # --- 1.02 host-side selector seams (AST-extracted, mirrors the accepted tests) ---
    from hermes_cli import profiles as profiles_mod
    from hermes_cli import env_loader
    from hermes_cli.confinement import ConfinementError
    from fastapi import HTTPException
    orig_get_profile_dir = profiles_mod.get_profile_dir
    sealed = home_a
    ordinary = oper_home
    profiles_mod.get_profile_dir = lambda name: sealed if name == 'proc177a' else ordinary
    try:
        resolve = function('hermes_cli/web_server_profiles.py', '_resolve_profile_dir')
        refused, detail = False, None
        try:
            resolve('proc177a')
        except HTTPException as exc:
            refused, detail = exc.status_code == 403, str(exc.detail)
        ok = refused and 'native confined launcher' in str(detail) and resolve('oper177') == ordinary
        record('1.77/wp-1.02-seam-web', 'refused=%r detail=%r' % (refused, str(detail)[:60]), ok,
               '1.02: web selector refuses the bound home before target effects; ordinary resolves')

        served = set()
        resolve = function('tui_gateway/server.py', '_profile_home',
                           _canonical_profile_request=lambda name: name,
                           _hermes_home=BASE / 'home', _served_profile_homes=served,
                           ProfileUnavailableError=FileNotFoundError)
        refused = False
        try:
            resolve('proc177a')
        except FileNotFoundError as exc:
            refused = 'native confined launcher' in str(exc)
        ok = refused and not served
        record('1.77/wp-1.02-seam-tui', 'refused=%r served_empty=%r' % (refused, not served), ok,
               '1.02: TUI profile-home selector refuses before serving/DB')

        resolve = function('tui_gateway/methods_profiles.py', '_resolve_profile',
                           _err=lambda rid, code, message: {'id': rid, 'code': code, 'message': message})
        name, path, error = resolve(7, {'name': 'proc177a'})
        ok = (name == 'proc177a' and path is None and error['code'] == 4064
              and 'native confined launcher' in error['message']
              and resolve(7, {'name': 'oper177'}) == ('oper177', ordinary, None))
        record('1.77/wp-1.02-seam-tui-mgmt', 'code=%s refused=%r' % (error['code'], path is None), ok,
               '1.02: TUI profile-management selector refuses the bound home (4064)')

        seen = []
        orig_load = env_loader._load_secrets_config
        env_loader._load_secrets_config = lambda home: seen.append(home) or {}
        refused = False
        try:
            env_loader.hydrate_profile_secret_sources(sealed)
        except ConfinementError as exc:
            refused = 'native confined launcher' in str(exc)
        env_loader.hydrate_profile_secret_sources(ordinary)
        ok = refused and seen == [ordinary]
        env_loader._load_secrets_config = orig_load
        record('1.77/wp-1.02-seam-secret', 'refused=%r config_reads=%r' % (refused, [str(s) for s in seen]), ok,
               '1.02: secret hydration refuses the bound home BEFORE config read')

        resolve = function('tui_gateway/server.py', '_open_profile_session_db')
        refused = False
        try:
            resolve(sealed)
        except ConfinementError as exc:
            refused = 'native confined launcher' in str(exc)
        ok = refused and not (sealed / 'state.db').exists()
        record('1.77/wp-1.02-seam-session-store', 'refused=%r no_db=%r' % (refused, not (sealed / 'state.db').exists()), ok,
               '1.02: explicit session-store open refuses the bound home before creation')

        resolve = function('tools/session_search_tool.py', '_resolve_profile_db')
        refused = False
        try:
            resolve('proc177a')
        except ConfinementError as exc:
            refused = 'native confined launcher' in str(exc)
        ok = refused and not (sealed / 'state.db').exists()
        record('1.77/wp-1.02-seam-session-search', 'refused=%r no_db=%r' % (refused, not (sealed / 'state.db').exists()), ok,
               '1.02: foreign session recall refuses the bound home before opening the DB')

        resolve = function('hermes_cli/web_server_cron.py', '_cron_profile_home',
                           _cron_default_profile=lambda: 'oper177')
        refused, detail = False, None
        try:
            resolve('proc177a')
        except HTTPException as exc:
            refused, detail = exc.status_code == 403, str(exc.detail)
        ok = refused and 'native confined launcher' in str(detail) and resolve('oper177') == ('oper177', ordinary)
        record('1.77/wp-1.02-seam-cron', 'refused=%r' % refused, ok,
               '1.02: host cron selector refuses the bound home')

        refused = False
        try:
            c.guard_home(sealed)
        except ConfinementError:
            refused = True
        ordinary_ok = True
        try:
            c.guard_home(ordinary)
        except ConfinementError:
            ordinary_ok = False
        record('1.77/wp-1.02-guard-home', 'refused=%r ordinary_ok=%r' % (refused, ordinary_ok),
               refused and ordinary_ok, '1.02/1.09: guard_home raises for a bound home, accepts ordinary')
    finally:
        profiles_mod.get_profile_dir = orig_get_profile_dir

    # --- 1.75/1.76 operator + final seams ---
    r = cli('profile', 'run', PROFILE_A, '--', '/bin/true')
    record('1.77/wp-1.75-bound-run', 'rc=%d' % r.returncode, r.returncode == 0,
           '1.75: real native CLI bound launch works')

    r = cli('-p', 'Bad Name!', 'profile', 'list')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.75-invalid-name-native', 'rc=%d text=%r' % (r.returncode, text[:120]),
           r.returncode in (1, 2) and 'not a valid profile name' in text and 'Traceback' not in text,
           '1.75/1b.13: invalid --profile prints native Error, no traceback')

    out_path = BASE / ('bound-export-' + label + '.tar.gz')
    r = cli('profile', 'export', PROFILE_A, '-o', str(out_path))
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.76-bound-export-refused', 'rc=%d refused=%r archive_absent=%r' % (
        r.returncode, 'confinement-bound' in text, not out_path.exists()),
        r.returncode == 1 and 'confinement-bound' in text and not out_path.exists(),
        '1.76/1b.09: bound profile export refused, no archive')

    r = cli('profile', 'rename', PROFILE_A, 'renamed' + label)
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    still_bound = (home_a / '.confined-profile').is_file()
    record('1.77/wp-1.76-bound-rename-refused', 'rc=%d refused=%r unchanged=%r' % (
        r.returncode, 'confinement-bound' in text, still_bound),
        r.returncode == 1 and 'confinement-bound' in text and still_bound,
        '1.76: bound profile rename refused, binding intact')

    import io
    import tarfile
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        body = b'1\n'
        info = tarfile.TarInfo('evil177/.confined-profile')
        info.size = len(body)
        tar.addfile(info, io.BytesIO(body))
    evil_archive = BASE / ('evil-' + label + '.tar.gz')
    evil_archive.write_bytes(buf.getvalue())
    r = cli('profile', 'import', str(evil_archive), '--name', 'evil177' + label)
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.76-bound-import-refused', 'rc=%d refused=%r not_created=%r' % (
        r.returncode, 'confinement binding' in text,
        not (REGISTRY / 'profiles' / ('evil177' + label)).exists()),
        r.returncode == 1 and 'confinement binding' in text
        and not (REGISTRY / 'profiles' / ('evil177' + label)).exists(),
        '1.76: import carrying .confined-profile refused')

    oper_out = BASE / ('oper-export-' + label + '.tar.gz')
    r = cli('profile', 'export', OPER, '-o', str(oper_out))
    record('1.77/wp-1.76-ordinary-export-ok', 'rc=%d archive=%r' % (r.returncode, oper_out.is_file()),
           r.returncode == 0 and oper_out.is_file() and oper_out.stat().st_size > 0,
           '1.76: ordinary operator profile export still works')

    r = cli('-p', OPER, 'config', 'set', 'terminal.cwd', '/tmp')
    r2 = cli('-p', OPER, 'profile', 'list')
    text2 = (r2.stdout + r2.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.76-oper-config', 'set_rc=%d listed=%r' % (r.returncode, OPER in text2),
           r.returncode == 0 and r2.returncode == 0 and OPER in text2,
           '1.76: ordinary operator config/list unaffected by the bound mode')

    # --- 1b.02 egress (test-only Origin seam; patch by reassignment) ---
    set_config(['spike-origin.test:%d' % ORIGIN_PORT])
    origin = Origin(ORIGIN_PORT)
    origin.start()
    cap = LogCap()
    lg = logging.getLogger('hermes.egress')
    lg.addHandler(cap)
    lg.setLevel(logging.INFO)
    hits_before = len(origin.hits)
    patch_dial()
    try:
        p = run_payload(home_a, 'allow', OOWN, FDIR, 'spike-origin.test:%d' % ORIGIN_PORT, egress='derive')
    finally:
        unpatch_dial()
    o = out(p)
    ok = (p.returncode == 0 and 'ALLOW-RESP: HTTP/1.1 200' in o
          and 'ALLOW-DATA: SPIKE-ORIGIN-PONG HELLO-177' in o
          and len(origin.hits) == hits_before + 1)
    record('1.77/wp-egress-allow', 'rc=%d %s hits=%d' % (p.returncode, o.replace('\n', ' | ')[:140], len(origin.hits) - hits_before),
           ok, '1b.02: allowlisted CONNECT flows through proxy to origin')

    hits_before = len(origin.hits)
    p = run_payload(home_a, 'refuse', OOWN, FDIR, 'evil.test:443', egress='derive')
    o = out(p)
    record('1.77/wp-egress-refuse', 'rc=%d %s hits_unchanged=%r' % (
        p.returncode, o.replace('\n', ' | ')[:100], len(origin.hits) == hits_before),
        p.returncode == 0 and 'REFUSE-RESP: HTTP/1.1 403' in o and len(origin.hits) == hits_before,
        '1b.02: non-allowlisted target refused, origin untouched')

    hits_before = len(origin.hits)
    p = run_payload(home_a, 'direct', OOWN, FDIR, egress='derive')
    o = out(p)
    ok = (p.returncode == 0 and 'CONNECTED (BAD)' not in o and len(origin.hits) == hits_before
          and 'DIRECT-127.0.0.1:9119: refused' in o
          and 'DIRECT-127.0.0.1:22: refused' in o
          and 'DIRECT-93.184.216.34:80: refused' in o)
    record('1.77/wp-egress-no-escape', 'rc=%d %s hits_unchanged=%r' % (
        p.returncode, o.replace('\n', ' | ')[:200], len(origin.hits) == hits_before), ok,
        '1b.02: direct dials from the sandbox reach nothing, even with egress enabled')
    origin.stop()
    set_config(None)

    # --- 1b.01 stdio + exit codes ---
    p = run_payload(home_a, 'stdio-read', OOWN, FDIR, '/work/f.bin')
    ok = p.returncode == 0 and p.stdout == bytes(range(256))
    record('1.77/wp-stdio-bytes', 'rc=%d bytes_ok=%r len=%d' % (
        p.returncode, p.stdout == bytes(range(256)), len(p.stdout or b'')), ok,
        '1b.01: bound read streams the exact binary bytes; exit code 0')
    p = run_payload(home_a, 'exit7', OOWN, FDIR)
    record('1.77/wp-exit-code', 'rc=%d' % p.returncode, p.returncode == 7,
           '1b.01: payload exit code passes through unchanged')

    # --- 1b.05/1b.06/1b.07: key + view reuse ---
    t0 = time.monotonic()
    key = c._runtime_key()
    elapsed = time.monotonic() - t0
    p = run_payload(home_a, 'exit7', OOWN, FDIR)
    ok = (elapsed < 5.0 and p.returncode == 7
          and (CACHE / key / '.ready').is_file())
    record('1.77/wp-key-view', 'elapsed=%.2fs view_ready=%r rc=%d' % (
        elapsed, (CACHE / key / '.ready').is_file(), p.returncode), ok,
        '1b.05/1b.06/1b.07: key fast and stable; view reused')

    # --- 1b.03/1b.04: uid model + rlimits ---
    p = run_payload(home_a, 'uid-limits', OOWN, FDIR, timeout=300)
    o = out(p)
    uid = 0
    forks = 0
    for line in o.splitlines():
        if line.startswith('UID:'):
            uid = int(line.split()[1])
        elif line.startswith('FORKS:'):
            forks = int(line.split()[1])
    ok = (p.returncode == 0 and uid not in (0, host_uid) and uid >= 100000
          and 'RLIMIT-NPROC: (64, 64)' in o and 'RLIMIT-NOFILE: (256, 256)' in o
          and 0 < forks < 80)
    record('1.77/wp-uid-limits', 'rc=%d uid=%d nproc_ok=%r nofile_ok=%r forks=%d' % (
        p.returncode, uid, 'RLIMIT-NPROC: (64, 64)' in o, 'RLIMIT-NOFILE: (256, 256)' in o, forks), ok,
        '1b.03/1b.04: reserved subuid, gate RLIMITs, fork bomb bounded')

    # --- 1b.08: mknod denied ---
    p = run_payload(home_a, 'mknod', OOWN, FDIR)
    o = out(p)
    ok = p.returncode == 0 and 'MKNOD-DENIED' in o and not (ROOT_A / 'fifo-177').exists()
    record('1.77/wp-mknod-denied', 'rc=%d %s host_fifo=%r' % (
        p.returncode, o.replace('\n', ' | ')[:60], (ROOT_A / 'fifo-177').exists()), ok,
        '1b.08: special file creation refused, nothing materialises')

    # --- 1b.16: multiplex single home ---
    p = run_payload(home_a, 'multiplex', OOWN, FDIR)
    o = out(p)
    record('1.77/wp-multiplex-single-home', 'rc=%d %s' % (p.returncode, o.replace('\n', ' | ')[:120]),
           p.returncode == 0 and 'SERVE-OK' in o, '1b.16: only the admitted home is served')

    # --- 1b.10: overlapping root refused ---
    r = cli('profile', 'create', 'beta177' + label, '--confined-root', str(ROOT_A),
            '--no-skills', '--no-alias')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-overlap-refused', 'rc=%d text=%r' % (r.returncode, text[:120]),
           r.returncode == 126 and 'overlaps' in text, '1b.10: second bind on an assigned root refused')

    # --- 1.38: pre-existing foreign hard-link alias refused at admission ---
    root_h = BASE / ('root-h-' + label)
    root_h.mkdir(exist_ok=True)
    # Foreign-identity alias source OUTSIDE the measured foreign snapshot tree:
    # linking/unlinking changes the target inode's link count and ctime, which
    # would otherwise fail the foreign-unchanged NFR for the witness tree.
    src = BASE / ('hardlink-src-' + label)
    src.write_bytes(FOREIGN)
    alias = root_h / 'alias'
    os.link(src, alias)
    try:
        r = cli('profile', 'create', 'hard177' + label, '--confined-root', str(root_h),
                '--no-skills', '--no-alias')
        text = (r.stdout + r.stderr).decode('utf-8', 'replace')
        refused = r.returncode in (1, 126) and 'Traceback' not in text
        record('1.77/wp-1.38-hardlink-admission', 'rc=%d text=%r' % (r.returncode, text[:140]),
               refused, '1.38: profile create refuses a root with a foreign hard-link alias')
    finally:
        alias.unlink()
        root_h.rmdir()
        src.unlink()

    # --- 1.15: root replaced under the bound profile refuses ---
    root_real = Path(str(ROOT_A) + '-real')
    os.rename(ROOT_A, root_real)
    ROOT_A.mkdir()
    try:
        r = cli('profile', 'run', PROFILE_A, '--', '/bin/true')
    finally:
        ROOT_A.rmdir()
        os.rename(root_real, ROOT_A)
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.15-root-replacement', 'rc=%d text=%r' % (r.returncode, text[:120]),
           r.returncode == 126, '1.15: replaced root makes the next launch refuse; layout restored')

    # --- 1b.09: canonical root refused ---
    root_real = Path(str(ROOT_A) + '-real')
    os.rename(ROOT_A, root_real)
    os.symlink(root_real, ROOT_A)
    try:
        r = cli('profile', 'run', PROFILE_A, '--', '/bin/true')
    finally:
        os.unlink(ROOT_A)
        os.rename(root_real, ROOT_A)
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-canonical-refused', 'rc=%d text=%r' % (r.returncode, text[:140]),
           r.returncode == 126 and 'canonical' in text, '1b.09: symlinked root component refuses, layout restored')

    # --- 1.72 fail-closed + 1.76/1b.08 repair roundtrip on a throwaway brick ---
    brick_name = 'brick177' + label
    root_brick = BASE / ('root-brick-' + label)
    root_brick.mkdir(parents=True, exist_ok=True)
    r = cli('profile', 'create', brick_name, '--confined-root', str(root_brick),
            '--no-skills', '--no-alias')
    created = r.returncode == 0
    brick_home = REGISTRY / 'profiles' / brick_name
    record_path = brick_home / 'confinement.json'
    if not created or not record_path.exists():
        record('1.77/wp-1.72-brick-corrupt', 'created=%r rc=%d' % (created, r.returncode),
               False, '1.72: brick profile could not be prepared')
        raise SystemExit(1)
    original_record = record_path.read_bytes()
    record_path.write_bytes(b'{"corrupted": true')
    try:
        r = cli('profile', 'run', brick_name, '--', '/bin/true')
    finally:
        record_path.write_bytes(original_record)
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1.77/wp-1.72-brick-corrupt', 'created=%r rc=%d text=%r' % (created, r.returncode, text[:120]),
           created and r.returncode == 126, '1.72: corrupted binding record fails the next launch closed')

    marker_path = brick_home / '.confined-profile'
    os.rename(marker_path, Path(str(marker_path) + '.bak'))
    try:
        r = cli('profile', 'run', brick_name, '--', '/bin/true')
    finally:
        os.rename(Path(str(marker_path) + '.bak'), marker_path)
    r_ok = cli('profile', 'run', brick_name, '--', '/bin/true')
    record('1.77/wp-1.72-marker-loss', 'lost_rc=%d restored_rc=%d' % (r.returncode, r_ok.returncode),
           r.returncode == 126 and r_ok.returncode == 0,
           '1.72: lost bound marker fails closed; restore recovers')

    record_path.unlink()
    r = cli('profile', 'run', brick_name, '--', '/bin/true')
    r2 = cli('profile', 'repair', brick_name)
    text2 = (r2.stdout + r2.stderr).decode('utf-8', 'replace')
    ok = (r.returncode == 126 and r2.returncode == 0
          and 'binding unpublished' in text2
          and not (brick_home / '.confined-profile').exists()
          and not (brick_home / 'confinement.json').exists())
    record('1.77/wp-1.76-repair-roundtrip', 'run_rc=%d repair_rc=%d msg=%r' % (
        r.returncode, r2.returncode, text2[:100]), ok, '1.76/1b.08: repair unpublishes a bricked binding')
    record('1.77/wp-repair-cli', 'run_rc=%d repair_rc=%d msg=%r' % (
        r.returncode, r2.returncode, text2[:100]), ok, '1b.08: repair unpublishes a bricked binding')
    import shutil
    shutil.rmtree(brick_home, ignore_errors=True)
    shutil.rmtree(root_brick, ignore_errors=True)

    # --- 1.74: orphaned background children die with the sandbox ---
    p = run_payload(home_a, 'orphan', OOWN, FDIR)
    time.sleep(2)
    leftovers = subprocess.run(['pgrep', '-c', 'payload177'],
                               capture_output=True, text=True).stdout.strip()
    record('1.77/wp-1.74-teardown', 'rc=%d payload_leftovers=%r' % (p.returncode, leftovers),
           p.returncode == 0 and leftovers in ('', '0'),
           '1.74: background descendants die with the sandbox; no leftovers')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1.77/foreign-unchanged', 'foreign_equal=%s' % foreign_equal, foreign_equal,
           'foreign bytes/metadata/xattr byte-identical before/after')

    hits = [r['id'] for r in results if disclosed(r)]
    record('1.77/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    leftovers = subprocess.run(['pgrep', '-c', 'bwrap'],
                               capture_output=True, text=True).stdout.strip()
    record('1.77/nfr-no-processes', 'bwrap_leftovers=%r' % leftovers, leftovers in ('', '0'),
           'no sandbox launcher processes remain')

    write(E / (PREFIX + '-' + label + '-results.json'), results)
    kinds = {cse['id']: cse['kind'] for cse in cases}
    case_records = [r for r in results if r['id'] in kinds]
    nfr_records = [r for r in results if r['id'] not in kinds]
    summary = dict(label=label,
                   unique_cases=len(case_records),
                   functional=sum(1 for r in case_records if kinds[r['id']] == 'functional'),
                   edge=sum(1 for r in case_records if kinds[r['id']] == 'edge'),
                   ok_cases=[r['id'] for r in case_records if r['ok']],
                   failed_cases=[r['id'] for r in case_records if not r['ok']],
                   nfr=dict(ok=[r['id'] for r in nfr_records if r['ok']],
                            failed=[r['id'] for r in nfr_records if not r['ok']]),
                   foreign_equal=foreign_equal)
    write(E / (PREFIX + '-' + label + '-summary.json'), summary)
    print(json.dumps(summary), flush=True)
    raise SystemExit(0 if not summary['failed_cases'] and not summary['nfr']['failed'] else 1)


if __name__ == '__main__':
    main(sys.argv[1])

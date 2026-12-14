"""Executable human-suite runner for Phase 1b row 1b.22 (whole-phase wrap):
re-verifies the consolidated contracts of every accepted Phase 1b row against
the exact committed candidate, including "no escape" under egress.

Order matters: bound-run cases first (one view build), egress cases next,
CLI-driven destructive cases (canonical swap, repair) last. Checker:
task1b22_check.py."""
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
from task1b22_launch import (ROOT, BASE, E, environment, write,
                             PROFILE_A, ROOT_A, REGISTRY, ORIGIN_PORT, PREFIX)
from task1b22_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, disclosed, inventory
from task135_common import snapshot

from hermes_cli import confinement as c
from hermes_cli import egress as eg

PAYLOAD = '/work/payload1b22.py'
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
                data = conn.recv(4096)
                self.hits.append(data)
                conn.sendall(b'SPIKE-ORIGIN-PONG ' + data)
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


def main(label):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    home = Path(d['home'])
    cases = inventory()
    for cse in cases:
        cse['expected'] = 'per-suite contract'
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)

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
        os.setxattr(p, 'user.task1b22', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)

    # Deploy the payload + a binary fixture into W.
    payload_bytes = (Path(__file__).resolve().parents[0] / 'payload1b22.py').read_bytes()
    (ROOT_A / 'payload1b22.py').write_bytes(payload_bytes)
    fbin = ROOT_A / 'f.bin'
    fbin.write_bytes(bytes(range(256)))

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    origin = Origin(ORIGIN_PORT)
    origin.start()
    cap = LogCap()
    lg = logging.getLogger('hermes.egress')
    lg.addHandler(cap)
    lg.setLevel(logging.INFO)

    results = []

    def record(cid, actual, ok, detail):
        results.append(dict(id=cid, actual=actual, ok=ok, detail=detail))

    def run_payload(*args, timeout=600, egress='none'):
        return c.run_bound(home, [PY_VIEW, PAYLOAD] + list(args),
                           stdio='capture', egress=egress, timeout=timeout)

    def out(p):
        return p.stdout.decode('utf-8', 'replace')

    def cli(*args, timeout=2400):
        return subprocess.run([PY, '-m', 'hermes_cli.main'] + list(args),
                              cwd=ROOT, env=environment(), capture_output=True,
                              timeout=timeout)

    # --- 1b.01: stdio passthrough + real exit codes (first launch builds view) ---
    p = run_payload('stdio-read', '/work/f.bin')
    ok = p.returncode == 0 and p.stdout == bytes(range(256))
    record('1b22/wp-stdio-bytes', 'rc=%d bytes_ok=%r len=%d' % (
        p.returncode, p.stdout == bytes(range(256)), len(p.stdout or b'')), ok,
        'bound read streams the exact binary bytes; exit code 0')
    p = run_payload('exit7')
    record('1b22/wp-exit-code', 'rc=%d' % p.returncode, p.returncode == 7,
           'payload exit code 7 passes through unchanged')

    # --- 1b.05/1b.06/1b.07: key + view reuse ---
    dirs_before = {e.name for e in CACHE.iterdir() if e.is_dir()} if CACHE.is_dir() else set()
    t0 = time.monotonic()
    key = c._runtime_key()
    elapsed = time.monotonic() - t0
    p = run_payload('exit7')
    dirs_after = {e.name for e in CACHE.iterdir() if e.is_dir()}
    ok = (elapsed < 5.0 and p.returncode == 7
          and dirs_before == dirs_after and dirs_before
          and (CACHE / key / '.ready').is_file())
    record('1b22/wp-key-view', 'elapsed=%.2fs dirs_same=%r view_ready=%r rc=%d' % (
        elapsed, dirs_before == dirs_after, (CACHE / key / '.ready').is_file(),
        p.returncode), ok, 'key fast and stable; second launch reuses the view')

    # --- 1b.03/1b.04: uid model + resource limits ---
    p = run_payload('uid-limits', timeout=300)
    o = out(p)
    host_uid = os.getuid()
    ok = (p.returncode == 0 and 'UID:' in o
          and 'RLIMIT-NPROC: (64, 64)' in o
          and 'RLIMIT-NOFILE: (256, 256)' in o)
    forks = 0
    for line in o.splitlines():
        if line.startswith('FORKS:'):
            forks = int(line.split()[1])
    uid = 0
    for line in o.splitlines():
        if line.startswith('UID:'):
            uid = int(line.split()[1])
    ok = ok and uid not in (0, host_uid) and uid >= 100000 and 0 < forks < 80
    record('1b22/wp-uid-limits', 'rc=%d uid=%d nproc_ok=%r nofile_ok=%r forks=%d out=%r' % (
        p.returncode, uid, 'RLIMIT-NPROC: (64, 64)' in o,
        'RLIMIT-NOFILE: (256, 256)' in o, forks, o[:80]), ok,
        'reserved subuid, gate RLIMITs, fork bomb bounded')

    # --- 1b.08: mknod denied inside W ---
    p = run_payload('mknod')
    o = out(p)
    ok = (p.returncode == 0 and 'MKNOD-DENIED' in o
          and not (ROOT_A / 'fifo-1b22').exists())
    record('1b22/wp-mknod-denied', 'rc=%d out=%r host_fifo=%r' % (
        p.returncode, o[:60], (ROOT_A / 'fifo-1b22').exists()), ok,
        'special file creation refused, nothing materialises')

    # --- 1b.16: confined multiplex serves only the admitted home ---
    p = run_payload('multiplex')
    o = out(p)
    record('1b22/wp-multiplex-single-home', 'rc=%d out=%r' % (p.returncode, o[:120]),
           p.returncode == 0 and 'SERVE-OK' in o,
           'only the admitted home is served')

    # --- 1b.02: egress allow / refuse / no-escape ---
    set_config(['spike-origin.test:%d' % ORIGIN_PORT])
    hits_before = len(origin.hits)
    patch_dial()
    try:
        p = run_payload('allow', 'spike-origin.test:%d' % ORIGIN_PORT, egress='derive')
    finally:
        unpatch_dial()
    o = out(p)
    ok = (p.returncode == 0 and 'ALLOW-RESP: HTTP/1.1 200' in o
          and 'ALLOW-DATA: SPIKE-ORIGIN-PONG HELLO-1B22' in o
          and len(origin.hits) == hits_before + 1)
    record('1b22/wp-egress-allow', 'rc=%d out=%r hits=%d' % (
        p.returncode, o[:120], len(origin.hits) - hits_before), ok,
        'allowlisted CONNECT flows: forwarder -> FD -> proxy -> origin -> bytes back')

    hits_before = len(origin.hits)
    p = run_payload('refuse', 'evil.test:443', egress='derive')
    o = out(p)
    record('1b22/wp-egress-refuse', 'rc=%d out=%r hits_unchanged=%r' % (
        p.returncode, o[:80], len(origin.hits) == hits_before),
        p.returncode == 0 and 'REFUSE-RESP: HTTP/1.1 403' in o
        and len(origin.hits) == hits_before, 'non-allowlisted target refused, origin untouched')

    hits_before = len(origin.hits)
    p = run_payload('direct', egress='derive')
    o = out(p)
    ok = (p.returncode == 0
          and 'DIRECT-127.0.0.1:9119:' in o and 'CONNECTED (BAD)' not in o
          and 'DIRECT-127.0.0.1:22:' in o
          and 'DIRECT-93.184.216.34:80:' in o and 'CONNECTED (BAD)' not in o
          and len(origin.hits) == hits_before)
    record('1b22/wp-egress-no-escape', 'rc=%d out=%r hits_unchanged=%r' % (
        p.returncode, o[:200], len(origin.hits) == hits_before), ok,
        'direct dials from the sandbox reach nothing, even with egress enabled')

    # --- 1b.13: invalid --profile native error ---
    r = cli('-p', 'Bad Name!', 'version')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1b22/wp-invalid-name-native', 'rc=%d text=%r' % (r.returncode, text[:120]),
           r.returncode in (1, 2) and 'not a valid profile name' in text
           and 'Traceback' not in text, 'native Error, no traceback')

    # --- 1b.10: overlapping root refused ---
    r = cli('profile', 'create', 'beta1b22', '--confined-root', str(ROOT_A),
            '--no-skills', '--no-alias')
    text = (r.stdout + r.stderr).decode('utf-8', 'replace')
    record('1b22/wp-overlap-refused', 'rc=%d text=%r' % (r.returncode, text[:120]),
           r.returncode == 126 and 'overlaps' in text,
           'second bind on an assigned root refused')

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
    record('1b22/wp-canonical-refused', 'rc=%d text=%r' % (r.returncode, text[:140]),
           r.returncode == 126 and 'canonical' in text,
           'symlinked root component refuses, layout restored')

    # --- 1b.08: repair CLI ---
    (home / 'confinement.json').unlink()
    r = cli('profile', 'run', PROFILE_A, '--', '/bin/true')
    r2 = cli('profile', 'repair', PROFILE_A)
    text2 = (r2.stdout + r2.stderr).decode('utf-8', 'replace')
    ok = (r.returncode == 126 and r2.returncode == 0
          and 'binding unpublished' in text2
          and not (home / '.confined-profile').exists()
          and not (home / 'confinement.json').exists())
    record('1b22/wp-repair-cli', 'run_rc=%d repair_rc=%d msg=%r' % (
        r.returncode, r2.returncode, text2[:100]), ok,
        'bricked binding refuses the run; repair unpublishes it')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1b22/foreign-unchanged', 'foreign_equal=%s' % foreign_equal, foreign_equal,
           'bytes/metadata/xattr byte-identical')

    hits = [r['id'] for r in results if disclosed(r)]
    record('1b22/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    leftovers = subprocess.run(['pgrep', '-c', 'bwrap'],
                               capture_output=True, text=True).stdout.strip()
    record('1b22/nfr-no-processes', 'bwrap_leftovers=%r' % leftovers, leftovers in ('', '0'),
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

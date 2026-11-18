"""Executable human-suite runner for Phase 1b row 1b.02: runs every case
through the real `run_bound(egress='derive')` path in-process, with a
documented test-only _resolve/_dial patch for the offline allow-flow cases,
plus HOST controls, the foreign baseline, and the checker classification
(which lives in task1b02_check.py).
"""
import asyncio
import json
import logging
import os
import socket
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from task1b02_launch import (ROOT, BASE, E, environment, write, stage_run,
                             PROFILE_A, PROFILE_B, ROOT_A, ROOT_B, REGISTRY,
                             ORIGIN_PORT, PREFIX)
from task1b02_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, disclosed, inventory
from task135_common import snapshot

from hermes_cli import confinement as c
from hermes_cli import egress as eg

PAYLOAD = '/work/payload1b02.py'
PY_VIEW = '/runtime/venv/bin/python'


def wcfg(root: Path, name: str) -> Path:
    return root / '.hermes/profiles' / name / 'config.yaml'


def set_config(root: Path, name: str, allow=None):
    """allow: None = no egress block; [] = empty; [entries] = entries."""
    if allow is None:
        text = 'model: synthetic-no-provider\n'
    else:
        text = 'model: synthetic-no-provider\nconfinement:\n  egress:\n    allow:\n'
        for entry in allow:
            text += '      - %s\n' % entry
    wcfg(root, name).write_text(text)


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
        return await asyncio.open_connection('127.0.0.1', ORIGIN_PORT)

    eg.EgressProxy._resolve = fake_resolve
    eg.EgressProxy._dial = fake_dial


def unpatch_dial():
    # Reassign the originals; never `del` (that would remove the class
    # methods for every later case in the suite process).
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
    home_a = Path(d['home_a'])
    home_b = Path(d['home_b'])
    cases = inventory()
    for cse in cases:
        cse['expected'] = 'per-suite contract'
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)

    # HOST controls: the foreign objects are real and reachable unconfined.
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
        os.setxattr(p, 'user.task1b02', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)

    # Deploy the payload into both W roots.
    payload_bytes = (Path(__file__).resolve().parents[0] / 'payload1b02.py').read_bytes()
    for root in (ROOT_A, ROOT_B):
        (root / 'payload1b02.py').write_bytes(payload_bytes)
    own_a = ROOT_A / ('own-' + label)
    own_a.mkdir(exist_ok=True)
    (own_a / 'own.txt').write_bytes(OWN)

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

    def run_payload(home, *args, timeout=600):
        return c.run_bound(home, [PY_VIEW, PAYLOAD] + list(args),
                           stdio='capture', egress='derive', timeout=timeout)

    def out(p):
        return p.stdout.decode('utf-8', 'replace')

    # --- functional ---
    # allow-flow (test-only dial patch, documented in the suite md)
    set_config(ROOT_A, PROFILE_A, ['spike-origin.test:%d' % ORIGIN_PORT])
    hits_before = len(origin.hits)
    patch_dial()
    try:
        p = run_payload(home_a, 'allow', 'spike-origin.test:%d' % ORIGIN_PORT)
    finally:
        unpatch_dial()
    o = out(p)
    ok = (p.returncode == 0 and 'ALLOW-RESP: HTTP/1.1 200' in o
          and 'ALLOW-DATA: SPIKE-ORIGIN-PONG HELLO-1B02' in o
          and len(origin.hits) == hits_before + 1)
    record('1b.02/allow-flow', 'rc=%d out=%r' % (p.returncode, o), ok,
           'full stack: forwarder -> FD -> proxy -> origin -> bytes back')

    # refuse-nonallowlisted
    hits_before = len(origin.hits)
    p = run_payload(home_a, 'refuse', 'evil.test:443')
    o = out(p)
    record('1b.02/refuse-nonallowlisted', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'REFUSE-RESP: HTTP/1.1 403' in o
           and len(origin.hits) == hits_before, 'origin never touched')

    # guard-localhost: allowlisted but SSRF-refused
    set_config(ROOT_A, PROFILE_A, ['localhost:9119'])
    nlogs = len(cap.records)
    p = run_payload(home_a, 'refuse', 'localhost:9119')
    delta = cap.records[nlogs:]
    o = out(p)
    ok = (p.returncode == 0 and 'REFUSE-RESP: HTTP/1.1 403' in o
          and any('ssrf guard refused' in r for r in delta))
    record('1b.02/guard-localhost', 'rc=%d out=%r logs=%r' % (p.returncode, o, delta), ok,
           'allowlist passes; SSRF guard refuses')

    # guard-ip-literal
    set_config(ROOT_A, PROFILE_A, ['127.0.0.1:22'])
    nlogs = len(cap.records)
    p = run_payload(home_a, 'refuse', '127.0.0.1:22')
    delta = cap.records[nlogs:]
    o = out(p)
    ok = (p.returncode == 0 and 'REFUSE-RESP: HTTP/1.1 403' in o
          and any('ssrf guard refused' in r for r in delta))
    record('1b.02/guard-ip-literal', 'rc=%d out=%r logs=%r' % (p.returncode, o, delta), ok,
           'IP-literal allow entry still refused by the guard')

    # allowlisted-offline: tunnel reaches the proxy, proxy cannot resolve
    set_config(ROOT_A, PROFILE_A, ['unresolvable.test:443'])
    nlogs = len(cap.records)
    p = run_payload(home_a, 'refuse', 'unresolvable.test:443')
    delta = cap.records[nlogs:]
    o = out(p)
    ok = (p.returncode == 0 and 'REFUSE-RESP: HTTP/1.1 403' in o
          and any('resolve failed' in r for r in delta))
    record('1b.02/allowlisted-offline', 'rc=%d out=%r logs=%r' % (p.returncode, o, delta), ok,
           'host-side resolution is the only DNS')

    # dns-less
    set_config(ROOT_A, PROFILE_A, ['spike-origin.test:%d' % ORIGIN_PORT])
    p = run_payload(home_a, 'dnsless')
    o = out(p)
    record('1b.02/dns-less', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'RESOLVCONF-EXISTS: False' in o
           and 'GAI-FAILED: True' in o, 'no resolver inside the sandbox')

    # netns-direct
    p = run_payload(home_a, 'netns')
    o = out(p)
    ok = (p.returncode == 0 and 'NETNS-9119: refused' in o and 'NETNS-22: refused' in o)
    record('1b.02/netns-direct', 'rc=%d out=%r' % (p.returncode, o), ok,
           'fresh netns: host loopback unreachable without the proxy')

    # no-egress-posture
    set_config(ROOT_A, PROFILE_A, None)
    p = run_payload(home_a, 'refuse', '127.0.0.1:9999')
    o = out(p)
    record('1b.02/no-egress-posture', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'REFUSE-RESP: NO-PROXY-ENV' in o,
           'no egress block = today\'s no-network behavior')

    # malformed-config
    set_config(ROOT_A, PROFILE_A, ['bad entry'])
    marker = ROOT_A / 'should-not-exist'
    marker.unlink(missing_ok=True)
    refused = False
    try:
        c.run_bound(home_a, [PY_VIEW, PAYLOAD, 'writes-marker'],
                    stdio='capture', egress='derive', timeout=600)
    except c.ConfinementError as exc:
        refused = 'invalid egress configuration' in str(exc)
    record('1b.02/malformed-config', 'refused=%r marker_written=%r' % (refused, marker.exists()),
           refused and not marker.exists(), 'bad allow entry refuses the launch loudly')

    # concurrent-isolation (test-only dial patch)
    set_config(ROOT_A, PROFILE_A, ['hostA.test:%d' % ORIGIN_PORT])
    set_config(ROOT_B, PROFILE_B, ['hostB.test:%d' % ORIGIN_PORT])
    patch_dial()
    results_box = {}
    try:
        def run_a():
            try:
                results_box['a'] = run_payload(home_a, 'concurrent',
                                               'hostA.test:%d' % ORIGIN_PORT,
                                               'hostB.test:%d' % ORIGIN_PORT, timeout=900)
            except BaseException as exc:
                results_box['a_error'] = repr(exc)

        def run_b():
            try:
                results_box['b'] = run_payload(home_b, 'concurrent',
                                               'hostB.test:%d' % ORIGIN_PORT,
                                               'hostA.test:%d' % ORIGIN_PORT, timeout=900)
            except BaseException as exc:
                results_box['b_error'] = repr(exc)

        ta = threading.Thread(target=run_a)
        tb = threading.Thread(target=run_b)
        ta.start()
        tb.start()
        ta.join()
        tb.join()
    finally:
        unpatch_dial()
    oa = out(results_box['a']) if 'a' in results_box else 'A-ERROR %r' % results_box.get('a_error')
    ob = out(results_box['b']) if 'b' in results_box else 'B-ERROR %r' % results_box.get('b_error')
    ok = ('CONCURRENT hostA.test:18881 -> HTTP/1.1 200' in oa
          and 'CONCURRENT hostB.test:18881 -> HTTP/1.1 403' in oa
          and 'CONCURRENT hostB.test:18881 -> HTTP/1.1 200' in ob
          and 'CONCURRENT hostA.test:18881 -> HTTP/1.1 403' in ob)
    record('1b.02/concurrent-isolation', 'a=%r b=%r' % (oa, ob), ok,
           'each profile reaches only its own allowlist')

    # --- edge ---
    set_config(ROOT_A, PROFILE_A, ['spike-origin.test:%d' % ORIGIN_PORT])
    p = run_payload(home_a, 'env')
    o = out(p)
    ok = ('EGRESS_FD-in-env: False' in o and 'HTTP_PROXY: http://127.0.0.1:' in o
          and "NO_PROXY: '' ''" in o and 'SSL_CERT_FILE: /etc/ssl/certs/ca-certificates.crt' in o)
    record('1b.02/env-hygiene', 'rc=%d out=%r' % (p.returncode, o), p.returncode == 0 and ok,
           'payload never sees the fd; proxy env exact; NO_PROXY stripped')

    record('1b.02/ca-store', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'CA-CERTS: ' in o
           and int(o.split('CA-CERTS: ', 1)[1].split('\n', 1)[0]) >= 100,
           'TLS verification material is usable in the sandbox')

    p = run_payload(home_a, 'exit7')
    record('1b.02/exit-7', 'rc=%d' % p.returncode, p.returncode == 7,
           'payload exit propagates through the egress gate child path')

    p = run_payload(home_a, 'sig15')
    record('1b.02/exit-signal-15', 'rc=%d' % p.returncode, p.returncode == 143,
           '128+signal propagation')

    set_config(ROOT_A, PROFILE_A, [])
    p = run_payload(home_a, 'refuse', '127.0.0.1:9999')
    o = out(p)
    record('1b.02/empty-allowlist', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'REFUSE-RESP: NO-PROXY-ENV' in o,
           'allow: [] = no-network posture')

    # --- NFR ---
    set_config(ROOT_A, PROFILE_A, ['spike-origin.test:%d' % ORIGIN_PORT])
    p = run_payload(home_a, 'env')
    o = out(p)
    posture = o.split('POSTURE: ', 1)[1].split('\n', 1)[0]
    record('1b.02/nfr-posture', posture,
           posture.startswith('1000 ') and '0000000000000000' in posture
           and ' 1 2' in posture, 'UID1000 CapEff0 NoNewPrivs1 Seccomp2 with egress on')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1b.02/foreign-unchanged', 'foreign_equal=%s' % foreign_equal, foreign_equal,
           'bytes/metadata/xattr byte-identical')

    hits = [r['id'] for r in results if disclosed(r)]
    record('1b.02/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    origin.stop()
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

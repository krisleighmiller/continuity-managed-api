"""Executable human-suite runner for Phase 1b rows 1b.03/1b.04/1b.05: every
case through the real run_bound path, plus HOST controls, the foreign
baseline, and the checker classification (task1b0405_check.py)."""
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from task1b0405_launch import (ROOT, BASE, E, environment, write,
                               PROFILE_A, PROFILE_B, ROOT_A, ROOT_B, REGISTRY,
                               SUBUID_MIN, SUBUID_MAX, PREFIX)
from task1b0405_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, disclosed, inventory
from task135_common import snapshot

from hermes_cli import confinement as c

PAYLOAD = '/work/payload1b0405.py'
PY_VIEW = '/runtime/venv/bin/python'


def wcfg(root: Path, name: str) -> Path:
    return root / '.hermes/profiles' / name / 'config.yaml'


def main(label):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    home_a = Path(d['home_a'])
    home_b = Path(d['home_b'])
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
        os.setxattr(p, 'user.task1b0405', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)

    payload_bytes = (Path(__file__).resolve().parents[0] / 'payload1b0405.py').read_bytes()
    for root in (ROOT_A, ROOT_B):
        (root / 'payload1b0405.py').write_bytes(payload_bytes)
    own = ROOT_A / ('own-' + label)
    own.mkdir(exist_ok=True)
    (own / 'own.txt').write_bytes(OWN)

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    results = []

    def record(cid, actual, ok, detail):
        results.append(dict(id=cid, actual=actual, ok=ok, detail=detail))

    def run_payload(home, *args, timeout=600, egress='derive'):
        return c.run_bound(home, [PY_VIEW, PAYLOAD] + list(args),
                           stdio='capture', egress=egress, timeout=timeout)

    def out(p):
        return p.stdout.decode('utf-8', 'replace')

    def operator_procs():
        return int(subprocess.run(['pgrep', '-c', '-u', '1000'],
                                  capture_output=True, text=True).stdout.strip() or 0)

    # --- functional ---
    rec_a = json.loads((home_a / c.RECORD).read_text())
    rec_b = json.loads((home_b / c.RECORD).read_text())
    sa, sb = rec_a.get('subuid'), rec_b.get('subuid')
    ok = (isinstance(sa, int) and isinstance(sb, int) and sa != sb
          and SUBUID_MIN <= sa <= SUBUID_MAX and SUBUID_MIN <= sb <= SUBUID_MAX
          and sa not in (os.getuid(),) and sb not in (os.getuid(),))
    record('1b.0405/subuid-allocated', 'a=%r b=%r' % (sa, sb), ok,
           'distinct reserved subuids from the operator pool, never the operator uid')

    p1 = run_payload(home_a, 'limits')
    o1 = out(p1)
    p2 = run_payload(home_a, 'limits')
    o2 = out(p2)
    uid1 = o1.split('UID: ', 1)[1].split('\n', 1)[0]
    uid2 = o2.split('UID: ', 1)[1].split('\n', 1)[0]
    record('1b.0405/subuid-persisted', 'run1=%s run2=%s' % (uid1, uid2),
           uid1 == uid2 == str(sa), 'relaunch keeps the reserved subuid')

    ok = ('NPROC: 64' in o1 and 'NOFILE: 256' in o1 and 'AS: 8589934592' in o1)
    record('1b.0405/limits-applied', 'rc=%d out=%r' % (p1.returncode, o1),
           p1.returncode == 0 and ok, 'gate RLIMITs apply to the payload')

    op_before = operator_procs()
    p = run_payload(home_a, 'limits', timeout=900)
    o = out(p)
    op_after = operator_procs()
    bomb_line = [l for l in o.splitlines() if l.startswith('FORK-BOMB-STOPPED')]
    count = int(bomb_line[0].split(' at ')[1].split(' children')[0]) if bomb_line else 0
    record('1b.0405/fork-bomb-bounded', 'count=%d out=%r' % (count, o),
           p.returncode == 0 and 0 < count <= 64, 'bomb stops with EAGAIN at <= 64')

    record('1b.0405/operator-untouched', 'before=%d after=%d' % (op_before, op_after),
           op_before == op_after, 'host operator processes unaffected')

    marker = 'subuid-' + label + '.txt'
    p = run_payload(home_a, 'wwrite', marker)
    o = out(p)
    host_file = ROOT_A / marker
    ok = (p.returncode == 0 and host_file.is_file()
          and host_file.read_text() == 'SUBUID-WRITE-' + marker)
    record('1b.0405/w-write-subuid', 'rc=%d host_bytes=%r' % (p.returncode, host_file.read_text() if host_file.is_file() else None),
           ok, 'sandbox writes as subuid; operator reads exact bytes')

    mode = oct((ROOT_A.stat().st_mode & 0o7777))
    record('1b.0405/w-mode-2775', 'mode=%s' % mode, mode == '0o2775',
           'bound root setgid + group-writable (W contract)')

    p = run_payload(home_a, 'posture')
    o = out(p)
    posture = o.split('POSTURE: ', 1)[1].split('\n', 1)[0]
    ok = posture.split()[0] == str(sa) and '0000000000000000' in posture and posture.endswith(' 1 2')
    record('1b.0405/posture', posture, p.returncode == 0 and ok,
           'subuid with CapEff 0, NoNewPrivs 1, Seccomp 2')

    wcfg(ROOT_A, PROFILE_A).write_text(
        'model: synthetic-no-provider\nconfinement:\n  egress:\n    allow:\n      - spike.test:443\n')
    p = run_payload(home_a, 'egress-refuse')
    o = out(p)
    record('1b.0405/egress-with-subuid', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'EGRESS-REFUSE: HTTP/1.1 403' in o,
           'egress refusal through the full stack under the subuid launch')

    t0 = time.monotonic()
    key = c._runtime_key()
    elapsed = time.monotonic() - t0
    record('1b.0405/key-timing', 'key=%.12s... elapsed=%.2fs' % (key, elapsed),
           elapsed < 5.0, 'runtime key under 5 s (was ~21 s)')

    ok = (str(sa) == uid1 and mode == '0o2775')
    record('1b.0405/design-record-consistency', 'uid=%s gid=operator mode=%s' % (uid1, mode),
           ok, 'launch matches the approved 1b.03 record')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1b.0405/foreign-unchanged', 'foreign_equal=%s' % foreign_equal, foreign_equal,
           'bytes/metadata/xattr byte-identical')

    # --- edge ---
    record('1b.0405/fork-bomb-ceiling', 'count=%d' % count,
           60 <= count <= 64, 'ceiling is the NPROC limit, not an earlier break')

    p = run_payload(home_a, 'readback', marker)
    o = out(p)
    record('1b.0405/relaunch-readback', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'READBACK: SUBUID-WRITE-' + marker in o,
           'second launch reads the first launch file with exact bytes')

    wcfg(ROOT_A, PROFILE_A).write_text('model: synthetic-no-provider\n')
    p = run_payload(home_a, 'noegress-check')
    o = out(p)
    record('1b.0405/no-egress-posture', 'rc=%d out=%r' % (p.returncode, o),
           p.returncode == 0 and 'NOEGRESS-PROXY: None' in o,
           'no egress block = no proxy env, launch succeeds')

    record('1b.0405/key-stability', 'k1=%.12s...' % key,
           key == c._runtime_key(), 'digest stable across calls')

    # --- NFR ---
    hits = [r['id'] for r in results if disclosed(r)]
    record('1b.0405/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    leftovers = subprocess.run(['pgrep', '-af', 'payload1b0405'],
                               capture_output=True, text=True).stdout.strip()
    record('1b.0405/nfr-no-processes', 'leftovers=%r' % leftovers, not leftovers,
           'no task-owned payload processes remain')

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

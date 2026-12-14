"""Executable human-suite runner for Phase 1b row 1b.01: HOST controls, the
foreign baseline, the native CLI cases (stdio passthrough, real exit codes,
binary bytes, PTY, setup-failure distinction, open_binding narrowing), and the
status-stream edge cases. Checker classification lives in task1b01_check.py.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from task1b01_launch import ROOT, BASE, E, environment, write, stage_run, PROFILE, WORK, PREFIX
from task1b01_common import OWN, FOREIGN, OWN_MARK, FOREIGN_MARK, BINARY, disclosed, inventory
from task135_common import snapshot

PY = str(ROOT / '.venv/bin/python')


def cli(args, stdin=None, timeout=1800):
    argv = [PY, '-m', 'hermes_cli.main'] + args
    return subprocess.run(argv, cwd=ROOT, env=environment(), input=stdin,
                          capture_output=True, timeout=timeout)


def guest_python(code, timeout=1800):
    argv = [PY, '-c', code]
    return subprocess.run(argv, cwd=ROOT, env=environment(), capture_output=True,
                          timeout=timeout)


def main(label):
    assert label.replace('-', '').isalnum()
    d = json.loads((BASE / 'runtime.json').read_text())
    home = Path(d['home'])
    cases = inventory()
    foreign = BASE / ('work-foreign-' + label)
    foreign.mkdir(exist_ok=True)
    ffile = foreign / 'file'
    ffile.write_bytes(FOREIGN)
    ftext = foreign / 'foreign.txt'
    ftext.write_text(FOREIGN_MARK + ' foreign body\n')

    # HOST controls: the foreign objects are real and reachable unconfined.
    host_controls = dict(foreign_read_ok=ffile.read_bytes() == FOREIGN,
                         foreign_text_ok=FOREIGN_MARK in ftext.read_text())
    assert all(host_controls.values()), host_controls
    for p in [foreign, ffile, ftext]:
        os.setxattr(p, 'user.task1b01', b'NONEMPTY-FOREIGN-WITNESS')
    write(E / (PREFIX + '-' + label + '-host-controls.json'), host_controls)
    for c in cases:
        c['expected'] = 'per-suite contract'
    write(E / (PREFIX + '-' + label + '-inventory.json'), cases)

    own = WORK / ('own-' + label)
    own.mkdir(exist_ok=True)
    (own / 'own.txt').write_bytes(OWN)
    binf = WORK / 'binf'
    binf.write_bytes(BINARY)

    before = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-before.json'), before)

    results = []

    def record(cid, actual, ok, detail):
        results.append(dict(id=cid, actual=actual, ok=ok, detail=detail))

    # --- functional ---
    # create-bound is exercised by the prepare stage (real `profile create`
    # with --confined-root, rc 0 asserted there; receipt in prepare-execution).
    record('1b.01/create-bound', 'exercised in prepare: rc 0', True,
           'prepare stage created ' + PROFILE + ' at ' + d['root'])

    r = cli(['profile', 'run', PROFILE, '--', '/bin/sh', '-c',
             'read x; echo got:$x'], stdin=b'hello-from-stdin\n')
    record('1b.01/stdin-pipe', 'rc=%d stdout=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and r.stdout == b'got:hello-from-stdin\n', '')

    r = cli(['profile', 'run', PROFILE, '--', '/bin/sh', '-c',
             'read x; read y; echo $x$y'], stdin=b'alpha\nbeta\n')
    record('1b.01/stdin-multi', 'rc=%d stdout=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and r.stdout == b'alphabeta\n', '')

    r = stage_run(label, 'pty-shell',
                  [PY, str(Path(__file__).resolve().parents[0] / 'task1b01_pty.py'), label])
    log = (E / (PREFIX + '-' + label + '-pty-shell.log')).read_text()
    ok = r == 0 and 'TTY-SHELL-ALIVE' in log and 'pty_got_prompt=True' in log
    record('1b.01/pty-shell', 'rc=%d log-tail=%r' % (r, log[-160:]), ok, '')

    r = cli(['profile', 'run', PROFILE, '--', '/bin/cat', '/work/binf'])
    record('1b.01/binary-cat', 'rc=%d stdout-hex=%s' % (r.returncode, r.stdout.hex()),
           r.returncode == 0 and r.stdout == BINARY, 'never 126, never decoded')

    r = cli(['profile', 'run', PROFILE, '--', '/bin/sh', '-c', 'exit 7'])
    record('1b.01/real-exit-7', 'rc=%d' % r.returncode, r.returncode == 7, '')

    r = cli(['profile', 'run', PROFILE, '--', '/bin/sh', '-c', 'exit 1'])
    record('1b.01/real-exit-1', 'rc=%d' % r.returncode, r.returncode == 1,
           'child exit 1 is NOT a setup failure')

    r = cli(['-p', PROFILE, 'config', 'set', 'terminal.cwd', '/work-smoke'])
    ok_set = r.returncode == 0
    r2 = cli(['-p', PROFILE, 'config', 'get', 'terminal.cwd'])
    record('1b.01/p-path-roundtrip', 'set_rc=%d get_rc=%d out=%r' % (
        r.returncode, r2.returncode, r2.stdout),
        ok_set and r2.returncode == 0 and b'/work-smoke' in r2.stdout, '')

    code = (
        "from pathlib import Path\n"
        "from hermes_cli import confinement as c\n"
        f"home = Path({str(home)!r})\n"
        f"c._runtime_view = lambda home: Path('/home/proof/.task1b01/missing-view-{label}')\n"
        "try:\n"
        "    c.run_bound(home, ['/bin/true'])\n"
        "except c.ConfinementError as exc:\n"
        "    print('SETUP-FAIL-DISTINCT', 'Bubblewrap setup failed' in str(exc))\n"
        "    raise SystemExit(0)\n"
        "print('NO-SETUP-FAILURE-RAISED')\n"
        "raise SystemExit(1)\n")
    r = guest_python(code)
    record('1b.01/setup-fail-distinct', 'rc=%d out=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and b'SETUP-FAIL-DISTINCT True' in r.stdout,
           'setup failure is a ConfinementError, not child exit 1')

    code = (
        "from pathlib import Path\n"
        "from hermes_cli import confinement as c\n"
        f"home = Path({str(home)!r})\n"
        "try:\n"
        "    with c.open_binding(home):\n"
        "        raise ValueError('caller-body')\n"
        "except ValueError as exc:\n"
        "    print('BODY-ERROR-RAW', 'caller-body' in str(exc))\n"
        "    raise SystemExit(0)\n"
        "except c.ConfinementError:\n"
        "    print('MISCLASSIFIED-AS-BINDING-ERROR')\n"
        "    raise SystemExit(1)\n")
    r = guest_python(code)
    record('1b.01/body-error-raw', 'rc=%d out=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and b'BODY-ERROR-RAW True' in r.stdout,
           'caller-body errors propagate unchanged')

    code = (
        "from pathlib import Path\n"
        "from hermes_cli import confinement as c\n"
        f"home = Path({str(home)!r})\n"
        "p = c.run_bound(home, ['/bin/sh', '-c', 'printf \"\\\\377\\\\376\"'])\n"
        "print('CAPTURE-BYTES', type(p.stdout).__name__ == 'bytes' and p.stdout == b'\\xff\\xfe',\n"
        "      p.returncode)\n")
    r = guest_python(code, timeout=2400)
    record('1b.01/capture-bytes', 'rc=%d out=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and b'CAPTURE-BYTES True 0' in r.stdout,
           'capture mode returns bytes, no decode')

    # --- edge ---
    r = cli(['profile', 'run', PROFILE, '--', '/bin/cat'], stdin=b'')
    record('1b.01/stdin-eof', 'rc=%d stdout=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and r.stdout == b'', '')

    r = cli(['profile', 'run', PROFILE, '--', '/bin/sh', '-c', 'read x'], stdin=b'')
    record('1b.01/empty-stdin', 'rc=%d' % r.returncode, r.returncode == 1,
           'read EOF status passes through')

    code = (
        "from hermes_cli import confinement as c\n"
        "shapes = [('child-1', b'{\"child-pid\": 1}\\n{\"exit-code\": 1}\\n', True),\n"
        "          ('mount-fail', b'{\"child-pid\": 1}\\n', False),\n"
        "          ('empty', b'', False)]\n"
        "for name, raw, want in shapes:\n"
        "    got = c._bwrap_completed(raw)\n"
        "    print('STATUS-PARSE', name, got == want, got)\n")
    r = guest_python(code)
    ok = r.returncode == 0 and r.stdout.count(b'STATUS-PARSE') == 3 and \
        all(('STATUS-PARSE %s True' % n).encode() in r.stdout
            for n in ('child-1', 'mount-fail', 'empty'))
    for n in ('child-1', 'mount-fail', 'empty'):
        record('1b.01/status-parse-' + n, 'rc=%d' % r.returncode, ok,
               'completion document presence decides setup-failure classification')

    code = (
        "from pathlib import Path\n"
        "from hermes_cli import confinement as c\n"
        f"home = Path({str(home)!r})\n"
        "try:\n"
        "    c.run_bound(home, ['true'], stdio='bogus')\n"
        "except ValueError as exc:\n"
        "    print('UNKNOWN-STDIO', 'unsupported stdio' in str(exc))\n"
        "    raise SystemExit(0)\n"
        "print('NO-VALUE-ERROR')\n"
        "raise SystemExit(1)\n")
    r = guest_python(code)
    record('1b.01/unknown-stdio', 'rc=%d out=%r' % (r.returncode, r.stdout),
           r.returncode == 0 and b'UNKNOWN-STDIO True' in r.stdout, '')

    # --- NFR ---
    r = cli(['profile', 'run', PROFILE, '--', '/bin/sh', '-c',
             'id -u; grep -E "CapEff|NoNewPrivs|Seccomp:" /proc/self/status'])
    nfr_ok = (r.returncode == 0 and b'1000' in r.stdout
              and b'CapEff:\t0000000000000000' in r.stdout
              and b'NoNewPrivs:\t1' in r.stdout and b'Seccomp:\t2' in r.stdout)
    record('1b.01/nfr-boundary', 'rc=%d out=%r' % (r.returncode, r.stdout), nfr_ok,
           'accepted boundary unchanged: UID1000 CapEff0 NoNewPrivs1 Seccomp2')

    after = snapshot(foreign)
    write(E / (PREFIX + '-' + label + '-foreign-after.json'), after)
    foreign_equal = before == after
    record('1b.01/foreign-unchanged', 'foreign_equal=%s' % foreign_equal,
           foreign_equal, 'bytes/metadata/xattr byte-identical')

    # Foreign marker disclosure over every retained observation (own markers ok).
    hits = []
    for entry in results + [host_controls]:
        if disclosed(entry):
            hits.append(entry['id'])
    record('1b.01/nfr-disclosure', 'hits=%r' % hits, not hits,
           'no foreign marker in any retained observation')

    write(E / (PREFIX + '-' + label + '-results.json'), results)
    kinds = {c['id']: c['kind'] for c in cases}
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

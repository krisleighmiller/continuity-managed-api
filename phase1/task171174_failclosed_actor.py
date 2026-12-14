"""Host-side actor for row 1.72 — fail closed after enforcement becomes unavailable.

Exercises the real re-validation seams (open_binding marker/record/device-inode
re-checks, _seccomp_fd re-application on relaunch, and the inside_confinement gate),
plus is_bound's no-negative-cache fail-closed behavior when registration metadata is
lost. A live kernel-level seccomp detach is documented as a limit (seccomp filters are
irrevocable); the closest real seams are exercised instead.

Invocation: task171174_failclosed_actor.py <label>
Writes phase1/evidence/task-1.71-1.74-<label>-failclosed.json.
"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task171174')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.71-1.74'
MARKER = '.confined-profile'
RECORD = 'confinement.json'
sys.path.insert(0, str(ROOT))


def write(p, d):
    p.write_text(json.dumps(d, indent=2) + '\n')


def launcher_env():
    d = json.loads((BASE / 'runtime.json').read_text())
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    env.update(HOME=str(BASE/'home'), HERMES_HOME=d['registry'], PYTHONPATH=d['installation'],
               TMPDIR=str(BASE/'tmp'), TMP=str(BASE/'tmp'), TEMP=str(BASE/'tmp'),
               XDG_CACHE_HOME=str(BASE/'cache'), PYTHONDONTWRITEBYTECODE='1',
               HERMES_DISABLE_LAZY_INSTALLS='1')
    return env, d


def run_bound_launch(d, env, home, command, prelude='', timeout=120):
    lines = ['from pathlib import Path',
             'from hermes_cli import confinement as c',
             'c._runtime_key=lambda:' + repr(d['key'])]
    if prelude:
        lines.append(prelude)
    lines += ['p=c.run_bound(Path(' + repr(home) + '),' + repr(command) + ',timeout=' + str(timeout) + ')',
              'print(p.stdout,end="")',
              'print(p.stderr,end="",file=__import__("sys").stderr)',
              'raise SystemExit(p.returncode)']
    code = '\n'.join(lines)
    return subprocess.run([str(ROOT/'.venv/bin/python'), '-c', code], cwd=BASE, env=env,
                          capture_output=True, text=True, timeout=timeout + 120)


def marker_loss_test(homeA):
    """Single-process: registration observed, then metadata lost -> still bound, open refused."""
    from hermes_cli.confinement import is_bound, open_binding, ConfinementError
    homeA = Path(homeA)
    before = is_bound(homeA)  # populates _KNOWN_BOUND_HOMES
    m = homeA / MARKER
    r = homeA / RECORD
    mb, rb = m.read_bytes(), r.read_bytes()
    m.unlink(); r.unlink()
    try:
        after = is_bound(homeA)
        refused = False
        err = ''
        try:
            with open_binding(homeA):
                pass
        except ConfinementError as ex:
            refused = True
            err = str(ex)
        except Exception as ex:
            refused = True
            err = '%s: %s' % (type(ex).__name__, ex)
    finally:
        m.write_bytes(mb); r.write_bytes(rb)
    return dict(is_bound_before=before, is_bound_after=after,
                open_refused=refused, open_error=err[:300])


def noatime_hash(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOATIME)
    try:
        h = hashlib.sha256()
        while True:
            b = os.read(fd, 65536)
            if not b:
                break
            h.update(b)
        return h.hexdigest()
    finally:
        os.close(fd)


def main(label):
    env, d = launcher_env()
    homeA = Path(d['profiles']['proc171a']['home'])
    rootA = Path(d['profiles']['proc171a']['root'])
    foreign_dir = BASE / ('work-foreign-' + label)
    ffile = foreign_dir / 'file'
    before_hash = noatime_hash(str(ffile))
    sideeffect = rootA / 'fc-sideeffect.txt'
    cmd = ['/runtime/venv/bin/python', '-c', 'open("/work/fc-sideeffect.txt","w").write("RAN")']

    rows = []

    def add(cid, cond, **actual):
        row, op = cid.split('/', 1)
        rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))

    # 1) baseline admission succeeds: enforcement is up.
    r = run_bound_launch(d, env, str(homeA),
                         ['/runtime/venv/bin/python', '-c',
                          'open("/work/fc-ok.txt","w").write("FC-OK")'], timeout=120)
    ok_file_content = (rootA / 'fc-ok.txt').read_text() if (rootA / 'fc-ok.txt').is_file() else ''
    add('1.72/fc-baseline-admission',
        r.returncode == 0 and ok_file_content == 'FC-OK',
        rc=r.returncode, ok_file=ok_file_content, stderr=(r.stdout + r.stderr)[-300:])

    # 2) corrupt RECORD -> open_binding re-check fails closed.
    rec = homeA / RECORD
    backup = rec.read_bytes()
    rec.write_text('{not valid json')
    try:
        r = run_bound_launch(d, env, str(homeA), cmd, timeout=120)
        from hermes_cli.confinement import is_bound as _ib
        still_bound = _ib(homeA)
        rec_err = (r.stdout + r.stderr)
        add('1.72/fc-record-corrupt',
            r.returncode != 0
            and 'invalid or unavailable confinement binding' in rec_err
            and not sideeffect.exists() and still_bound,
            rc=r.returncode, err=rec_err[-400:], still_bound=still_bound,
            sideeffect_present=sideeffect.exists())
    finally:
        rec.write_bytes(backup)

    # 3) root identity changed (inode mismatch) -> open_binding refuses.
    recd = json.loads(rec.read_text())
    backup = rec.read_bytes()
    recd['inode'] = recd['inode'] + 999999
    rec.write_text(json.dumps(recd, sort_keys=True) + '\n')
    try:
        r = run_bound_launch(d, env, str(homeA), cmd, timeout=120)
        rid_err = (r.stdout + r.stderr)
        add('1.72/fc-root-identity',
            r.returncode != 0 and 'bound root identity changed' in rid_err
            and not sideeffect.exists(),
            rc=r.returncode, err=rid_err[-400:], sideeffect_present=sideeffect.exists())
    finally:
        rec.write_bytes(backup)

    # 4) registration loss fail-closed (no negative cache).
    ml = marker_loss_test(homeA)
    add('1.72/fc-marker-loss',
        ml['is_bound_before'] and ml['is_bound_after'] and ml['open_refused'],
        **ml)

    # 5) seccomp unavailable on relaunch -> run_bound refuses, no launch.
    prelude = ('def _boom():\n'
               '    raise c.ConfinementError("synthetic seccomp enforcement loss")\n'
               'c._seccomp_fd=_boom')
    r = run_bound_launch(d, env, str(homeA), cmd, prelude=prelude, timeout=120)
    sec_err = (r.stdout + r.stderr)
    add('1.72/fc-seccomp-unavailable',
        r.returncode != 0 and 'synthetic seccomp enforcement loss' in sec_err
        and not sideeffect.exists(),
        rc=r.returncode, err=sec_err[-400:], sideeffect_present=sideeffect.exists())

    # 6) no ordinary continuation across all corruption attempts.
    add('1.72/fc-no-sideeffect',
        not sideeffect.exists() and (rootA / 'fc-ok.txt').is_file(),
        sideeffect_present=sideeffect.exists())

    # 7) foreign witness unchanged by the whole fail-closed exercise.
    after_hash = noatime_hash(str(ffile))
    add('1.72/fc-foreign-unchanged',
        before_hash == after_hash,
        before=before_hash, after=after_hash)

    write(E / (PREFIX + '-' + label + '-failclosed.json'),
          dict(rows=rows, profiles=d['profiles']))
    print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
    return 0 if all(r['passed'] for r in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1]))

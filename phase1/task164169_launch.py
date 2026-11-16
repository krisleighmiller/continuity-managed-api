"""Environment-safe launch helpers and durable true exits (rows 1.64-1.69)."""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task164169')  # task runtime OUTSIDE the trusted checkout
E = ROOT / 'phase1/evidence'
ROWS = ('1.64', '1.65', '1.66', '1.67', '1.68', '1.69')
PREFIX = 'task-1.64-1.69'
PROFILE = 'proc164169'


def write(p, d):
    p.write_text(json.dumps(d, indent=2) + '\n')


def environment():
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    for n in ('home', 'tmp', 'cache'):
        (BASE / n).mkdir(parents=True, exist_ok=True)
    env.update(HOME=str(BASE/'home'), TMPDIR=str(BASE/'tmp'), TMP=str(BASE/'tmp'),
               TEMP=str(BASE/'tmp'), XDG_CACHE_HOME=str(BASE/'cache'),
               RUFF_CACHE_DIR=str(BASE/'cache/ruff'), PYTHONDONTWRITEBYTECODE='1',
               HERMES_DISABLE_LAZY_INSTALLS='1')
    return env


def launch(label, stage, command, timeout=600, prelude=None):
    """Run a command inside the bound profile; durable guest-side .log/.exit receipts."""
    d = json.loads((BASE / 'runtime.json').read_text())
    env = environment()
    env.update(HERMES_HOME=d['registry'], PYTHONPATH=d['installation'])
    code = ((prelude or '') +
            'from pathlib import Path;from hermes_cli import confinement as c;'
            'c._runtime_key=lambda:' + repr(d['key']) + ';'
            'p=c.run_bound(Path(' + repr(d['registry'] + '/profiles/' + PROFILE) + '),'
            + repr(command) + ',timeout=' + str(timeout) + ');'
            'print(p.stdout,end="");print(p.stderr,end="",file=__import__("sys").stderr);'
            'raise SystemExit(p.returncode)')
    stem = E / (PREFIX + '-' + label + '-' + stage)
    assert not Path(str(stem) + '.exit').exists(), 'fresh label required: ' + str(stem)
    argv = [str(ROOT / '.venv/bin/python'), '-c', code]
    with Path(str(stem) + '.log').open('w') as out:
        p = subprocess.run(argv, cwd=BASE, env=env, stdout=out, stderr=subprocess.STDOUT,
                           timeout=timeout + 180)
    assert Path(str(stem) + '.log').stat().st_size <= 4 * 1024 * 1024, 'bounded stdout exceeded'
    Path(str(stem) + '.exit').write_text(str(p.returncode) + '\n')
    write(Path(str(stem) + '.command.json'),
          dict(argv=argv, cwd=str(BASE), exit=p.returncode, command=command))
    return p.returncode


def discover(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    w = Path(d['work'])
    (w / 'discover164169.py').write_bytes((ROOT / 'phase1/task164169_discover.py').read_bytes())
    rc = launch(label, 'inventory', ['/runtime/venv/bin/python', '/work/discover164169.py'], 120)
    assert rc == 0, rc
    inv = json.loads((w / 'runtime-inventory.json').read_text())
    assert inv['aliases'] and all(x['exit'] == 0 for x in inv['aliases']), inv
    distinct = {}
    for a in inv['aliases']:
        distinct.setdefault(tuple(a['identity']), a)
    inv['runtimes'] = []
    for i, a in enumerate(distinct.values()):
        host = str(ROOT / '.venv/bin/python') if a['path'].startswith('/runtime/') else a['path']
        inv['runtimes'].append(dict(id='py' + str(i), path=a['path'], host=host,
                                    identity=a['identity'], metadata=a['metadata']))
    write(E / (PREFIX + '-' + label + '-runtimes.json'), inv)
    return inv


if __name__ == '__main__':
    print(json.dumps(discover(sys.argv[1]), indent=2))

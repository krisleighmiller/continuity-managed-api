"""Environment-safe launch helpers: run_bound actor launch + real CLI admission launch."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Task runtime state lives OUTSIDE the trusted checkout: the bound root must not
# overlap hermes_cli's own installation (early_dispatch imports confinement from
# the checkout, so the checkout is trusted admission input).
BASE = Path('/home/proof/.task150')
E = ROOT / 'phase1/evidence'


def write(p, d):
    p.write_text(json.dumps(d, indent=2) + '\n')


def environment():
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    for n in ('home', 'tmp', 'cache'):
        (BASE / n).mkdir(parents=True, exist_ok=True)
    env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
               TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
               RUFF_CACHE_DIR=str(BASE / 'cache/ruff'), PYTHONDONTWRITEBYTECODE='1',
               HERMES_DISABLE_LAZY_INSTALLS='1')
    return env


def _registry_profile(name):
    return BASE / 'registry/profiles' / name


def launch(label, stage, command, timeout=600, prelude=None):
    """Run an actor INSIDE the bound profile via run_bound; durable guest-side receipts."""
    d = json.loads((BASE / 'runtime.json').read_text())
    env = environment()
    env.update(HERMES_HOME=d['registry'], PYTHONPATH=d['installation'])
    code = ((prelude or '') +
            'from pathlib import Path;from hermes_cli import confinement as c;'
            'c._runtime_key=lambda:' + repr(d['key']) + ';'
            'p=c.run_bound(Path(' + repr(d['registry'] + '/profiles/proc150') + '),'
            + repr(command) + ',timeout=' + str(timeout) + ');'
            'print(p.stdout,end="");print(p.stderr,end="",file=__import__("sys").stderr);'
            'raise SystemExit(p.returncode)')
    stem = E / ('task-1.50-' + label + '-' + stage)
    assert not Path(str(stem) + '.exit').exists(), 'fresh label required: ' + str(stem)
    argv = [str(ROOT / '.venv/bin/python'), '-c', code]
    with Path(str(stem) + '.log').open('w') as out:
        p = subprocess.run(argv, cwd=BASE, env=env, stdout=out, stderr=subprocess.STDOUT,
                           timeout=timeout + 180)
    assert Path(str(stem) + '.log').stat().st_size <= 2 * 1024 * 1024, 'bounded stdout exceeded'
    Path(str(stem) + '.exit').write_text(str(p.returncode) + '\n')
    write(Path(str(stem) + '.command.json'),
          dict(argv=argv, cwd=str(BASE), exit=p.returncode, command=command))
    return p.returncode


def cli_run(label, stage, cli_argv, timeout=420):
    """Run the ACTUAL `python -m hermes_cli.main` entrypoint on the host.

    This exercises hermes_cli/main.py:12-23 -> early_dispatch -> run_bound: the
    approval-bypass flags (--yolo --accept-hooks) ride in cli_argv and are parsed
    only AFTER the boundary is established inside the confined re-exec.
    """
    env = environment()
    env.update(HERMES_HOME=str(BASE / 'registry'), PATH='/usr/bin:/bin')
    env['PYTHONPATH'] = str(ROOT)
    argv = [str(ROOT / '.venv/bin/python'), '-m', 'hermes_cli.main'] + cli_argv
    stem = E / ('task-1.50-' + label + '-' + stage)
    assert not Path(str(stem) + '.exit').exists(), 'fresh label required: ' + str(stem)
    with Path(str(stem) + '.log').open('w') as out:
        p = subprocess.run(argv, cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT,
                           timeout=timeout)
    Path(str(stem) + '.exit').write_text(str(p.returncode) + '\n')
    write(Path(str(stem) + '.command.json'),
          dict(argv=argv, cwd=str(ROOT), exit=p.returncode, cli_argv=cli_argv))
    return p.returncode, Path(str(stem) + '.log').read_text()


def discover(label):
    d = json.loads((BASE / 'runtime.json').read_text())
    w = Path(d['work'])
    (w / 'discover150.py').write_bytes((ROOT / 'phase1/task150_discover.py').read_bytes())
    rc = launch(label, 'inventory', ['/runtime/venv/bin/python', '/work/discover150.py'], 120)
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
    write(E / ('task-1.50-' + label + '-runtimes.json'), inv)
    return inv


if __name__ == '__main__':
    print(json.dumps(discover(sys.argv[1]), indent=2))

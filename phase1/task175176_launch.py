"""Environment-safe launch helpers and durable true exits (rows 1.75-1.76).

Row 1.75 exercises the profile through the REAL native CLI path
(`python -m hermes_cli.main profile create/run`, `-p`, HERMES_HOME, sticky
active_profile) -- the host-side actors drive those subprocesses directly.
One bound profile `proc175a` (root-a) plus one ordinary unbound `oper176`.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')  # task runtime OUTSIDE the trusted checkout
E = ROOT / 'phase1/evidence'
ROWS = ('1.75', '1.76')
PREFIX = 'task-1.75-1.76'
PROFILE = 'proc175a'
OPER = 'oper176'


def write(p, d):
    p.write_text(json.dumps(d, indent=2) + '\n')


def runtime():
    return json.loads((BASE / 'runtime.json').read_text())


def environment():
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    for n in ('home', 'tmp', 'cache'):
        (BASE / n).mkdir(parents=True, exist_ok=True)
    env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
               TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
               RUFF_CACHE_DIR=str(BASE / 'cache/ruff'), PYTHONDONTWRITEBYTECODE='1',
               HERMES_DISABLE_LAZY_INSTALLS='1', PYTHONPATH=str(ROOT),
               PATH='/usr/bin:/bin')
    return env


def cli_env(hermes_home=None):
    """Host-side environment for the real native CLI subprocesses."""
    env = environment()
    env['HERMES_HOME'] = str(hermes_home) if hermes_home else str(BASE / 'registry')
    return env


def stage_run(label, stem, argv, timeout=900):
    """Run a host-side actor/stage subprocess with durable .log/.exit receipts."""
    p = E / (PREFIX + '-' + label + '-' + stem)
    assert not Path(str(p) + '.exit').exists(), 'fresh label required: ' + str(p)
    with Path(str(p) + '.log').open('w') as stream:
        sp = subprocess.run(argv, cwd=ROOT, env=environment(), stdout=stream,
                            stderr=subprocess.STDOUT, timeout=timeout)
    Path(str(p) + '.exit').write_text(str(sp.returncode) + '\n')
    return sp.returncode


if __name__ == '__main__':
    print(json.dumps(dict(ROOT=str(ROOT), BASE=str(BASE), ROWS=ROWS, PREFIX=PREFIX)))

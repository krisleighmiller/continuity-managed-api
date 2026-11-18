"""Shared launch plumbing for the 1b.01 bounded batch."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path('/home/kris/Development/continuity-vm-phase1')
BASE = Path('/home/proof/.task1b01')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1b01'
PROFILE = 'proc1b01b'
WORK = BASE / 'root-a'


def environment():
    env = dict(os.environ)
    for key in ('PYTHONPATH', 'PYTHONHOME'):
        env.pop(key, None)
    env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
               TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
               PYTHONDONTWRITEBYTECODE='1', HERMES_DISABLE_LAZY_INSTALLS='1',
               HERMES_HOME=str(BASE / 'registry'))
    return env


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + '\n')


def stage_run(label, stage, argv, timeout=2400):
    stem = E / f'{PREFIX}-{label}-{stage}'
    with Path(str(stem) + '.log').open('w') as log:
        p = subprocess.run(argv, cwd=ROOT, env=environment(), stdout=log,
                           stderr=subprocess.STDOUT, timeout=timeout)
    Path(str(stem) + '.exit').write_text(str(p.returncode) + '\n')
    write(Path(str(stem) + '.json'), dict(argv=argv, exit=p.returncode))
    return p.returncode

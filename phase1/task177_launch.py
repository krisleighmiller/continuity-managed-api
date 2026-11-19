"""Shared launch plumbing for the 1.77/1.78 whole-phase re-verification.

Mirrors the accepted 1b.22 wrap plumbing verbatim; only the label/prefix,
base, profile names, roots and registry differ (1.77 adds a second bound
profile and one ordinary operator profile for rows 1.16/1.71/1.76).
"""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path('/home/kris/Development/continuity-vm-phase1')
BASE = Path('/home/proof/.task177')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.77'
PROFILE_A = 'proc177a'
ROOT_A = BASE / 'root-a'
PROFILE_B = 'proc177b'
ROOT_B = BASE / 'root-b'
OPER = 'oper177'
REGISTRY = BASE / 'registry'
ORIGIN_PORT = 18977


def environment():
    env = dict(os.environ)
    for key in ('PYTHONPATH', 'PYTHONHOME'):
        env.pop(key, None)
    env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
               TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
               PYTHONDONTWRITEBYTECODE='1', HERMES_DISABLE_LAZY_INSTALLS='1',
               HERMES_HOME=str(REGISTRY))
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

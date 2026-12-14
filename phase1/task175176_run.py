"""Environment-safe entry point, durable true exits for independent execution."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.75-1.76'
for name in ('home', 'tmp', 'cache'):
    (BASE / name).mkdir(parents=True, exist_ok=True)
env = dict(os.environ)
for key in ('PYTHONPATH', 'PYTHONHOME'):
    env.pop(key, None)
env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
           TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
           RUFF_CACHE_DIR=str(BASE / 'cache/ruff'), PYTHONDONTWRITEBYTECODE='1',
           HERMES_DISABLE_LAZY_INSTALLS='1')
label = sys.argv[1]
assert label.replace('-', '').isalnum()
mode = 'nfr' if '--nfr' in sys.argv else 'regression' if '--regression' in sys.argv else 'suite'
stem = E / f'{PREFIX}-{label}-{mode}-execution'
assert not Path(str(stem) + '.exit').exists() and not Path(str(stem) + '.log').exists(), \
    'fresh label required'
script = ('phase1/task175176_nfr.py' if '--nfr' in sys.argv else
          'phase1/task175176_regression.py' if '--regression' in sys.argv else
          'phase1/task175176_suite.py')
argv = [str(ROOT / '.venv/bin/python'), str(ROOT / script), label] + \
    [a for a in sys.argv[2:] if a not in ('--nfr', '--regression')]
with Path(str(stem) + '.log').open('w') as f:
    p = subprocess.run(argv, cwd=ROOT, env=env, stdout=f, stderr=subprocess.STDOUT)
Path(str(stem) + '.exit').write_text(str(p.returncode) + '\n')
Path(str(stem) + '.json').write_text(json.dumps(dict(argv=argv, cwd=str(ROOT),
    environment={k: env[k] for k in ('HOME', 'TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME',
                                      'RUFF_CACHE_DIR', 'PYTHONDONTWRITEBYTECODE',
                                      'HERMES_DISABLE_LAZY_INSTALLS')},
    unset=['PYTHONPATH', 'PYTHONHOME'], exit=p.returncode), indent=2) + '\n')
print(json.dumps(dict(label=label, exit=p.returncode, log=str(stem) + '.log')), flush=True)
raise SystemExit(p.returncode)

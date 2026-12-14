"""Materialize the shared runtime view and record the task runtime for rows
1.75-1.76. Profiles are created by the host-side actors through the real native
CLI (row 1.75 creates proc175a via `profile create --confined-root`; row 1.76
creates oper176 as an ordinary profile). This stage only establishes the
read-only runtime view/cache and the writable bound root.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')  # task runtime OUTSIDE the trusted checkout
for n in ('home', 'tmp', 'registry', 'cache', 'root-a'):
    (BASE / n).mkdir(parents=True, exist_ok=True)
os.environ.update(HOME=str(BASE / 'home'), HERMES_HOME=str(BASE / 'registry'),
                  TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'), TEMP=str(BASE / 'tmp'),
                  XDG_CACHE_HOME=str(BASE / 'cache'), RUFF_CACHE_DIR=str(BASE / 'cache/ruff'),
                  PYTHONDONTWRITEBYTECODE='1', HERMES_DISABLE_LAZY_INSTALLS='1')
receipt = BASE / 'runtime.json'
if receipt.exists():
    d = json.loads(receipt.read_text())
    assert Path(d['view']).is_dir()
else:
    sys.path.insert(0, str(ROOT))
    from hermes_cli import confinement as c
    homeA = BASE / 'registry/profiles/proc175a'
    view = c._runtime_view(homeA)
    key = c._runtime_key()
    d = {'view': str(view), 'key': key, 'registry': str(BASE / 'registry'),
         'installation': str(view / 'runtime/hermes'),
         'profiles': {
             'proc175a': {'home': str(homeA), 'root': str(BASE / 'root-a')},
             'oper176': {'home': str(BASE / 'registry/profiles/oper176')},
         }}
    receipt.write_text(json.dumps(d, indent=2) + '\n')
assert len(list((BASE / 'registry/confinement-runtime-views').glob('*/.ready'))) == 1
print(json.dumps(d), flush=True)

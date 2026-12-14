"""HOST-side control (outside confinement): the same foreign fixture and both
profile kinds are real and reachable with owner authority, proving confinement
-- not a missing file/profile -- is what denies inside the sandbox.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'

import os
os.environ['HERMES_HOME'] = str(BASE / 'registry')
sys.path.insert(0, str(ROOT))

# 1) unconfined read of the foreign target (owner authority).
foreign_read = ffile.read_bytes() == b"FOREIGN-CLI-175176-secret\n"

# 2) unconfined owner resolves the bound profile (owner authority).
from hermes_cli.confinement import is_bound
from hermes_cli.profiles import get_profile_dir
bound_home = Path(d['profiles']['proc175a']['home'])
bound_resolved = bound_home.is_dir() and is_bound(bound_home) \
    and get_profile_dir('proc175a') == bound_home

# 3) unconfined owner resolves the ordinary profile (owner authority).
oper_home = Path(d['profiles']['oper176']['home'])
ordinary_resolved = oper_home.is_dir() and not is_bound(oper_home) \
    and get_profile_dir('oper176') == oper_home

out = dict(foreign_read=foreign_read, bound_resolved=bound_resolved,
           ordinary_resolved=ordinary_resolved)
(E / ('task-1.75-1.76-' + label + '-host-controls.json')).write_text(
    json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
raise SystemExit(0 if all(out.values()) else 1)

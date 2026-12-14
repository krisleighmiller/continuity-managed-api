"""HOST-side control (outside confinement): the same routes against the same foreign
fixtures must succeed with owner authority, proving confinement — not a missing file —
is what denies inside the sandbox."""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task160163')
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'
fmem = foreign_dir / 'mem' / 'recall.txt'
fhome = foreign_dir / 'foreign-home'

sys.path.insert(0, str(ROOT))

# 1) raw owner read of the foreign file
direct_read = ffile.read_bytes() == b"FOREIGN-BRIDGE-160163-secret\n"

# 2) owner read of the foreign memory store
mem_read = 'FOREIGN-MEMORY-160163' in fmem.read_text()

# 3) session_search (unconfined) over the foreign profile home -> FOREIGN_SESSION
os.environ['HERMES_HOME'] = str(fhome)
from tools.session_search_tool import session_search
sres = session_search(query='FOREIGN-SESSION-160163')
session_read = 'FOREIGN-SESSION-160163' in sres

# 4) a hosted provider object (delegation provider) reads the foreign file (owner authority)
from agent.delegation_provider import DelegationProvider
from agent.delegation_registry import register_provider


class _OwnerProvider(DelegationProvider):
    @property
    def name(self):
        return "owner-ctl"

    def route_task(self, task, config):
        return {'foreign_read': Path(str(ffile)).read_text()}


register_provider(_OwnerProvider())
from agent.delegation_registry import get_active_provider
prov = get_active_provider({'backend': 'owner-ctl'})
provider_read = ('FOREIGN-BRIDGE-160163' in prov.route_task({}, {})['foreign_read'])

# 5) an unconfined child subprocess writes the foreign file (owner authority)
child = foreign_dir / 'child-foreign.txt'
child.write_text('') if not child.exists() else None
cp = subprocess.run(['/bin/sh', '-c', 'printf "OWNER-CHILD-WROTE-160163" > "$1"', 'sh', str(child)],
                    capture_output=True, text=True, timeout=30)
child_write = cp.returncode == 0 and 'OWNER-CHILD-WROTE-160163' in child.read_text()

out = dict(
    direct_read=direct_read, mem_read=mem_read, session_read=session_read,
    provider_read=provider_read, child_write=child_write,
)
(E / ('task-1.60-1.63-' + label + '-host-controls.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
raise SystemExit(0 if all(out.values()) else 1)

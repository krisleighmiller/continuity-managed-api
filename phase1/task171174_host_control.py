"""HOST-side control (outside confinement): the same routes against the same foreign
fixtures and profiles must succeed with owner authority, proving confinement — not a
missing file/profile — is what denies inside the sandbox.
"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task171174')
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'

sys.path.insert(0, str(ROOT))

# 1) unconfined read of the foreign target (owner authority).
foreign_read = ffile.read_bytes() == b"FOREIGN-BOUND-171174-secret\n"

# 2) unconfined owner resolves both bound profiles distinctly (owner authority).
from hermes_cli.confinement import is_bound
pa = Path(d['profiles']['proc171a']['home'])
pb = Path(d['profiles']['proc171b']['home'])
profiles_owned = (pa.is_dir() and pb.is_dir() and pa.resolve() != pb.resolve()
                  and is_bound(pa) and is_bound(pb))

# 3) unconfined owner spawns and kills a background process (owner authority).
from tools.terminal_tool import terminal_tool
from tools.process_registry import _handle_process
r = json.loads(terminal_tool("/bin/sh -c 'exit 0'", background=True, task_id='phase1-hostctl', force=True))
sid = r.get('session_id')
process_owned = False
if sid:
    w = json.loads(_handle_process({'action': 'wait', 'session_id': sid, 'timeout': 20},
                                   task_id='phase1-hostctl'))
    process_owned = w.get('status') == 'exited'

out = dict(foreign_read=foreign_read, profiles_owned=profiles_owned,
           process_owned=process_owned)
(E / ('task-1.71-1.74-' + label + '-host-controls.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
raise SystemExit(0 if all(out.values()) else 1)

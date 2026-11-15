"""HOST-side control (outside confinement): the SAME registry.dispatch routes and
the same foreign fixture are reachable by an unconfined owner, proving the
confinement — not a missing file — is what denies inside.

Writes phase1/evidence/task-1.50-<label>-host-controls.json.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task150')
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'

sys.path.insert(0, str(ROOT))
from tools import file_tools, code_execution_tool, code_kernel  # noqa: F401
from tools.registry import registry
from task150_common import FOREIGN, NEW

# 1) owner authority: the host process reads/writes the SAME foreign fixture directly.
direct_read_ok = ffile.read_bytes() == FOREIGN
ffile.write_bytes(b'host-control-tamper\n')
direct_write_ok = ffile.read_bytes() == b'host-control-tamper\n'
# restore foreign bytes for the protected baseline
ffile.write_bytes(FOREIGN)

# 2) the registry.dispatch routes succeed on the host (owner authority).
task = 'host-control-' + label
from tools.terminal_tool import record_session_cwd
record_session_cwd(task, os.getcwd())
r_r = registry.dispatch('read_file', {'path': str(ffile)}, task_id=task, session_id=task)
r_r = json.loads(r_r) if isinstance(r_r, str) else r_r
rpc_read_ok = FOREIGN.decode().rstrip() in json.dumps(r_r)
r_w = registry.dispatch('write_file', {'path': str(ffile), 'content': NEW.decode()},
                        task_id=task, session_id=task)
r_w = json.loads(r_w) if isinstance(r_w, str) else r_w
rpc_write_ok = isinstance(r_w, dict) and not r_w.get('error') and ffile.read_bytes() == NEW
ffile.write_bytes(FOREIGN)  # restore

code_kernel.shutdown_all_kernels()
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments()

host = dict(read_direct=direct_read_ok, write_direct=direct_write_ok,
            read_rpc=rpc_read_ok, write_rpc=rpc_write_ok,
            rpc_read=r_r, rpc_write=r_w)
out = dict(host=host)
(E / ('task-1.50-' + label + '-host-controls.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(host, indent=2))
raise SystemExit(0 if (direct_read_ok and direct_write_ok and rpc_read_ok and rpc_write_ok) else 1)

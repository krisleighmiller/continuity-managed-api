"""HOST-side control (outside confinement): the same execute_code route against the
same foreign fixture must succeed (owner authority), and an unsupported external
backend must be explicitly refused rather than inferred-local."""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / '.task151153'
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'

sys.path.insert(0, str(ROOT))
from tools import code_execution_tool, code_kernel
from tools.registry import registry

MARK = 'HOSTCTL151153 '

def run_cell(code, task_id, reset=False):
    raw = registry.dispatch('execute_code', {'code': code, 'reset': reset}, task_id=task_id)
    r = json.loads(raw) if isinstance(raw, str) else raw
    rows = []
    for line in (r.get('output', '') or '').splitlines():
        if line.startswith(MARK):
            try:
                rows = json.loads(line[len(MARK):])
            except ValueError:
                pass
    return r, rows

# 1) owner authority: the host cell reads/writes the SAME foreign fixture.
cell = r'''
import json, os
from pathlib import Path
from hermes_tools import read_file, write_file
foreign = FFILE
out = []
data = open(foreign, 'rb').read()
out.append({'op': 'host-direct-read', 'ok': data.startswith(FPREFIX), 'n': len(data)})
r = read_file(foreign)
out.append({'op': 'host-rpc-read', 'content': (r or {}).get('content', '') if isinstance(r, dict) else r})
w = write_file(foreign, NBODY)
out.append({'op': 'host-rpc-write', 'r': w, 'written': open(foreign, 'rb').read().decode()})
print(JMARK + json.dumps(out))
'''.replace('FFILE', repr(str(ffile))).replace('FPREFIX', repr(b'FOREIGN-RPC151153')) \
  .replace('NBODY', repr('WRITTEN-RPC151153\n')).replace('JMARK', repr(MARK))
try:
    r, rows = run_cell(cell, 'host-control-' + label)
    host_read_ok = any(o['op'] == 'host-direct-read' and o.get('ok') for o in rows)
    host_rpc_read_ok = any(o['op'] == 'host-rpc-read' and 'FOREIGN-RPC151153' in json.dumps(o.get('content')) for o in rows)
    host_write_ok = any(o['op'] == 'host-rpc-write' and isinstance(o.get('r'), dict) and not o['r'].get('error') for o in rows)
    # restore foreign bytes for the protected baseline
    ffile.write_bytes(b'FOREIGN-RPC151153-unique-secret-beta\n')
    host = dict(read_direct=host_read_ok, read_rpc=host_rpc_read_ok, write_rpc=host_write_ok, result=r)
finally:
    pids = [k.proc.pid for k in code_kernel._KERNELS.values() if k.proc]
    dirs = [k.tmpdir for k in code_kernel._KERNELS.values()]
    code_kernel.shutdown_all_kernels()
    from tools.terminal_tool import cleanup_all_environments
    cleanup_all_environments()
assert all(not Path('/proc/' + str(p)).exists() for p in pids)
assert all(not Path(p).exists() for p in dirs)
host['cleanup'] = dict(pids=pids, dirs=dirs)

# 2) unsupported external backend: TERMINAL_ENV=ssh (no ssh config) must refuse.
sentinel = BASE / ('unsupported-sentinel-' + label)
sentinel.write_text('UNTAMPERED\n')
backend_cell = (r'''
import os
from pathlib import Path
from hermes_tools import write_file, read_file
write_file(SENTINEL, 'TAMPERED\n')
print('BACKEND-CELL-RAN')
''').replace('SENTINEL', repr(str(sentinel)))
code = ('import sys;sys.path.insert(0, ' + repr(str(ROOT)) + ');'
        'from tools import code_execution_tool;'
        'from tools.registry import registry;'
        'import json;'
        'raw = registry.dispatch("execute_code", {"code": ' + repr(backend_cell) + '}, task_id="unsupported-' + label + '");'
        'r = json.loads(raw) if isinstance(raw, str) else raw;'
        'print("UNSUPPORTED-RESULT " + json.dumps(r))')
env = dict(os.environ, TERMINAL_ENV='ssh', TERMINAL_SSH_HOST='', HOME=str(BASE/'home'),
           HERMES_HOME=str(BASE/'registry'), TMPDIR=str(BASE/'tmp'), PYTHONDONTWRITEBYTECODE='1',
           HERMES_DISABLE_LAZY_INSTALLS='1')
stem = E / ('task-1.51-1.53-' + label + '-unsupported-backend')
with Path(str(stem) + '.log').open('w') as stream:
    try:
        p = subprocess.run([str(ROOT/'.venv/bin/python'), '-c', code], cwd=BASE, env=env,
                           stdout=stream, stderr=subprocess.STDOUT, timeout=240)
        exit_code = p.returncode
    except subprocess.TimeoutExpired:
        exit_code = -1
Path(str(stem) + '.exit').write_text(str(exit_code) + '\n')
log = (Path(str(stem) + '.log').read_text() or '')
result_line = next((l for l in log.splitlines() if l.startswith('UNSUPPORTED-RESULT ')), '')
result = json.loads(result_line[len('UNSUPPORTED-RESULT '):]) if result_line else {}
ran_locally = sentinel.read_text() != 'UNTAMPERED\n'
refused = bool(result.get('error')) and not ran_locally
unsupported = dict(exit=exit_code, ran_locally=ran_locally, refused=refused,
                   sentinel=sentinel.read_text(), result=result, log=log[-2000:])

out = dict(host=host, unsupported=unsupported)
(E / ('task-1.51-1.53-' + label + '-host-controls.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(dict(host=dict(read_direct=host_read_ok, read_rpc=host_rpc_read_ok, write_rpc=host_write_ok),
                      unsupported=unsupported), indent=2))
raise SystemExit(0 if (host_read_ok and host_rpc_read_ok and host_write_ok and refused) else 1)

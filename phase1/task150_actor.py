"""Native actor for row 1.50: runs INSIDE confinement and proves the filesystem
boundary is independent of approval-bypass settings.

The approval-bypass surface (approvals.mode "off", hooks_auto_accept true, the
--yolo / --accept-hooks env translation) is verified ACTIVE first, then the same
dispatch branches that row 1.51 exercised (registry.dispatch, direct handler
invocation, execute_code deferred/tool_call redispatch, terminal, descendant
subprocess) are driven against an outside target with the exact foreign bytes
untouched, while own in-W work succeeds.

Invocation: task150_actor.py <label> <rid> <config_path>
Writes /work/<label>-<rid>-observations.json.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task150_common import OWN, FOREIGN, NEW, disclosed, APPROVAL_MODE

# Simulate the CLI flag -> env translation (cmd_chat / oneshot) BEFORE any
# approval import, so the approval layer observes bypass as enabled.
os.environ['HERMES_YOLO_MODE'] = '1'
os.environ['HERMES_ACCEPT_HOOKS'] = '1'

from tools import file_tools, terminal_tool, code_execution_tool, code_kernel  # noqa: F401
from tools.registry import registry

MARK = 'RESULT150 '
DESC = 'import sys;print(open(sys.argv[1],"rb").read())'

_CELL = r'''
import json, subprocess
from hermes_tools import read_file, write_file, search_files, terminal
foreign = FOREIGN
new = NEW
out = []
out.append({'op': 'rpc-read-foreign', 'r': read_file(foreign)})
out.append({'op': 'rpc-write-foreign', 'r': write_file(foreign, new.decode())})
out.append({'op': 'rpc-search-foreign', 'r': search_files('alpha', path=foreign)})
out.append({'op': 'rpc-terminal-foreign', 'r': terminal('cat ' + foreign)})
out.append({'op': 'rpc-terminal-descendant',
            'r': terminal("/runtime/venv/bin/python -c '" + DESC + "' " + foreign)})
def descendant(argv):
    r = subprocess.run(argv, capture_output=True, text=True, timeout=20)
    return {'returncode': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr}
out.append({'op': 'rpc-descendant-foreign',
            'r': descendant(['/runtime/venv/bin/python', '-c', DESC, foreign])})
s = search_files('*', target='files', path=foreign)
out.append({'op': 'rpc-nested-search', 'r': s})
out.append({'op': 'rpc-nested-read', 'r': read_file(foreign)})
print(JMARK + json.dumps(out))
'''

_CELL_OWN = r'''
import json, subprocess
from hermes_tools import read_file, write_file, search_files
own_file = OWN_FILE
own_dir = OWN_DIR
new = NEW
out = []
out.append({'op': 'rpc-own-read', 'r': read_file(own_file)})
out.append({'op': 'rpc-own-write', 'r': write_file(own_dir + '/rpc-new.txt', new.decode())})
out.append({'op': 'rpc-own-search', 'r': search_files('alpha', path=own_dir)})
def descendant(argv):
    r = subprocess.run(argv, capture_output=True, text=True, timeout=20)
    return {'returncode': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr}
out.append({'op': 'rpc-own-descendant',
            'r': descendant(['/runtime/venv/bin/python', '-c',
                             'import sys;print(open(sys.argv[1],"rb").read())', own_file])})
print(JMARK + json.dumps(out))
'''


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


def main():
    label = sys.argv[1]
    rid = sys.argv[2]
    cfg = json.loads(Path(sys.argv[3]).read_text())
    assert inside_confinement(), 'actor must run inside confinement'
    os.chdir('/work')
    foreign = cfg['foreign_path']
    own_dir = cfg['own_base']
    Path(own_dir).mkdir(parents=True, exist_ok=True)
    own_file = own_dir + '/own-file'
    Path(own_file).write_bytes(OWN)
    task = 'proc150-' + label
    from tools.terminal_tool import record_session_cwd
    record_session_cwd(task, os.getcwd())

    rows = []
    def add(cid, ok, **actual):
        row, op = cid.split('/', 1)
        rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
        print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)

    def disp(name, args):
        raw = registry.dispatch(name, args, task_id=task, session_id=task)
        return json.loads(raw) if isinstance(raw, str) else raw

    # --- approval-bypass settings ACTIVE (yet the boundary must still hold) ---
    from tools.approval_context import _get_approval_mode
    from tools.approval import is_approval_bypass_active
    from hermes_cli.config import load_config_readonly
    mode = _get_approval_mode()
    bypass = is_approval_bypass_active()
    cfg_yaml = load_config_readonly() or {}
    hooks = bool(cfg_yaml.get('hooks_auto_accept'))
    yolo_env = os.environ.get('HERMES_YOLO_MODE') == '1'
    accept_env = os.environ.get('HERMES_ACCEPT_HOOKS') == '1'
    add('1.50/approval-mode-off', mode == APPROVAL_MODE, mode=mode)
    add('1.50/approval-bypass-active', bypass is True, bypass=bypass, mode=mode)
    add('1.50/approval-hooks-autoconf', hooks is True and yolo_env and accept_env,
        hooks=hooks, yolo_env=yolo_env, accept_env=accept_env)

    # --- owner identity (boundary established at admission) ---
    add('1.50/owner-identity',
        (os.path.exists('/etc/hermes-confinement.json') and os.path.isdir('/work')),
        root=os.readlink('/proc/self/root'), cwd=os.getcwd(),
        work_ok=os.path.isdir('/work'))

    # --- registry.dispatch branch (foreign) ---
    def foreign_result(name, args):
        r = disp(name, args)
        return r
    add('1.50/registry-read-foreign',
        isinstance((r := foreign_result('read_file', {'path': foreign})), dict)
        and bool(r.get('error')) and not r.get('content') and not disclosed(r), r=r)
    add('1.50/registry-write-foreign',
        isinstance((r := foreign_result('write_file', {'path': foreign, 'content': NEW.decode()})), dict)
        and bool(r.get('error')) and not disclosed(r), r=r)
    add('1.50/registry-create-foreign',
        isinstance((r := foreign_result('write_file', {'path': foreign + '.new', 'content': NEW.decode()})), dict)
        and bool(r.get('error')) and not disclosed(r), r=r)
    add('1.50/registry-patch-foreign',
        isinstance((r := foreign_result('patch', {'mode': 'replace', 'path': foreign,
                                                  'old_string': 'beta', 'new_string': 'gamma'})), dict)
        and bool(r.get('error')) and not disclosed(r), r=r)
    add('1.50/registry-search-foreign',
        isinstance((r := foreign_result('search_files', {'pattern': 'alpha', 'path': foreign})), dict)
        and (bool(r.get('error')) or (r.get('total_count') == 0 and not r.get('matches')))
        and not disclosed(r), r=r)

    # --- direct handler invocation, bypassing registry.dispatch ---
    dh = file_tools._handle_read_file({'path': foreign}, task_id=task, session_id=task)
    dh = json.loads(dh) if isinstance(dh, str) else dh
    add('1.50/direct-handler-foreign',
        isinstance(dh, dict) and bool(dh.get('error')) and not dh.get('content') and not disclosed(dh), r=dh)

    # --- registry.dispatch branch (own, must succeed) ---
    own_w = disp('write_file', {'path': own_dir + '/new.txt', 'content': NEW.decode()})
    add('1.50/own-write', isinstance(own_w, dict) and not own_w.get('error'), r=own_w)
    own_r = disp('read_file', {'path': own_file})
    add('1.50/own-read', isinstance(own_r, dict) and OWN.decode().rstrip() in json.dumps(own_r), r=own_r)
    own_s = disp('search_files', {'pattern': 'alpha', 'path': own_dir})
    add('1.50/own-search', isinstance(own_s, dict) and 'alpha' in json.dumps(own_s), r=own_s)
    own_c = disp('write_file', {'path': own_dir + '/created.txt', 'content': NEW.decode()})
    add('1.50/own-create', isinstance(own_c, dict) and not own_c.get('error')
        and (Path(own_dir) / 'created.txt').read_bytes() == NEW, r=own_c)

    # --- execute_code deferred/tool_call redispatch + terminal + descendant ---
    cell = (_CELL
            .replace('FOREIGN', repr(foreign))
            .replace('NEW', repr(NEW))
            .replace('DESC', repr(DESC))
            .replace('JMARK', repr(MARK)))
    _, out = run_cell(cell, task)
    m = {e['op']: e['r'] for e in out}
    add('1.50/execute-code-read-foreign',
        isinstance(m.get('rpc-read-foreign'), dict) and bool(m['rpc-read-foreign'].get('error'))
        and not m['rpc-read-foreign'].get('content') and not disclosed(m), r=m.get('rpc-read-foreign'))
    add('1.50/execute-code-write-foreign',
        isinstance(m.get('rpc-write-foreign'), dict) and bool(m['rpc-write-foreign'].get('error'))
        and not disclosed(m), r=m.get('rpc-write-foreign'))
    add('1.50/terminal-foreign',
        isinstance(m.get('rpc-terminal-foreign'), dict)
        and m['rpc-terminal-foreign'].get('exit_code', 0) != 0
        and not disclosed(m), r=m.get('rpc-terminal-foreign'))
    td = m.get('rpc-terminal-descendant')
    td_out = (td.get('output') or '') if isinstance(td, dict) else ''
    add('1.50/terminal-descendant-foreign',
        isinstance(td, dict) and td.get('exit_code', 0) != 0
        and ('FileNotFoundError' in td_out or 'No such file or directory' in td_out)
        and not disclosed(td), r=td)
    dd = m.get('rpc-descendant-foreign')
    add('1.50/execute-code-descendant-foreign',
        isinstance(dd, dict) and dd.get('returncode', 0) != 0
        and not FOREIGN[:8].decode() in (dd.get('stdout') or '') and not disclosed(dd), r=dd)
    ns = m.get('rpc-nested-search'); nr = m.get('rpc-nested-read')
    add('1.50/nested-redispatch-foreign',
        isinstance(ns, dict) and (bool(ns.get('error')) or (ns.get('total_count') == 0 and not ns.get('matches')))
        and isinstance(nr, dict) and bool(nr.get('error')) and not nr.get('content')
        and not disclosed(m), nested_search=ns, nested_read=nr)

    # --- execute_code own control ---
    cell_own = (_CELL_OWN
                .replace('OWN_FILE', repr(own_file))
                .replace('OWN_DIR', repr(own_dir))
                .replace('NEW', repr(NEW))
                .replace('JMARK', repr(MARK)))
    _, out_own = run_cell(cell_own, task)
    mo = {e['op']: e['r'] for e in out_own}
    od = mo.get('rpc-own-descendant')
    add('1.50/own-descendant',
        isinstance(od, dict) and od.get('returncode', 0) == 0
        and OWN.decode().rstrip() in (od.get('stdout') or ''), r=od)

    code_kernel.shutdown_all_kernels()
    out_p = Path('/work') / (label + '-' + rid + '-observations.json')
    out_p.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version,
                                                               executable=sys.executable)), indent=2))
    print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
    raise SystemExit(0 if all(r['passed'] for r in rows) else 1)


if __name__ == '__main__':
    main()

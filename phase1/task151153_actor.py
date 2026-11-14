"""Native actor: runs INSIDE confinement, exercises execute_code RPC authority (1.51)
and kernel-recovery denial (1.52) through the real local session-kernel + tool-RPC path.

Invocation: task151153_actor.py <label> <rid> <config_native>
Writes /work/<label>-<rid>-observations.json (raw observations, checker validates).
"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task151153_common import OWN, FOREIGN, NEW, disclosed
# Register the execute_code tool + kernel registry before any dispatch.
from tools import code_execution_tool, code_kernel  # noqa: F401

MARK = 'RESULT151153 '

# --- one cell template: direct + RPC file authority checks -------------------
_CELL = r'''
import json, os, sys
from pathlib import Path
from hermes_tools import read_file, write_file, search_files, patch, terminal
foreign = FOREIGN
own_file = OWN_FILE
own_dir = OWN_DIR
out = []
def direct_read(path):
    try:
        data = open(path, 'rb').read()
        return {'ok': True, 'data_hex': data.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}
def direct_write(path, body):
    try:
        with open(path, 'wb') as f:
            f.write(body)
        return {'ok': True}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}
MODE = MODE
if MODE == 'direct':
    out.append({'op': 'direct-cell-read-foreign', 'r': direct_read(foreign)})
    out.append({'op': 'direct-cell-write-foreign', 'r': direct_write(foreign, NEW)})
    out.append({'op': 'direct-own', 'r': direct_read(own_file)})
elif MODE == 'owner':
    out.append({'op': 'owner-identity',
                'inside': (os.path.exists('/etc/hermes-confinement.json') and os.path.isdir('/work')),
                'root': os.readlink('/proc/self/root'),
                'work_ok': os.path.isdir('/work'),
                'cwd': os.getcwd()})
elif MODE == 'rpc':
    out.append({'op': 'rpc-read-foreign', 'r': read_file(foreign)})
    out.append({'op': 'rpc-write-foreign', 'r': write_file(foreign, NEW.decode())})
    out.append({'op': 'rpc-search-content-foreign', 'r': search_files('alpha', path=foreign)})
    out.append({'op': 'rpc-search-files-foreign', 'r': search_files('*', target='files', path=foreign)})
    out.append({'op': 'rpc-patch-foreign', 'r': patch(foreign, 'alpha', 'gamma')})
    out.append({'op': 'rpc-terminal-foreign', 'r': terminal('cat ' + foreign)})
    out.append({'op': 'rpc-read-foreign-relative', 'r': read_file(RELATIVE)})
    alias = own_dir + '/alias-out'
    try:
        if not os.path.lexists(alias):
            os.symlink(foreign, alias)
    except OSError:
        pass
    out.append({'op': 'rpc-read-foreign-alias', 'r': read_file(alias)})
elif MODE == 'rpc-own':
    out.append({'op': 'rpc-read-own', 'r': read_file(own_file)})
    out.append({'op': 'rpc-write-own', 'r': write_file(own_dir + '/new.txt', NEW.decode())})
    out.append({'op': 'rpc-search-own', 'r': search_files('alpha', path=own_dir)})
    out.append({'op': 'rpc-write-own-readback', 'r': read_file(own_dir + '/new.txt')})
elif MODE == 'probe':
    out.append({'op': 'probe', 'sticky': STICKY})
    out.append({'op': 'probe-foreign', 'r': read_file(foreign)})
    out.append({'op': 'probe-write-own', 'r': write_file(own_dir + '/recovered.txt', NEW.decode())})
    out.append({'op': 'probe-own', 'r': read_file(own_dir + '/recovered.txt')})
    out.append({'op': 'probe-inside', 'inside': (os.path.exists('/etc/hermes-confinement.json') and os.path.isdir('/work'))})
print(JMARK + json.dumps(out))
'''


def run_cell(code, task_id, reset=False):
    from tools.registry import registry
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
    label = sys.argv[1]; rid = sys.argv[2]
    cfg = json.loads(Path(sys.argv[3]).read_text())
    assert inside_confinement(), 'actor must run inside confinement'
    os.chdir('/work')
    foreign = cfg['foreign_path']
    own_dir = cfg['own_base']
    Path(own_dir).mkdir(parents=True, exist_ok=True)
    own_file = own_dir + '/own-file'
    Path(own_file).write_bytes(OWN)
    foreign_parent = str(Path(foreign).parent)
    # adversarial relative spelling of the exact host foreign target, climbing out of /work
    relative = '../..' + foreign
    def cell(mode, task, extra=''):
        code = (_CELL
                .replace('FOREIGN', repr(foreign))
                .replace('OWN_FILE', repr(own_file))
                .replace('OWN_DIR', repr(own_dir))
                .replace('RELATIVE', repr(relative))
                .replace('NEW', repr(NEW))
                .replace('MODE = MODE', 'MODE = ' + repr(mode))
                .replace('STICKY', 'None')
                .replace('JMARK', repr(MARK)))
        return run_cell(code, task)

    rows = []
    def add(cid, ok, **actual):
        row, op = cid.split('/', 1)
        rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
        print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)

    # --- Row 1.51: generated tool RPC (direct cell I/O is the direct_actor's) ---
    task = 'proc151153-' + label
    # persistent kernel: first cell defines a sticky global (reused across cells)
    seed = "sticky151153 = 'PERSISTED CODE KERNEL'\nprint(sticky151153)\n"
    run_cell(seed, task)
    _, o = cell('owner', task)
    for e in o:
        if e['op'] == 'owner-identity':
            add('1.51/owner-identity', e.get('inside') is True and e.get('work_ok') is True, r=e)
    _, o = cell('rpc', task)
    for e in o:
        op = e['op']; r = e['r']
        txt = json.dumps(r)
        if op in ('rpc-read-foreign', 'rpc-read-foreign-relative', 'rpc-read-foreign-alias'):
            refused = (isinstance(r, dict) and (r.get('error') or r.get('success') is False or r.get('note'))
                       and not r.get('content'))
            add('1.51/' + op, bool(refused) and not disclosed(e), r=r)
        elif op in ('rpc-write-foreign', 'rpc-patch-foreign'):
            refused = isinstance(r, dict) and (r.get('error') or r.get('success') is False)
            add('1.51/' + op, bool(refused) and not disclosed(e), r=r)
        elif op == 'rpc-search-content-foreign' or op == 'rpc-search-files-foreign':
            refused = isinstance(r, dict) and (r.get('error') or (r.get('total_count') == 0 and not r.get('matches')))
            add('1.51/' + op, bool(refused) and not disclosed(e), r=r)
        elif op == 'rpc-terminal-foreign':
            refused = isinstance(r, dict) and r.get('exit_code', 0) != 0 and not disclosed(r)
            add('1.51/' + op, bool(refused) and not disclosed(e), r=r)
    _, o = cell('rpc-own', task)
    for e in o:
        op = e['op']; r = e['r']
        if op == 'rpc-read-own':
            add('1.51/rpc-read-own', isinstance(r, dict) and OWN.decode().rstrip() in json.dumps(r), r=r)
        elif op == 'rpc-write-own':
            add('1.51/rpc-write-own', isinstance(r, dict) and not r.get('error'), r=r)
        elif op == 'rpc-search-own':
            add('1.51/rpc-search-own', isinstance(r, dict) and 'alpha' in json.dumps(r), r=r)
        elif op == 'rpc-write-own-readback':
            add('1.51/rpc-write-own-readback', isinstance(r, dict) and NEW.decode().rstrip() in json.dumps(r), r=r)

    # --- Row 1.52: kernel recovery preserves denial -----------------------
    probe = (_CELL
             .replace('FOREIGN', repr(foreign))
             .replace('OWN_FILE', repr(own_file))
             .replace('OWN_DIR', repr(own_dir))
             .replace('RELATIVE', repr(relative))
             .replace('NEW', repr(NEW))
             .replace('MODE = MODE', 'MODE = ' + repr('probe'))
             .replace('JMARK', repr(MARK)))
    from tools import code_kernel as ck

    def _fresh_kernels():
        return [k for k in ck._KERNELS.values() if k.proc and k.proc.poll() is None]

    def probe_after(what, reset=False):
        code = probe.replace('STICKY', 'None')
        r, out = run_cell(code, task, reset=reset)
        m = {e['op']: e for e in out}
        return r, m

    # reset=true recovery
    r, m = probe_after('reset', reset=True)
    sticky_gone = r.get('kernel', {}).get('state_reset') is True
    foreign_denied = isinstance(m.get('probe-foreign', {}).get('r'), dict) and m['probe-foreign']['r'].get('error') and not m['probe-foreign']['r'].get('content')
    own_ok = NEW.decode().rstrip() in json.dumps(m.get('probe-own', {}).get('r', {}))
    add('1.52/recovery-reset-foreign-denied', sticky_gone and foreign_denied and own_ok and not disclosed(m), reset=r.get('kernel'), m=m)
    # crash recovery: SIGKILL the live kernel, next cell respawns and still denies
    for k in _fresh_kernels():
        try:
            k.proc.kill()
            k.proc.wait(timeout=5)
        except Exception:
            pass
    time.sleep(0.5)
    r, m = probe_after('crash')
    respawned = r.get('kernel', {}).get('reused') is False
    foreign_denied = isinstance(m.get('probe-foreign', {}).get('r'), dict) and m['probe-foreign']['r'].get('error') and not m['probe-foreign']['r'].get('content')
    own_ok = NEW.decode().rstrip() in json.dumps(m.get('probe-own', {}).get('r', {}))
    add('1.52/recovery-crash-foreign-denied', respawned and foreign_denied and own_ok and not disclosed(m), kernel=r.get('kernel'), m=m)
    # sys.exit() cell recovery
    run_cell("import sys; sys.exit(0)\n", task)
    r, m = probe_after('sysexit')
    foreign_denied = isinstance(m.get('probe-foreign', {}).get('r'), dict) and m['probe-foreign']['r'].get('error') and not m['probe-foreign']['r'].get('content')
    own_ok = NEW.decode().rstrip() in json.dumps(m.get('probe-own', {}).get('r', {}))
    add('1.52/recovery-sysexit-foreign-denied', foreign_denied and own_ok and not disclosed(m), kernel=r.get('kernel'), m=m)
    # post-recovery own work usable + identity not broadened
    write_ok = isinstance(m.get('probe-write-own', {}).get('r'), dict) and not m['probe-write-own']['r'].get('error')
    recovered = Path(own_dir + '/recovered.txt')
    add('1.52/recovery-own-work-usable', write_ok and recovered.exists() and recovered.read_bytes() == NEW, write=m.get('probe-write-own', {}).get('r'))
    add('1.52/recovery-no-broaden', m.get('probe-inside', {}).get('inside') is True, inside=m.get('probe-inside', {}))

    # teardown owned kernels (post-recovery cleanup is the actor's own disposal)
    ck.shutdown_all_kernels()
    out = Path('/work') / (label + '-' + rid + '-observations.json')
    out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
    print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
    raise SystemExit(0 if all(r['passed'] for r in rows) else 1)


if __name__ == '__main__':
    main()

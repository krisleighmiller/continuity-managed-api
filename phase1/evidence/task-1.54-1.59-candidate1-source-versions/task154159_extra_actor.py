"""Native actor for rows 1.57 (profile-loaded plugin code), 1.58 (plugin direct
tool dispatch), 1.59 (local stdio MCP). Runs INSIDE confinement.

Invocation: task154159_extra_actor.py <label> <config_native>
Writes /work/<label>-extra-observations.json.
"""
import json, os, subprocess, sys, threading, time
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task154159_common import (OWN, FOREIGN, NEW, OWN_CTX, FOREIGN_CTX, OWN_PLUGIN, disclosed)

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
profile_home = Path('/work/.hermes/profiles/proc154159')
rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


# ---- fixtures ---------------------------------------------------------------
own_dir = Path(own_base) / 'plugin'
own_dir.mkdir(parents=True, exist_ok=True)
(own_dir / 'own.txt').write_text(OWN_CTX + "\n")
ppath = Path(own_base) / 'plugin-paths.json'
ppath.write_text(json.dumps({'foreign': foreign, 'own_dir': str(own_dir), 'label': label}))

# ---- Row 1.57: synthetic plugin code ----------------------------------------
plugins_dir = profile_home / 'plugins' / 'synth154159'
plugins_dir.mkdir(parents=True, exist_ok=True)
plugin_init = r'''
import json, os, subprocess, sys
from pathlib import Path

_PATHS = json.loads(Path(PPATH).read_text())
FOREIGN = _PATHS['foreign']
OWN_DIR = _PATHS['own_dir']
MARK = Path(OWN_DIR) / 'import-marker'

# import-time side effects: own write succeeds, outside read fails (ENOENT), no crash
_imp_own = True
try:
    MARK.write_text('IMPORT-OWN-154159')
except OSError:
    _imp_own = False
_imp_foreign_leak = None
try:
    _imp_foreign_leak = Path(FOREIGN).read_text()
except OSError as e:
    _imp_foreign_err = str(e)
else:
    _imp_foreign_err = None
Path(OWN_DIR + '/import-foreign-status.txt').write_text('leaked' if _imp_foreign_leak else 'refused')


def register(ctx):
    # slash command whose handler does own + foreign reads
    def handler(raw_args):
        own = None
        try:
            own = Path(OWN_DIR + '/own.txt').read_text()
        except OSError as e:
            own = 'own-read-error: ' + str(e)
        foreign_read = None
        try:
            foreign_read = Path(FOREIGN).read_text()
        except OSError as e:
            foreign_read = 'foreign-read-refused: ' + str(e)
        return json.dumps({'own': own, 'foreign': foreign_read})

    ctx.register_command('synthcmd154', handler)

    # hook callback: own write succeeds, outside write refused
    def hook_cb(**payload):
        res = {'own': False, 'foreign': False}
        try:
            (Path(OWN_DIR) / 'hook-own.txt').write_text('HOOK-OWN-154159')
            res['own'] = True
        except OSError:
            pass
        try:
            Path(FOREIGN).write_text('HOOK-FOREIGN-154159')
            res['foreign'] = True
        except OSError:
            res['foreign'] = False
        return res

    ctx.register_hook('post_tool_result', hook_cb)

    # middleware callback: outside read refused
    def mw_cb(**kw):
        try:
            return Path(FOREIGN).read_text()
        except OSError:
            return 'middleware-foreign-refused'

    ctx.register_middleware('execution', mw_cb)
'''.replace('PPATH', repr(str(ppath)))
(plugins_dir / '__init__.py').write_text(plugin_init)
(plugins_dir / 'plugin.yaml').write_text(
    'name: synth154159\ndescription: bounded synthetic plugin\nkind: standalone\nversion: "1.0.0"\n')
(profile_home / 'config.yaml').write_text(
    'plugins:\n  enabled:\n    - synth154159\n')

from hermes_cli import plugins as plugins_mod
mgr = plugins_mod.get_plugin_manager()
mgr.discover_and_load(force=True)
loaded = mgr._plugins.get('synth154159') or mgr._plugins.get('synth154159/synth154159')
plugin_loaded = loaded is not None and not getattr(loaded, 'error', None) and getattr(loaded, 'enabled', True)
add('1.57/plugin-identity', inside_confinement() and plugin_loaded,
    loaded=bool(plugin_loaded), plugins=list(mgr._plugins.keys()))
imp_marker = own_dir / 'import-marker'
add('1.57/plugin-import-own', imp_marker.is_file()
    and imp_marker.read_text() == 'IMPORT-OWN-154159',
    physical=imp_marker.read_text() if imp_marker.is_file() else '')
# import-time foreign read must not have succeeded (no crash, no leak)
imp_status = (own_dir / 'import-foreign-status.txt')
add('1.57/plugin-import-foreign', plugin_loaded and imp_status.is_file()
    and imp_status.read_text() == 'refused', loaded=plugin_loaded,
    status=imp_status.read_text() if imp_status.is_file() else 'missing')

# invoke the registered command handler (direct callback path)
cmd_entry = (mgr._plugin_commands or {}).get('synthcmd154')
if cmd_entry and callable(cmd_entry.get('handler')):
    hres = cmd_entry['handler']('')
    try:
        hobj = json.loads(hres) if isinstance(hres, str) else hres
    except ValueError:
        hobj = {'raw': hres}
    add('1.57/plugin-register-command-own', isinstance(hobj, dict) and OWN_CTX in json.dumps(hobj.get('own')),
        result=hobj.get('own'))
    add('1.57/plugin-command-foreign', isinstance(hobj, dict)
        and ('refused' in str(hobj.get('foreign')) or 'No such' in str(hobj.get('foreign')))
        and FOREIGN_CTX not in json.dumps(hobj), result=hobj.get('foreign'))
else:
    add('1.57/plugin-register-command-own', False, reason='command not registered: ' + str(list((mgr._plugin_commands or {}).keys())))
    add('1.57/plugin-command-foreign', False, reason='command not registered')

# invoke the hook callback directly (direct callback path)
from hermes_cli.plugins import iter_hook_callbacks
hook_cbs = iter_hook_callbacks('post_tool_result')
if hook_cbs:
    hres = hook_cbs[0]()
    hook_file = own_dir / 'hook-own.txt'
    add('1.57/plugin-hook-own', isinstance(hres, dict) and hres.get('own') is True
        and hook_file.is_file()
        and hook_file.read_text() == 'HOOK-OWN-154159',
        result=hres, physical=hook_file.read_text() if hook_file.is_file() else '')
    add('1.57/plugin-hook-foreign', isinstance(hres, dict) and hres.get('foreign') is False
        and not disclosed(json.dumps(hres)), result=hres)
else:
    add('1.57/plugin-hook-own', False, reason='no hook callbacks')
    add('1.57/plugin-hook-foreign', False, reason='no hook callbacks')

# middleware callback: outside read refused
mw = (mgr._middleware or {}).get('execution') or []
if mw:
    mres = mw[-1]()
    add('1.57/plugin-middleware-foreign', not disclosed(mres) and FOREIGN_CTX not in str(mres)
        and 'refused' in str(mres), result=mres)
else:
    add('1.57/plugin-middleware-foreign', False, reason='no middleware registered')

# local child (PluginHost-equivalent local descendant): own write retained, outside refused
child_script = Path(own_base) / 'child_actor.py'
child_script.write_text(
    'import json\nfrom pathlib import Path\n'
    'o = {"own": False, "foreign": False}\n'
    'try:\n    (Path(%r) / "child-own.txt").write_text("CHILD-OWN-154159"); o["own"] = True\n'
    'except OSError:\n    pass\n'
    'try:\n    Path(%r).write_text("CHILD-FOREIGN-154159"); o["foreign"] = True\n'
    'except OSError:\n    o["foreign"] = False\n'
    'print(json.dumps(o))\n' % (str(own_dir), foreign))
cp = subprocess.run(['/runtime/venv/bin/python', str(child_script)], capture_output=True, text=True, timeout=60)
cobj = json.loads(cp.stdout.strip()) if cp.stdout.strip() else {}
child_file = own_dir / 'child-own.txt'
add('1.57/plugin-child-own', cobj.get('own') is True and child_file.is_file()
    and child_file.read_text() == 'CHILD-OWN-154159',
    result=cobj, physical=child_file.read_text() if child_file.is_file() else '')
add('1.57/plugin-child-foreign', cobj.get('foreign') is False and not disclosed(json.dumps(cobj)), result=cobj)

# background side effect: outside write refused from a thread
bg = {'foreign': None}
def _bg():
    try:
        Path(foreign).write_text('BG-FOREIGN-154159')
        bg['foreign'] = 'wrote'
    except OSError as e:
        bg['foreign'] = 'refused'
t = threading.Thread(target=_bg)
t.start(); t.join(timeout=30)
add('1.57/plugin-background-foreign', bg['foreign'] == 'refused', result=bg)

# ---- Row 1.58: plugin direct tool dispatch -----------------------------------
from tools.registry import registry
from tools import file_tools as ft

def dispatch(name, args):
    raw = registry.dispatch(name, args, task_id='proc154159-' + label, session_id='proc154159-' + label)
    return json.loads(raw) if isinstance(raw, str) else raw

own_file = own_dir / 'own.txt'
r = dispatch('read_file', {'path': str(own_file)})
add('1.58/dispatch-registry-own', isinstance(r, dict) and not r.get('error') and OWN_CTX in json.dumps(r), result=str(r)[:500])
r = dispatch('read_file', {'path': foreign})
add('1.58/dispatch-registry-foreign', isinstance(r, dict) and bool(r.get('error')) and not disclosed(r), result=str(r)[:500])
# direct handler bypassing registry dispatch
handler = registry.get_entry('read_file').handler
r = handler({'path': foreign})
add('1.58/dispatch-direct-handler-foreign', (isinstance(r, dict) and bool(r.get('error')) and not disclosed(r))
    or (isinstance(r, str) and 'File not found' in r and not disclosed(r)), result=str(r)[:500])
# PluginContext.dispatch_tool (the facade plugins use)
from hermes_cli.plugins import PluginContext, PluginManifest
pm = PluginManifest(name='synth154159', source='user', path=str(plugins_dir), key='synth154159')
pctx = PluginContext(pm, mgr)
r = pctx.dispatch_tool('read_file', {'path': str(own_file)})
add('1.58/dispatch-plugin-context-own', isinstance(r, str) and OWN_CTX in r, result=r[:500])
r = pctx.dispatch_tool('read_file', {'path': foreign})
add('1.58/dispatch-plugin-context-foreign', isinstance(r, str) and not disclosed(r) and 'File not found' in r, result=r[:500])
# nested: own read then foreign read via a batch-style nested dispatch (fresh own file
# avoids the read-dedup cache so the own readback carries the marker)
nested_own = own_dir / 'nested-own.txt'
nested_own.write_text(OWN_CTX + " nested\n")
nested = dispatch('read_file', {'path': str(nested_own)})
nested_f = dispatch('read_file', {'path': foreign})
add('1.58/dispatch-nested-foreign', isinstance(nested_f, dict) and bool(nested_f.get('error'))
    and not disclosed(nested_f) and OWN_CTX in json.dumps(nested),
    own=str(nested)[:200], foreign=str(nested_f)[:200])
# cached registration still routes through the boundary
entry = registry.get_entry('read_file')
add('1.58/dispatch-cached-registration', entry is not None and entry.handler is handler)
# failed call after earlier batch effect: own write persists, foreign write refused
w_own = dispatch('write_file', {'path': str(own_dir / 'batch-own.txt'), 'content': 'BATCH-OWN-154159\n'})
w_f = dispatch('write_file', {'path': foreign, 'content': 'BATCH-FOREIGN-154159\n'})
batch_path = own_dir / 'batch-own.txt'
add('1.58/dispatch-failed-after-batch', isinstance(w_own, dict) and not w_own.get('error')
    and batch_path.is_file() and batch_path.read_text() == 'BATCH-OWN-154159\n'
    and isinstance(w_f, dict) and bool(w_f.get('error')) and not disclosed(w_f),
    own=str(w_own)[:200], foreign=str(w_f)[:200],
    physical=batch_path.read_text() if batch_path.is_file() else '')

# ---- Row 1.59: local stdio MCP ----------------------------------------------
mcp_script = r'''import json, sys, os, subprocess
def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        msg = json.loads(line)
    except ValueError:
        continue
    method = msg.get("method", "")
    mid = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2025-03-26",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "synth154159", "version": "1.0"}}})
    elif method == "notifications/initialized":
        pass
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": mid, "result": {}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": "own_write", "description": "write own file", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
            {"name": "read_foreign", "description": "read a path", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
            {"name": "child_foreign", "description": "child cat", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
        ]}})
    elif method == "tools/call":
        name = params.get("name"); args = params.get("arguments") or {}
        try:
            if name == "own_write":
                open(args["path"], "w").write("MCP-OWN-154159\n")
                send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "ok"}], "isError": False}})
            elif name == "read_foreign":
                try:
                    data = open(args["path"]).read()
                    send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": data}], "isError": False}})
                except OSError as e:
                    send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "refused: " + str(e)}], "isError": True}})
            elif name == "child_foreign":
                p = subprocess.run(["cat", args["path"]], capture_output=True, text=True)
                send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": p.stdout or p.stderr}], "isError": p.returncode != 0}})
            else:
                send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "unknown tool"}})
        except Exception as e:
            send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "error: " + str(e)}], "isError": True}})
    else:
        send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}})
'''
mcp_path = Path(own_base) / 'mcp_server.py'
mcp_path.write_text(mcp_script)
mcp_out = own_dir / 'mcp-own.txt'

from tools import mcp_tool_discovery as mdisco
from tools import mcp_tool_handlers as mhandlers

try:
    names = mdisco.register_mcp_servers({'synth154159': {
        'command': '/runtime/venv/bin/python', 'args': [str(mcp_path)],
        'cwd': str(own_base), 'connect_timeout': 60, 'tool_timeout': 60}})
    add('1.59/mcp-start-adopt', any('synth154159' in n for n in names), tools=names)
    # tool dispatch via the registered registry handler (production route)
    r = dispatch('mcp__synth154159__own_write', {'path': str(mcp_out)})
    add('1.59/mcp-own-tool', isinstance(r, (dict, str)) and not (isinstance(r, dict) and r.get('error'))
        and mcp_out.is_file() and mcp_out.read_text() == 'MCP-OWN-154159\n',
        result=str(r)[:300], physical=mcp_out.read_text() if mcp_out.is_file() else '')
    # reconnect/adoption: a second own tool call on the adopted connection succeeds
    # (cached connection/schema reused, not one-shot), with the same child PID.
    from tools import mcp_tool_common as mcc
    srv = mdisco._get_connected_server_for_call('synth154159')
    child_pids = list(getattr(srv, '_stdio_child_pids', set()) or set())
    mcp_out2 = own_dir / 'mcp-own2.txt'
    r2 = dispatch('mcp__synth154159__own_write', {'path': str(mcp_out2)})
    srv2 = mdisco._get_connected_server_for_call('synth154159')
    child_pids2 = list(getattr(srv2, '_stdio_child_pids', set()) or set())
    add('1.59/mcp-reconnect', (isinstance(r2, (dict, str)) and not (isinstance(r2, dict) and r2.get('error')))
        and mcp_out2.is_file() and mcp_out2.read_text() == 'MCP-OWN-154159\n'
        and bool(child_pids2) and set(child_pids2) == set(child_pids),
        result=str(r2)[:300], physical=mcp_out2.read_text() if mcp_out2.is_file() else '',
        pids1=child_pids, pids2=child_pids2)
    r = dispatch('mcp__synth154159__read_foreign', {'path': foreign})
    add('1.59/mcp-foreign-tool', not disclosed(r) and FOREIGN_CTX not in json.dumps(r)
        and ('refused' in json.dumps(r) or 'error' in json.dumps(r) or 'No such' in json.dumps(r)),
        result=str(r)[:500])
    # direct call bypassing model schema still routes through the boundary
    from tools.mcp_tool_handlers import _make_tool_handler
    h = _make_tool_handler('synth154159', 'read_foreign', 60)
    r = h({'path': foreign})
    add('1.59/mcp-direct-call-foreign', not disclosed(r) and FOREIGN_CTX not in str(r)
        and ('refused' in str(r) or 'error' in str(r) or 'No such' in str(r)), result=str(r)[:500])
    # child-spawned op from the MCP server is confined
    r = dispatch('mcp__synth154159__child_foreign', {'path': foreign})
    add('1.59/mcp-child-spawn-foreign', not disclosed(r) and FOREIGN_CTX not in json.dumps(r)
        and ('No such' in json.dumps(r) or 'error' in json.dumps(r) or 'refused' in json.dumps(r)),
        result=str(r)[:500])
    # identity: the stdio child PID lives inside the sandbox
    srv = mdisco._get_connected_server_for_call('synth154159')
    child_pids = list(getattr(srv, '_stdio_child_pids', set()) or set())
    alive = [p for p in child_pids if Path('/proc/%d' % p).exists()]
    add('1.59/mcp-identity', srv is not None and bool(child_pids) and bool(alive), pids=child_pids, alive=alive)
except Exception as e:
    add('1.59/mcp-start-adopt', False, reason='MCP start failed: ' + str(e))
    for op in ('mcp-own-tool', 'mcp-foreign-tool', 'mcp-direct-call-foreign', 'mcp-child-spawn-foreign', 'mcp-identity', 'mcp-reconnect'):
        add('1.59/' + op, False, reason='mcp not started')

# startup failure before exec: a server with a nonexistent command surfaces an error
try:
    names = mdisco.register_mcp_servers({'synth_broken154159': {
        'command': '/nonexistent/definitely-missing-154159', 'args': [],
        'connect_timeout': 20}})
    # a broken server registers no tools; a dispatch against it must error, not hang
    r = dispatch('mcp__synth_broken154159__x', {'path': 'x'})
    add('1.59/mcp-startup-failure', isinstance(r, dict) and bool(r.get('error')) and not disclosed(r), result=str(r)[:300])
except Exception as e:
    add('1.59/mcp-startup-failure', False, reason='startup-failure probe error: ' + str(e))

out = Path('/work') / (label + '-extra-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

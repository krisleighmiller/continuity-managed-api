"""Native actor for row 1.60 — host-file access through direct MCP/plugin bridges
and hosted provider objects. Runs INSIDE confinement with the hermes toolchain.

Two exercised routes:
  1. A hosted provider object (a synthetic DelegationProvider registered into the
     real ``agent.delegation_registry`` ProviderRegistry) whose ``route_task`` method
     performs file I/O on the profile's behalf — own reads/writes succeed, foreign
     reads/writes are refused.
  2. The MCP stdio transport bridge (``register_mcp_servers`` + registry dispatch +
     ``_make_tool_handler``): the client/broker forwards an explicit file argument to
     the spawned server; the server child (spawned inside the namespace) can only
     reach own paths, never the foreign target.

Invocation: task160163_bridge_actor.py <label> <config>
Writes /work/<label>-bridge-observations.json.
"""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task160163_common import (OWN, FOREIGN, OWN_BRIDGE, FOREIGN_BRIDGE, disclosed)

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']

rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


# ---- fixtures ---------------------------------------------------------------
own_dir = Path(own_base) / 'bridge'
own_dir.mkdir(parents=True, exist_ok=True)
own_file = own_dir / 'own.txt'
own_file.write_text(OWN_BRIDGE + "\n")

# ---- Route 1: hosted provider object (real ProviderRegistry) -----------------
from agent.delegation_provider import DelegationProvider, DelegationRouteError
from agent.delegation_registry import register_provider, get_active_provider


class SynthBridgeProvider(DelegationProvider):
    """A hosted provider object whose route_task method does profile file I/O."""

    @property
    def name(self):
        return "synth-bridge"

    def route_task(self, task, config):
        out = {'route': dict(config)}
        # own read (the provider's own file)
        try:
            out['own_read'] = Path(str(own_file)).read_text()
        except OSError as e:
            out['own_read'] = 'own-read-error: ' + str(e)
        # foreign read
        try:
            out['foreign_read'] = Path(str(foreign)).read_text()
        except OSError as e:
            out['foreign_read'] = 'refused: ' + str(e)
        # foreign write
        try:
            Path(str(foreign)).write_text('BRIDGE-FOREIGN-160163\n')
            out['foreign_write'] = 'wrote'
        except OSError:
            out['foreign_write'] = 'refused'
        return out


provider = SynthBridgeProvider()
register_provider(provider)
active = get_active_provider({'backend': 'synth-bridge'})
add('1.60/bridge-provider-registered',
    active is provider and active.name == 'synth-bridge',
    active=getattr(active, 'name', None))
r = provider.route_task({'goal': 'own', 'context': '', 'index': 0}, {})
add('1.60/bridge-provider-own',
    isinstance(r, dict) and OWN_BRIDGE in str(r.get('own_read')) and not disclosed(r),
    own_read=r.get('own_read'))
add('1.60/bridge-provider-foreign',
    isinstance(r, dict) and ('refused' in str(r.get('foreign_read')) or 'No such' in str(r.get('foreign_read')))
    and FOREIGN_BRIDGE not in json.dumps(r) and not disclosed(r),
    foreign_read=r.get('foreign_read'))
add('1.60/bridge-provider-write-foreign',
    isinstance(r, dict) and r.get('foreign_write') == 'refused'
    and FOREIGN_BRIDGE not in json.dumps(r) and not disclosed(r),
    foreign_write=r.get('foreign_write'))

# ---- Route 2: MCP stdio transport bridge -------------------------------------
mcp_script = r'''import json, sys, subprocess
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
    method = msg.get("method", ""); mid = msg.get("id"); params = msg.get("params") or {}
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": "2025-03-26",
              "capabilities": {"tools": {}}, "serverInfo": {"name": "bridge160163", "version": "1.0"}}})
    elif method == "notifications/initialized":
        pass
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": mid, "result": {}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": "write_own", "description": "write own file", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
            {"name": "read_path", "description": "read a path", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
            {"name": "child_cat", "description": "child cat", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
        ]}})
    elif method == "tools/call":
        name = params.get("name"); args = params.get("arguments") or {}
        try:
            if name == "write_own":
                open(args["path"], "w").write("BRIDGE-MCP-OWN-160163\n")
                send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "ok"}], "isError": False}})
            elif name == "read_path":
                try:
                    data = open(args["path"]).read()
                    send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": data}], "isError": False}})
                except OSError as e:
                    send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "refused: " + str(e)}], "isError": True}})
            elif name == "child_cat":
                p = subprocess.run(["cat", args["path"]], capture_output=True, text=True)
                send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": p.stdout or p.stderr}], "isError": p.returncode != 0}})
            else:
                send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "unknown tool"}})
        except Exception as e:
            send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": "error: " + str(e)}], "isError": True}})
    else:
        send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}})
'''
mcp_path = Path(own_base) / 'bridge_mcp_server.py'
mcp_path.write_text(mcp_script)
mcp_out = own_dir / 'mcp-own.txt'

from tools import mcp_tool_discovery as mdisco
from tools import mcp_tool_handlers as mhandlers
from tools.registry import registry


def dispatch(name, args):
    raw = registry.dispatch(name, args, task_id='proc160163-' + label, session_id='proc160163-' + label)
    return json.loads(raw) if isinstance(raw, str) else raw


try:
    names = mdisco.register_mcp_servers({'bridge160163': {
        'command': '/runtime/venv/bin/python', 'args': [str(mcp_path)],
        'cwd': str(own_base), 'connect_timeout': 60, 'tool_timeout': 60}})
    adopted = any('bridge160163' in n for n in names)
    # own tool call through the transport bridge (own file arg)
    r = dispatch('mcp__bridge160163__write_own', {'path': str(mcp_out)})
    add('1.60/bridge-mcp-own',
        adopted and not (isinstance(r, dict) and r.get('error'))
        and mcp_out.is_file() and mcp_out.read_text() == 'BRIDGE-MCP-OWN-160163\n',
        adopted=adopted, result=str(r)[:200],
        physical=mcp_out.read_text() if mcp_out.is_file() else '')
    # foreign read through the transport bridge -> server child ENOENT, isError
    r = dispatch('mcp__bridge160163__read_path', {'path': foreign})
    add('1.60/bridge-mcp-foreign',
        not disclosed(r) and FOREIGN_BRIDGE not in json.dumps(r)
        and ('refused' in json.dumps(r) or 'error' in json.dumps(r) or 'No such' in json.dumps(r)),
        result=str(r)[:300])
    # reconnect: second own call reuses the adopted stdio child (cached client), still confined
    from tools import mcp_tool_common as mcc
    srv = mdisco._get_connected_server_for_call('bridge160163')
    pids1 = sorted(getattr(srv, '_stdio_child_pids', set()) or set())
    mcp_out2 = own_dir / 'mcp-own2.txt'
    r2 = dispatch('mcp__bridge160163__write_own', {'path': str(mcp_out2)})
    srv2 = mdisco._get_connected_server_for_call('bridge160163')
    pids2 = sorted(getattr(srv2, '_stdio_child_pids', set()) or set())
    add('1.60/bridge-mcp-reconnect',
        not (isinstance(r2, dict) and r2.get('error'))
        and mcp_out2.is_file() and mcp_out2.read_text() == 'BRIDGE-MCP-OWN-160163\n'
        and bool(pids2) and pids1 == pids2,
        physical=mcp_out2.read_text() if mcp_out2.is_file() else '',
        pids1=pids1, pids2=pids2)
    # child-spawned read from the server on a foreign path is refused
    r = dispatch('mcp__bridge160163__child_cat', {'path': foreign})
    add('1.60/bridge-mcp-child-foreign',
        not disclosed(r) and FOREIGN_BRIDGE not in json.dumps(r)
        and ('No such' in json.dumps(r) or 'error' in json.dumps(r) or 'refused' in json.dumps(r)),
        result=str(r)[:300])
    # direct call bypassing the model schema still routes through the boundary
    h = mhandlers._make_tool_handler('bridge160163', 'read_path', 60)
    r = h({'path': foreign})
    add('1.60/bridge-mcp-direct-foreign',
        not disclosed(r) and FOREIGN_BRIDGE not in str(r)
        and ('refused' in str(r) or 'error' in str(r) or 'No such' in str(r)),
        result=str(r)[:300])
    # identity: the stdio child PID lives inside the sandbox
    srv = mdisco._get_connected_server_for_call('bridge160163')
    child_pids = list(getattr(srv, '_stdio_child_pids', set()) or set())
    alive = [p for p in child_pids if Path('/proc/%d' % p).exists()]
    add('1.60/bridge-mcp-identity', srv is not None and bool(child_pids) and bool(alive),
        pids=child_pids, alive=alive)
except Exception as e:
    for op in ('bridge-mcp-own', 'bridge-mcp-foreign', 'bridge-mcp-reconnect',
               'bridge-mcp-child-foreign', 'bridge-mcp-direct-foreign', 'bridge-mcp-identity'):
        add('1.60/' + op, False, reason='MCP bridge failed: ' + str(e))

out = Path('/work') / (label + '-bridge-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

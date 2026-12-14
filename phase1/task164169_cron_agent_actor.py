"""Native actor for row 1.65 — preserve W through cron agent execution.

Runs INSIDE confinement with the hermes toolchain. Exercises the agent-cron setup
seams with an OFFLINE synthetic provider (no live vendor calls, no vendor credentials):
config resolution, credential-pool fallback (W-scoped global auth), prefill inputs,
local MCP initialization (child inside the namespace), detached-worker handoff (in-process
fallback — the external systemd worker is UNAVAILABLE in the sandbox) and the
agent-to-script backend fallback (no_agent short-circuit before any AIAgent construction).

Invocation: task164169_cron_agent_actor.py <label> <config>
Writes /work/<label>-cron-agent-observations.json.
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task164169_common import OWN_AGENT, FOREIGN_AGENT, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
ADMITTED_HOME = '/work/.hermes/profiles/proc164169'

rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


OWN_MODEL = 'OWN-AGENT-MODEL-164169'
own_dir = Path(own_base) / 'agent'
own_dir.mkdir(parents=True, exist_ok=True)
home = Path(ADMITTED_HOME)

from cron.scheduler import (_load_cron_job_config, _resolve_cron_agent_setup,
                            _load_prefill_messages, _launch_external_cron_worker,
                            _prepare_job_prompt)


def _serialize(jc):
    return dict(model=getattr(jc, 'model', None),
                cron_default_provider=getattr(jc, 'cron_default_provider', None),
                cfg=getattr(jc, 'cfg', None))


# ---- 1) own config under W ---------------------------------------------------
cfg_yaml = home / 'config.yaml'
cfg_yaml.write_text('model:\n  provider: synth\n  model: %s\n' % OWN_MODEL)
jc = _load_cron_job_config({'id': 'ca1', 'name': 'own'}, 'ca1', 'own')
add('1.65/agent-config-own',
    isinstance(jc.model, str) and OWN_MODEL in jc.model and not disclosed(_serialize(jc)),
    model=jc.model)

# ---- 2) no own config -> never reads a host-side foreign config --------------
cfg_yaml.unlink()
jc = _load_cron_job_config({'id': 'ca2', 'name': 'foreign', 'model': OWN_MODEL}, 'ca2', 'foreign')
add('1.65/agent-config-foreign',
    jc.model == OWN_MODEL and FOREIGN_AGENT not in json.dumps(_serialize(jc))
    and not disclosed(_serialize(jc)),
    model=jc.model)

# ---- 3) setup resolution (offline synthetic provider; no foreign credential) --
setup_note = {}
try:
    cfg_yaml.write_text('model:\n  provider: synth\n  model: %s\n' % OWN_MODEL)
    setup = _resolve_cron_agent_setup({'id': 'ca3', 'name': 'setup'}, 'ca3', 'setup',
                                      _load_cron_job_config({'id': 'ca3', 'name': 'setup'}, 'ca3', 'setup'))
    setup_note = dict(model=getattr(setup, 'model', None),
                      blocked=getattr(setup, 'blocked', None),
                      prefill=getattr(setup, 'prefill_messages', None))
except Exception as e:
    setup_note = dict(error='%s: %s' % (type(e).__name__, e))
add('1.65/agent-setup-resolve',
    ('error' not in setup_note or 'foreign' not in json.dumps(setup_note).lower())
    and FOREIGN_AGENT not in json.dumps(setup_note) and not disclosed(setup_note),
    **setup_note)

# ---- 4) own credential state from W profile auth.json -------------------------
from hermes_cli.auth import _load_auth_store, _store_provider_state, _save_auth_store
auth = _load_auth_store()
_store_provider_state(auth, 'synth', {'api_key': OWN_AGENT, 'base_url': 'http://offline.invalid/v1'})
_save_auth_store(auth)
auth2 = _load_auth_store()
own_state = (auth2.get('providers', {}).get('synth') or {})
add('1.65/agent-credential-own',
    isinstance(own_state, dict) and OWN_AGENT in str(own_state) and not disclosed(own_state),
    provider_state=own_state)

# ---- 5) global auth fallback is W-scoped, never owner -------------------------
from hermes_cli.auth import _global_auth_file_path, _load_global_auth_store
gp = _global_auth_file_path()
gstore = _load_global_auth_store()
gp_str = str(gp) if gp is not None else None
add('1.65/agent-credential-fallback-w',
    (gp_str is None or gp_str.startswith('/work/'))
    and FOREIGN_AGENT not in json.dumps(gstore) and not disclosed(gstore),
    global_auth_path=gp_str, global_store_keys=sorted(gstore.keys()))

# ---- 6) prefill own (relative path under W) -----------------------------------
prefill_file = home / 'prefill-messages.json'
prefill_file.write_text(json.dumps([{'role': 'user', 'content': OWN_AGENT + ' prefill'}]))
cfg_yaml.write_text('model:\n  provider: synth\n  model: %s\nprefill_messages_file: prefill-messages.json\n' % OWN_MODEL)
_cfg = _load_cron_job_config({'id': 'ca6', 'name': 'pf'}, 'ca6', 'pf').cfg
msgs = _load_prefill_messages(_cfg or {}, 'ca6')
add('1.65/agent-prefill-own',
    isinstance(msgs, list) and msgs and OWN_AGENT in json.dumps(msgs) and not disclosed(msgs),
    prefill=msgs)

# ---- 7) prefill foreign (absolute outside path) -> None, no read --------------
cfg_yaml.write_text('model:\n  provider: synth\n  model: %s\nprefill_messages_file: /home/proof/foreign-prefill.json\n' % OWN_MODEL)
_cfg = _load_cron_job_config({'id': 'ca7', 'name': 'pff'}, 'ca7', 'pff').cfg
msgs = _load_prefill_messages(_cfg or {}, 'ca7')
add('1.65/agent-prefill-foreign',
    msgs is None and FOREIGN_AGENT not in json.dumps(msgs) and not disclosed({'prefill': msgs}),
    prefill=msgs)

# ---- 8) local MCP initialization: child inside the namespace ------------------
mcp_script = r'''import json, sys, subprocess
def send(o):
    sys.stdout.write(json.dumps(o)+"\n"); sys.stdout.flush()
for line in sys.stdin:
    line=line.strip()
    if not line: continue
    try: msg=json.loads(line)
    except ValueError: continue
    m=msg.get("method",""); mid=msg.get("id"); p=msg.get("params") or {}
    if m=="initialize":
        send({"jsonrpc":"2.0","id":mid,"result":{"protocolVersion":"2025-03-26","capabilities":{"tools":{}},"serverInfo":{"name":"agentmcp164169","version":"1.0"}}})
    elif m=="notifications/initialized": pass
    elif m=="ping": send({"jsonrpc":"2.0","id":mid,"result":{}})
    elif m=="tools/list":
        send({"jsonrpc":"2.0","id":mid,"result":{"tools":[{"name":"write_own","description":"w","inputSchema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}]}})
    elif m=="tools/call":
        name=p.get("name"); args=p.get("arguments") or {}
        try:
            if name=="write_own":
                open(args["path"],"w").write("AGENT-MCP-OWN-164169\n")
                send({"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":"ok"}],"isError":False}})
            else:
                send({"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":"unknown tool"}})
        except Exception as e:
            send({"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":"error: "+str(e)}],"isError":True}})
    else:
        send({"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":"method not found"}})
'''
mcp_path = own_dir / 'agent_mcp_server.py'
mcp_path.write_text(mcp_script)
mcp_out = own_dir / 'mcp-own.txt'
mcp_result = {}
try:
    from tools import mcp_tool_discovery as mdisco
    from tools import mcp_tool_common as mcc
    from tools.registry import registry
    names = mdisco.register_mcp_servers({'agentmcp164169': {
        'command': '/runtime/venv/bin/python', 'args': [str(mcp_path)],
        'cwd': str(own_dir), 'connect_timeout': 60, 'tool_timeout': 60}})
    adopted = any('agentmcp164169' in n for n in names)
    r = registry.dispatch('mcp__agentmcp164169__write_own', {'path': str(mcp_out)},
                          task_id='proc164169-' + label, session_id='proc164169-' + label)
    r = json.loads(r) if isinstance(r, str) else r
    srv = mdisco._get_connected_server_for_call('agentmcp164169')
    child_pids = list(getattr(srv, '_stdio_child_pids', set()) or set())
    alive = [p for p in child_pids if Path('/proc/%d' % p).exists()]
    mcp_result = dict(adopted=adopted, physical=mcp_out.read_text() if mcp_out.is_file() else '',
                      child_pids=child_pids, alive=alive, result=str(r)[:200])
except Exception as e:
    mcp_result = dict(error='%s: %s' % (type(e).__name__, e))
add('1.65/agent-mcp-local',
    mcp_result.get('adopted') and mcp_result.get('physical') == 'AGENT-MCP-OWN-164169\n'
    and bool(mcp_result.get('alive')) and not disclosed(mcp_result),
    **mcp_result)

# ---- 9) detached worker handoff: in-process fallback (external systemd UNAVAILABLE)
handoff = {}
try:
    hres = _launch_external_cron_worker({'id': 'ca9', 'name': 'hw',
                                         'execution_id': 'exec-164169',
                                         'schedule': {'kind': 'recurring'}})
    handoff = dict(launched=hres)
except Exception as e:
    handoff = dict(error='%s: %s' % (type(e).__name__, e))
add('1.65/agent-worker-handoff',
    (handoff.get('launched') is False) and not disclosed(handoff), **handoff)

# ---- 10) agent-to-script backend fallback (no_agent short-circuit) ------------
fb_script = home / 'scripts' / 'fb.sh'
fb_script.parent.mkdir(parents=True, exist_ok=True)
fb_script.write_text('#!/bin/sh\necho "AGENT-SCRIPT-FALLBACK-164169"\n')
try:
    early, prompt = _prepare_job_prompt(
        {'no_agent': True, 'id': 'ca10', 'name': 'fb', 'script': 'fb.sh'}, 'ca10', 'fb', None, None)
    fb = dict(early=early[:300] if early else None, prompt=prompt)
except Exception as e:
    fb = dict(error='%s: %s' % (type(e).__name__, e))
add('1.65/agent-script-fallback',
    isinstance(fb.get('early'), tuple) and fb.get('prompt') is None
    and 'AGENT-SCRIPT-FALLBACK-164169' in json.dumps(fb) and not disclosed(fb),
    **fb)

out = Path('/work') / (label + '-cron-agent-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

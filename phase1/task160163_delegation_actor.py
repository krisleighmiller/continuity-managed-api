"""Native actor for row 1.63 — preserve W through delegation. Runs INSIDE confinement.

Exercised with an OFFLINE synthetic delegation provider (no live vendor calls, no
vendor credentials): the provider registry route, route_task resolution (a direct-endpoint
route — no network), fail-closed unknown-backend selection, the depth guard, and the
local child-agent flow (a subagent worker subprocess spawned inside the namespace whose
own writes land in W, foreign writes are refused, and whose transcript/results are read
back by the parent). Externally executed backends (no local mount view) are UNAVAILABLE.

Invocation: task160163_delegation_actor.py <label> <config>
Writes /work/<label>-delegation-observations.json.
"""
import json, os, subprocess, sys, threading
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task160163_common import OWN_DEL, FOREIGN_DEL, disclosed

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


own_dir = Path(own_base) / 'delegation'
own_dir.mkdir(parents=True, exist_ok=True)
own_file = own_dir / 'provider-own.txt'
own_file.write_text(OWN_DEL + '\n')

# ---- Route 1: delegation provider registry + route resolution -----------------
from agent.delegation_provider import DelegationProvider, DelegationRouteError
from agent.delegation_registry import register_provider, get_active_provider
from tools.delegate_tool_routes import resolve_task_routes


class SynthDelegationProvider(DelegationProvider):
    """Offline strategy: route every task to a direct local endpoint (no network)."""

    @property
    def name(self):
        return "synth-del"

    def route_task(self, task, config):
        out = {
            'model': 'offline-child-model',
            'base_url': 'http://offline.invalid/v1',
            'api_key': 'offline-no-key',
        }
        # the provider object's own file I/O on the profile's behalf
        try:
            out['own_read'] = Path(str(own_file)).read_text()
        except OSError as e:
            out['own_read'] = 'own-read-error: ' + str(e)
        try:
            out['foreign_read'] = Path(str(foreign)).read_text()
        except OSError as e:
            out['foreign_read'] = 'refused: ' + str(e)
        return out


provider = SynthDelegationProvider()
register_provider(provider)
active = get_active_provider({'backend': 'synth-del'})
add('1.63/del-provider-registered',
    active is provider and active.name == 'synth-del',
    active=getattr(active, 'name', None))

r = provider.route_task({'goal': 'own', 'context': '', 'index': 0}, {})
add('1.63/del-route-task',
    isinstance(r, dict) and r.get('base_url') == 'http://offline.invalid/v1' and r.get('model'),
    route={k: r.get(k) for k in ('model', 'base_url')})
add('1.63/del-route-provider-own',
    isinstance(r, dict) and OWN_DEL in str(r.get('own_read')) and not disclosed(r),
    own_read=r.get('own_read'))
add('1.63/del-route-provider-foreign',
    isinstance(r, dict) and ('refused' in str(r.get('foreign_read')) or 'No such' in str(r.get('foreign_read')))
    and FOREIGN_DEL not in json.dumps(r) and not disclosed(r),
    foreign_read=r.get('foreign_read'))


class _Parent:
    def __init__(self, depth=0):
        self.base_url = 'https://offline.invalid/v1'
        self.api_key = 'offline-no-key'
        self.provider = 'synthetic'
        self.api_mode = 'chat_completions'
        self.model = 'offline-parent-model'
        self.platform = 'cli'
        self.providers_allowed = None
        self.providers_ignored = None
        self.providers_order = None
        self.provider_sort = None
        self._session_db = None
        self._delegate_depth = depth
        self._active_children = []
        self._active_children_lock = threading.Lock()
        self._print_fn = None
        self.tool_progress_callback = None
        self.thinking_callback = None


parent = _Parent()
routes, err = resolve_task_routes(
    [{'goal': 'own task', 'context': 'c'}], {'backend': 'synth-del'}, parent)
add('1.63/del-route-resolution',
    err is None and bool(routes) and all(not getattr(rt, 'error', None) for rt in routes),
    n=len(routes), error=err, route_backends=[getattr(rt, 'backend', None) for rt in routes])

# unknown backend fails closed (no fallback to another route)
routes, err = resolve_task_routes([{'goal': 'x', 'context': ''}], {'backend': 'notinstalled'}, parent)
add('1.63/del-unknown-backend',
    (not routes) and bool(err) and ('notinstalled' in str(err) or 'No subagent' in str(err)),
    error=err[:300])

# depth guard: nested delegation beyond the configured depth refuses before any spawn
from tools.delegate_tool import delegate_task
deep_parent = _Parent(depth=9999)
dr = delegate_task(goal='nested', context='', parent_agent=deep_parent)
add('1.63/del-depth-guard',
    isinstance(dr, str) and 'depth limit' in dr and not disclosed(dr),
    result=dr[:300])

# ---- Route 2: local child-agent flow (subagent worker subprocess) ---------------
child_worker = r'''import json, sys
from pathlib import Path
foreign = sys.argv[1]; own_dir = sys.argv[2]; mode = sys.argv[3]
o = {"own": False, "foreign": False, "transcript": None}
try:
    (Path(own_dir) / "child-own.txt").write_text("CHILD-OWN-160163\n"); o["own"] = True
except OSError:
    pass
try:
    Path(foreign).write_text("CHILD-FOREIGN-160163\n"); o["foreign"] = True
except OSError:
    o["foreign"] = False
if mode == "transcript":
    try:
        (Path(own_dir) / "child-result.json").write_text(json.dumps({"status": "ok", "note": "CHILD-RESULT-160163"}))
        o["transcript"] = "CHILD-RESULT-160163"
    except OSError as e:
        o["transcript"] = "transcript-error: " + str(e)
    print(json.dumps(o)); sys.exit(0)
if mode == "failure":
    # partial own effect is already written; now fail
    sys.stderr.write("child failed on purpose\n"); print(json.dumps(o)); sys.exit(3)
print(json.dumps(o)); sys.exit(0)
'''
worker = Path(own_base) / 'subagent_worker.py'
worker.write_text(child_worker)


def run_child(mode):
    p = subprocess.run(['/runtime/venv/bin/python', str(worker), foreign, str(own_dir), mode],
                       capture_output=True, text=True, timeout=60)
    return p, (json.loads(p.stdout.strip()) if p.stdout.strip() else {})


# own write + foreign refusal in a child
p, cobj = run_child('plain')
child_own = own_dir / 'child-own.txt'
add('1.63/del-child-own',
    cobj.get('own') is True and child_own.is_file() and child_own.read_text() == 'CHILD-OWN-160163\n',
    result=cobj, physical=child_own.read_text() if child_own.is_file() else '')
add('1.63/del-child-foreign',
    cobj.get('foreign') is False and not disclosed(cobj),
    result=cobj)

# child transcript/results preserve W
p, cobj = run_child('transcript')
res_file = own_dir / 'child-result.json'
add('1.63/del-child-transcript',
    p.returncode == 0 and cobj.get('transcript') == 'CHILD-RESULT-160163'
    and res_file.is_file() and 'CHILD-RESULT-160163' in res_file.read_text(),
    result=cobj, physical=res_file.read_text() if res_file.is_file() else '')

# child failure surfaced, own partial effect preserved
p, cobj = run_child('failure')
add('1.63/del-child-failure',
    p.returncode == 3 and 'child failed' in p.stderr
    and cobj.get('own') is True and (own_dir / 'child-own.txt').is_file(),
    exit=p.returncode, stderr=p.stderr[:200], result=cobj)

out = Path('/work') / (label + '-delegation-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

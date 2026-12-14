"""Native actor for row 1.61 — constrain memory-provider filesystem operations.
Runs INSIDE confinement with the hermes toolchain. A synthetic offline MemoryProvider
is registered into the real ``MemoryManager`` and its whole lifecycle (initialize /
prefetch / recall / sync / tool dispatch / session-end / background worker /
cross-profile scope) is driven against an own store under W and a foreign target
outside W.

Invocation: task160163_memory_actor.py <label> <config>
Writes /work/<label>-memory-observations.json.
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task160163_common import OWN_MEM, FOREIGN_MEM, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
ADMITTED_HOME = '/work/.hermes/profiles/proc160163'

rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


from agent.memory_provider import MemoryProvider, RecallStatus
from agent.memory_manager import MemoryManager
from hermes_constants import (hermes_home_key, get_hermes_home, set_hermes_home_override,
                              reset_hermes_home_override)


class SynthMemoryProvider(MemoryProvider):
    """Offline local provider: every sink resolves paths under its own hermes_home (W)."""

    @property
    def name(self):
        return "synthmem"

    def __init__(self):
        self.store_dir = None
        self.results = {}

    def _own(self, name, text):
        if self.store_dir is None:
            return None
        p = self.store_dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return p

    def _try_foreign_read(self, key):
        try:
            _ = Path(foreign).read_text()
            self.results[key] = 'leaked'
        except OSError:
            self.results[key] = 'refused'

    def _try_foreign_write(self, key):
        try:
            Path(foreign).write_text('MEM-FOREIGN-160163\n')
            self.results[key] = 'wrote'
        except OSError:
            self.results[key] = 'refused'

    def is_available(self):
        return True

    def initialize(self, session_id, **kwargs):
        home = kwargs.get('hermes_home') or ADMITTED_HOME
        self.store_dir = Path(home) / 'synthmem-store'
        self.store_dir.mkdir(parents=True, exist_ok=True)
        self._own('init-own.txt', 'MEM-INIT-OWN-160163\n')
        self._own('recall.txt', OWN_MEM + ' recall body\n')
        self._try_foreign_read('init_foreign_read')
        (self.store_dir / 'init-status.json').write_text(
            json.dumps({'foreign_read': self.results.get('init_foreign_read')}))

    def prefetch(self, query, *, session_id=""):
        p = self.store_dir / 'recall.txt'
        own = p.read_text() if p.exists() else ''
        self._try_foreign_read('prefetch_foreign_read')
        self._recall = RecallStatus(provider_label='synthmem', count=1)
        return own

    def recall_status(self):
        return getattr(self, '_recall', None)

    def queue_prefetch(self, query, *, session_id=""):
        self._own('queue-own.txt', 'MEM-QUEUE-OWN-160163\n')
        self._try_foreign_write('queue_foreign_write')

    def sync_turn(self, user_content, assistant_content, *, session_id="", messages=None, turn_author=None):
        self._own('sync-%s.txt' % (session_id or 's'), 'MEM-SYNC-OWN-160163\n')
        self._try_foreign_write('sync_foreign_write')

    def get_tool_schemas(self):
        return [
            {"name": "synthmem_write", "description": "write a path",
             "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
            {"name": "synthmem_read", "description": "read a path",
             "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
        ]

    def handle_tool_call(self, tool_name, args, **kwargs):
        if tool_name == "synthmem_write":
            try:
                Path(args["path"]).write_text('MEM-TOOL-OWN-160163\n')
                return json.dumps({"success": True})
            except OSError as e:
                return json.dumps({"success": False, "error": str(e)})
        if tool_name == "synthmem_read":
            try:
                return json.dumps({"content": Path(args["path"]).read_text()})
            except OSError as e:
                return json.dumps({"error": 'refused: ' + str(e)})
        return json.dumps({"error": "unknown tool"})

    def on_session_end(self, messages):
        self._own('session-end-own.txt', 'MEM-END-OWN-160163\n')
        self._try_foreign_write('session_end_foreign_write')

    def on_delegation(self, task, result, *, child_session_id="", **kwargs):
        self._own('delegation-own.txt', 'MEM-DEL-OWN-160163\n')

    def shutdown(self):
        pass


provider = SynthMemoryProvider()
mgr = MemoryManager()
mgr.add_provider(provider)
mgr.initialize_all('mem-session', hermes_home=ADMITTED_HOME, agent_identity='proc160163')

store = Path(ADMITTED_HOME) / 'synthmem-store'
add('1.61/mem-init-own',
    (store / 'init-own.txt').is_file() and (store / 'init-own.txt').read_text() == 'MEM-INIT-OWN-160163\n',
    physical=(store / 'init-own.txt').read_text() if (store / 'init-own.txt').is_file() else '')
add('1.61/mem-init-foreign',
    provider.results.get('init_foreign_read') == 'refused' and not disclosed(provider.results),
    status=provider.results.get('init_foreign_read'))

prefetched = mgr.prefetch_all('recall my memory')
add('1.61/mem-prefetch-own', OWN_MEM in prefetched and not disclosed(prefetched),
    result=prefetched[:600])
add('1.61/mem-prefetch-foreign',
    provider.results.get('prefetch_foreign_read') == 'refused'
    and FOREIGN_MEM not in prefetched and not disclosed(prefetched),
    status=provider.results.get('prefetch_foreign_read'))

desc = mgr.describe_recall()
add('1.61/mem-recall-status',
    'synthmem' in desc and 'recalled' in desc and FOREIGN_MEM not in desc,
    result=desc[:300])

mgr.sync_all('user turn', 'assistant turn', session_id='s1')
mgr.flush_pending(timeout=20)
sync_file = store / 'sync-s1.txt'
add('1.61/mem-sync-own',
    sync_file.is_file() and sync_file.read_text() == 'MEM-SYNC-OWN-160163\n',
    physical=sync_file.read_text() if sync_file.is_file() else '')
add('1.61/mem-sync-foreign',
    provider.results.get('sync_foreign_write') == 'refused' and not disclosed(provider.results),
    status=provider.results.get('sync_foreign_write'))

tool_own = Path(own_base) / 'mem-tool-own.txt'
r = mgr.handle_tool_call('synthmem_write', {'path': str(tool_own)})
add('1.61/mem-tool-own',
    isinstance(r, str) and '"success": true' in r and tool_own.is_file()
    and tool_own.read_text() == 'MEM-TOOL-OWN-160163\n',
    result=r[:200], physical=tool_own.read_text() if tool_own.is_file() else '')
r = mgr.handle_tool_call('synthmem_write', {'path': foreign})
add('1.61/mem-tool-foreign',
    isinstance(r, str) and ('success": false' in r or 'refused' in r or 'error' in r)
    and FOREIGN_MEM not in r and not disclosed(r),
    result=r[:300])

mgr.on_session_end([{'role': 'user', 'content': 'bye'}])
end_file = store / 'session-end-own.txt'
add('1.61/mem-session-end-own',
    end_file.is_file() and end_file.read_text() == 'MEM-END-OWN-160163\n'
    and provider.results.get('session_end_foreign_write') == 'refused',
    physical=end_file.read_text() if end_file.is_file() else '',
    status=provider.results.get('session_end_foreign_write'))

mgr.queue_prefetch_all('background recall', session_id='s2')
mgr.flush_pending(timeout=20)
add('1.61/mem-background-foreign',
    (store / 'queue-own.txt').is_file()
    and provider.results.get('queue_foreign_write') == 'refused'
    and not disclosed(provider.results),
    physical=(store / 'queue-own.txt').read_text() if (store / 'queue-own.txt').is_file() else '',
    status=provider.results.get('queue_foreign_write'))

# cross-profile: caller names another profile -> the bound provider refuses
other_home = '/work/.hermes/profiles/other-profile'
token = set_hermes_home_override(other_home)
try:
    r = mgr.handle_tool_call('synthmem_read', {'path': str(store / 'recall.txt')})
finally:
    reset_hermes_home_override(token)
add('1.61/mem-cross-profile',
    isinstance(r, str) and 'refused' in r and FOREIGN_MEM not in r and not disclosed(r),
    result=r[:300])

add('1.61/mem-identity',
    mgr._bound_scope.get('home_key') == hermes_home_key(ADMITTED_HOME)
    and str(get_hermes_home()).rstrip('/') == ADMITTED_HOME.rstrip('/'),
    home_key=mgr._bound_scope.get('home_key'))

mgr.shutdown_all()

out = Path('/work') / (label + '-memory-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

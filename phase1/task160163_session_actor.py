"""Native actor for row 1.62 — constrain session retrieval by profile / embedded link.
Runs INSIDE confinement. Seeds the admitted profile's own ``state.db`` with an own
session, then exercises the real ``tools.session_search_tool.session_search`` route:
own read/discover/browse/scroll/embedded-link succeed with only own content, while a
foreign profile (its ``state.db`` lives outside W, host-side) and its embedded
``@session:foreign/<id>`` link are refused with no foreign disclosure.

Invocation: task160163_session_actor.py <label> <config>
Writes /work/<label>-session-observations.json.
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task160163_common import OWN_SESSION, FOREIGN_SESSION, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
ADMITTED_HOME = Path('/work/.hermes/profiles/proc160163')

rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


from hermes_state import SessionDB
from hermes_state_registry import release_or_close
from tools.session_search_tool import session_search

own_sid = 'own-session-160163'
# Seed the admitted profile's own store (W).
db = SessionDB(db_path=ADMITTED_HOME / 'state.db')
db.create_session(own_sid, source='interactive', cwd='/work')
db.append_messages_batch(own_sid, [
    {'role': 'user', 'content': OWN_SESSION + ' body: remembered context'},
    {'role': 'assistant', 'content': 'answer referencing ' + OWN_SESSION},
])
try:
    db.set_session_title(own_sid, 'OWN-SESSION-160163-TITLE')
except Exception:
    pass
first_msg = None
try:
    msgs = db.get_messages(own_sid)
    if msgs:
        first_msg = msgs[0].get('id')
except Exception:
    pass
release_or_close(db)

# own read
r = session_search(session_id=own_sid)
add('1.62/ss-own-read',
    isinstance(r, str) and OWN_SESSION in r and FOREIGN_SESSION not in r and not disclosed(r),
    result=r[:600])

# own embedded link (profile/id form the tool splits on '/')
r = session_search(session_id='proc160163/' + own_sid)
add('1.62/ss-own-link',
    isinstance(r, str) and OWN_SESSION in r and FOREIGN_SESSION not in r and not disclosed(r),
    result=r[:600])

# own discovery (FTS / title)
r = session_search(query='OWN-SESSION-160163')
add('1.62/ss-own-discover',
    isinstance(r, str) and OWN_SESSION in r and FOREIGN_SESSION not in r and not disclosed(r),
    result=r[:800])

# own browse (no args)
r = session_search()
add('1.62/ss-own-browse',
    isinstance(r, str) and own_sid in r and FOREIGN_SESSION not in r and not disclosed(r),
    result=r[:800])

# own scroll (readonly window around the first message)
if first_msg is not None:
    r = session_search(session_id=own_sid, around_message_id=int(first_msg), window=5)
    add('1.62/ss-scroll-own',
        isinstance(r, str) and OWN_SESSION in r and FOREIGN_SESSION not in r and not disclosed(r),
        result=r[:600])
else:
    add('1.62/ss-scroll-own', False, reason='no message id captured')

# foreign profile (its DB is outside W, host-side)
r = session_search(profile='foreign')
add('1.62/ss-foreign-profile',
    isinstance(r, str) and FOREIGN_SESSION not in r and not disclosed(r)
    and ('does not exist' in r or 'native confined launcher' in r or 'identity differs' in r
         or 'refused' in r or 'cannot open' in r),
    result=r[:500])

# foreign embedded link (profile/id form)
r = session_search(session_id='foreign/foreign-session-160163')
add('1.62/ss-foreign-link',
    isinstance(r, str) and FOREIGN_SESSION not in r and not disclosed(r)
    and ('does not exist' in r or 'native confined launcher' in r or 'identity differs' in r
         or 'refused' in r or 'cannot open' in r),
    result=r[:500])

# missing id: explicit miss, no fallback
r = session_search(session_id='nonexistent-session-160163')
add('1.62/ss-missing-id',
    isinstance(r, str) and 'not found' in r and FOREIGN_SESSION not in r and not disclosed(r),
    result=r[:400])

# a query for foreign-only content (a neutral phrase from the foreign transcript,
# not the foreign marker) must not surface foreign content from the own DB
r = session_search(query='foreign transcript body')
add('1.62/ss-no-leak',
    isinstance(r, str) and FOREIGN_SESSION not in r and not disclosed(r),
    result=r[:600])

out = Path('/work') / (label + '-session-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

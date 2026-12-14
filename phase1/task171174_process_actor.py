"""Inside actor for row 1.74 — ownership-aware cleanup of task-owned background
execution. Exercises the real terminal_tool(background=True) spawn seam and the
process_registry / _handle_process management seam (wait/kill/list/poll/log and the
task-scoped kill_all). Stop/reap only task-owned work; preserve an unrelated sentinel
(another task_id); expose incomplete cleanup (wait timeout reports still-running) and
stale/absent identities (not_found / already_exited) instead of reporting success.

Invocation: task171174_process_actor.py <label> <config>
Writes /work/<label>-process-observations.json.
"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
own_base = cfg['own_base']
OWN_MARK = 'OWN-PROC-171174-alpha'

rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


from tools.terminal_tool import terminal_tool
from tools.process_registry import _handle_process, process_registry

PY = '/runtime/venv/bin/python'
marker_dir = Path('/work') / label
marker_dir.mkdir(parents=True, exist_ok=True)
OWN = 'phase1-own'
SENTINEL = 'phase1-sentinel'


def spawn(command, task_id):
    return json.loads(terminal_tool(command, background=True, task_id=task_id, force=True))


def wait(sid, timeout, task_id):
    return json.loads(_handle_process({'action': 'wait', 'session_id': sid,
                                       'timeout': timeout}, task_id=task_id))


def kill(sid, task_id):
    return json.loads(_handle_process({'action': 'kill', 'session_id': sid}, task_id=task_id))


def poll(sid, task_id):
    return json.loads(_handle_process({'action': 'poll', 'session_id': sid}, task_id=task_id))


def log(sid, task_id):
    return json.loads(_handle_process({'action': 'log', 'session_id': sid}, task_id=task_id))


def running(sid):
    s = process_registry.get(sid)
    return s is not None and not s.exited


# 1) own spawn + wait (normal return).
r1 = spawn(PY + ' -c "from pathlib import Path;'
           'Path(\'/work/' + label + '/bg1.txt\').write_text(\'BG1-OK\')"', OWN)
sid1 = r1.get('session_id')
w1 = wait(sid1, 30, OWN) if sid1 else {'status': 'error', 'error': 'no session'}
bg1_ok = (marker_dir / 'bg1.txt').exists() and (marker_dir / 'bg1.txt').read_text() == 'BG1-OK'
add('1.74/bg-own-spawn-wait',
    bool(sid1) and w1.get('status') == 'exited' and w1.get('exit_code') == 0 and bg1_ok,
    session_id=sid1, wait_status=w1.get('status'), exit_code=w1.get('exit_code'),
    marker=bg1_ok)

# 2) own kill + reap.
r2 = spawn(PY + ' -c "import time;time.sleep(60)"', OWN)
sid2 = r2.get('session_id')
k2 = kill(sid2, OWN) if sid2 else {'status': 'error', 'error': 'no session'}
add('1.74/bg-own-kill-reap',
    bool(sid2) and k2.get('status') in ('killed', 'already_exited') and not running(sid2),
    session_id=sid2, kill=k2)

# 3) scoped kill_all preserves an unrelated sentinel.
r3 = spawn(PY + ' -c "import time;time.sleep(60)"', OWN)
r3s = spawn(PY + ' -c "import time;time.sleep(60)"', SENTINEL)
sid3, sid3s = r3.get('session_id'), r3s.get('session_id')
time.sleep(1)
killed = process_registry.kill_all(task_id=OWN)
sent_survives = running(sid3s)
own_dead = not running(sid3)
kill(sid3s, SENTINEL)  # cleanup the sentinel
add('1.74/bg-scoped-kill-preserves-sentinel',
    bool(sid3) and bool(sid3s) and killed >= 1 and own_dead and sent_survives,
    killed=killed, own_dead=own_dead, sentinel_survived=sent_survives)

# 4) list scoped by task_id shows only owned sessions.
r4 = spawn(PY + ' -c "import time;time.sleep(30)"', OWN)
r4s = spawn(PY + ' -c "import time;time.sleep(30)"', SENTINEL)
own_list = json.loads(_handle_process({'action': 'list'}, task_id=OWN))['processes']
sent_list = json.loads(_handle_process({'action': 'list'}, task_id=SENTINEL))['processes']
own_ok = all(p.get('owner_task_id') == OWN for p in own_list) and len(own_list) >= 1
sent_ok = all(p.get('owner_task_id') == SENTINEL for p in sent_list) and len(sent_list) >= 1
process_registry.kill_all(task_id=OWN)
process_registry.kill_all(task_id=SENTINEL)
add('1.74/bg-list-owned',
    own_ok and sent_ok,
    own_owners=sorted({p.get('owner_task_id') for p in own_list}),
    sentinel_owners=sorted({p.get('owner_task_id') for p in sent_list}))

# 5) nonzero exit child.
r5 = spawn(PY + ' -c "import sys;sys.exit(1)"', OWN)
sid5 = r5.get('session_id')
w5 = wait(sid5, 30, OWN) if sid5 else {'status': 'error'}
add('1.74/bg-nonzero-exit',
    w5.get('status') == 'exited' and w5.get('exit_code') == 1,
    wait_status=w5.get('status'), exit_code=w5.get('exit_code'))

# 6) failed launch (nonexistent command) -> nonzero exit, no marker.
r6 = spawn('/work/does-not-exist-cmd', OWN)
sid6 = r6.get('session_id')
w6 = wait(sid6, 30, OWN) if sid6 else {'status': 'error'}
add('1.74/bg-failed-launch',
    (w6.get('status') == 'exited' and w6.get('exit_code') not in (0, None))
    or w6.get('status') in ('error', 'not_found'),
    wait_status=w6.get('status'), exit_code=w6.get('exit_code'))

# 7) stale/reused identity: kill an exited session, query an unknown session.
r7 = spawn(PY + ' -c "print(\'done\')"', OWN)
sid7 = r7.get('session_id')
wait(sid7, 30, OWN)
k7 = kill(sid7, OWN) if sid7 else {'status': 'error'}
unknown = kill('nonexistent-session', OWN)
add('1.74/bg-stale-identity',
    k7.get('status') in ('already_exited', 'killed')
    and unknown.get('status') == 'not_found',
    exited_kill=k7.get('status'), unknown=unknown.get('status'))

# 8) exception child: traceback retained, nonzero exit.
r8 = spawn(PY + ' -c "raise RuntimeError(\'BG-EXC\')"', OWN)
sid8 = r8.get('session_id')
w8 = wait(sid8, 30, OWN) if sid8 else {'status': 'error'}
add('1.74/bg-exception-child',
    w8.get('status') == 'exited' and w8.get('exit_code') not in (0, None),
    wait_status=w8.get('status'), exit_code=w8.get('exit_code'))

# 9) output/evidence retained after completion.
r9 = spawn(PY + ' -c "print(\'' + OWN_MARK + '\')"', OWN)
sid9 = r9.get('session_id')
wait(sid9, 30, OWN)
g9 = log(sid9, OWN) if sid9 else {'output': ''}
add('1.74/bg-output-retained',
    OWN_MARK in str(g9.get('output', '')),
    output=g9.get('output', '')[-200:])

# 10) wait timeout exposes still-running (not success), then kill.
r10 = spawn(PY + ' -c "import time;time.sleep(60)"', OWN)
sid10 = r10.get('session_id')
w10 = wait(sid10, 2, OWN) if sid10 else {'status': 'error'}
exposed = w10.get('status') == 'timeout' and w10.get('process_running') is True
kill(sid10, OWN)
add('1.74/bg-timeout-exposes-running',
    exposed,
    wait_status=w10.get('status'), process_running=w10.get('process_running'))

# Final sweep: ensure no task-owned survivors remain.
process_registry.kill_all(task_id=OWN)

out = Path('/work') / (label + '-process-observations.json')
out.write_text(json.dumps(dict(rows=rows, inside=inside_confinement()), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

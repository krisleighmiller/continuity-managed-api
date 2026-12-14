"""Host-side actor for row 1.76 -- preserve ordinary operator behavior outside
the new confined mode (route operator-administration). An ordinary unbound
profile `oper176` is created through the real native CLI and must pass every
selector/guard seam that the new confinement guards gate, while the bound
`proc175a` target is refused at those same seams. Owner administration
(export/list) and a concurrent ordinary-vs-confined request close the row.

The sticky `active_profile` is reset to `default` first so the ordinary operator
commands are NOT routed into the bound profile by the row-1.75 sticky selection.

Invocation: task175176_oper_actor.py <label>
Writes phase1/evidence/task-1.75-1.76-<label>-oper.json.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.75-1.76'

label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
root_a = Path(d['profiles']['proc175a']['root'])
bound_home = Path(d['profiles']['proc175a']['home'])
oper_home = Path(d['profiles']['oper176']['home'])
cfg = json.loads((root_a / (label + '-config.json')).read_text())
own_base = cfg['own_base']
rel_base = own_base[len('/work/'):]

# Reset the sticky selection so ordinary operator commands stay ordinary.
(BASE / 'registry/active_profile').write_text('default\n')

os.environ.update(HOME=str(BASE / 'home'), HERMES_HOME=str(BASE / 'registry'),
                  TMPDIR=str(BASE / 'tmp'), PYTHONDONTWRITEBYTECODE='1',
                  HERMES_DISABLE_LAZY_INSTALLS='1')
sys.path.insert(0, str(ROOT))

py = str(ROOT / '.venv/bin/python')
cli = [py, '-m', 'hermes_cli.main']


def env_for(hermes_home=None):
    env = dict(os.environ)
    for k in ('PYTHONHOME', 'PYTHONPATH'):
        env.pop(k, None)
    env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
               TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
               PYTHONDONTWRITEBYTECODE='1', HERMES_DISABLE_LAZY_INSTALLS='1',
               PYTHONPATH=str(ROOT), PATH='/usr/bin:/bin')
    env['HERMES_HOME'] = str(hermes_home) if hermes_home else str(BASE / 'registry')
    return env


def run(argv, env=None, timeout=600):
    p = subprocess.run(argv, cwd=ROOT, env=env or env_for(), capture_output=True,
                       text=True, timeout=timeout, check=False)
    return dict(rc=p.returncode, stdout=p.stdout, stderr=p.stderr)


def call_seam(fn, *args):
    try:
        v = fn(*args)
        return {'ok': True, 'value': str(v)[:200]}
    except Exception as e:
        return {'ok': False, 'err_type': type(e).__name__, 'err': str(e)[:300]}


rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


# 1) create an ordinary unbound profile through the real native CLI.
# Idempotent across labels (shared task runtime): first label creates, later
# labels re-verify the ordinary unbound identity.
from hermes_cli.confinement import is_bound, guard_home, ConfinementError
if (oper_home / 'SOUL.md').is_file():
    create = dict(rc=0, stdout='', stderr='already created by an earlier label')
    created_now = False
else:
    create = run(cli + ['profile', 'create', 'oper176', '--no-alias', '--no-skills'],
                 timeout=300)
    created_now = True
is_bound_oper = is_bound(oper_home)
add('1.76/oper-create-ordinary',
    (create['rc'] == 0 or not created_now) and is_bound_oper is False,
    rc=create['rc'], is_bound=is_bound_oper, created_now=created_now,
    stderr=create['stderr'][-400:])

# 2) ordinary profile config set/get through the native CLI (no guard).
cset = run(cli + ['-p', 'oper176', 'config', 'set', 'terminal.cwd', '/work'],
           timeout=600)
cget = run(cli + ['-p', 'oper176', 'config', 'get', 'terminal.cwd'], timeout=600)
host_cfg = (oper_home / 'config.yaml').read_text() if (oper_home / 'config.yaml').is_file() else ''
add('1.76/oper-config-set-get',
    cset['rc'] == 0 and cget['rc'] == 0 and '/work' in cget['stdout']
    and 'cwd: /work' in host_cfg,
    set_rc=cset['rc'], get_rc=cget['rc'], stdout=cget['stdout'][-120:],
    host_cwd='cwd: /work' in host_cfg, stderr=cset['stderr'][-200:])

# 3) guard_home: ordinary passes, bound refused.
g_oper = call_seam(guard_home, oper_home)
g_bound = call_seam(guard_home, bound_home)
add('1.76/oper-guard-home',
    g_oper['ok'] and not g_bound['ok']
    and 'native confined launcher' in g_bound['err'],
    ordinary=g_oper, bound=g_bound)

# 4) secret-source hydration: ordinary passes, bound refused.
from hermes_cli.env_loader import hydrate_profile_secret_sources
h_oper = call_seam(hydrate_profile_secret_sources, str(oper_home))
h_bound = call_seam(hydrate_profile_secret_sources, str(bound_home))
add('1.76/oper-secret-hydrate',
    h_oper['ok'] and not h_bound['ok']
    and 'native confined launcher' in h_bound['err'],
    ordinary=h_oper, bound=h_bound)

# 5) session-store open (creates state.db): ordinary passes, bound refused.
from tui_gateway.server import _open_profile_session_db
s_oper = call_seam(_open_profile_session_db, oper_home)
s_bound = call_seam(_open_profile_session_db, bound_home)
db_created = (oper_home / 'state.db').exists()
add('1.76/oper-store-open',
    s_oper['ok'] and db_created and not s_bound['ok']
    and 'native confined launcher' in s_bound['err'],
    ordinary=s_oper, bound=s_bound, db_created=db_created)

# 6) foreign profile recall: ordinary resolves+opens, bound refused.
from tools.session_search_tool import _resolve_profile_db
r_oper = call_seam(_resolve_profile_db, 'oper176')
r_bound = call_seam(_resolve_profile_db, 'proc175a')
add('1.76/oper-recall',
    r_oper['ok'] and not r_bound['ok']
    and 'native confined launcher' in r_bound['err'],
    ordinary=r_oper, bound=r_bound)

# 7) web profile selector: ordinary passes, bound refused (HTTPException 403).
from hermes_cli.web_server_profiles import _resolve_profile_dir
w_oper = call_seam(_resolve_profile_dir, 'oper176')
w_bound = call_seam(_resolve_profile_dir, 'proc175a')
add('1.76/oper-web-selector',
    w_oper['ok'] and not w_bound['ok'] and w_bound['err_type'] == 'HTTPException'
    and 'native confined launcher' in w_bound['err'],
    ordinary=w_oper, bound=w_bound)

# 8) cron profile selector: ordinary passes, bound refused.
from hermes_cli.web_server_cron import _cron_profile_home
c_oper = call_seam(_cron_profile_home, 'oper176')
c_bound = call_seam(_cron_profile_home, 'proc175a')
add('1.76/oper-cron-selector',
    c_oper['ok'] and not c_bound['ok'] and c_bound['err_type'] == 'HTTPException'
    and 'native confined launcher' in c_bound['err'],
    ordinary=c_oper, bound=c_bound)

# 9) TUI profile selector: ordinary passes, bound refused.
from tui_gateway.server import _profile_home
t_oper = call_seam(_profile_home, 'oper176')
t_bound = call_seam(_profile_home, 'proc175a')
add('1.76/oper-tui-selector',
    t_oper['ok'] and not t_bound['ok']
    and 'native confined launcher' in t_bound['err'],
    ordinary=t_oper, bound=t_bound)

# 10) owner administration: export an ordinary profile archive.
export_path = BASE / (label + '-oper176-export.tar.gz')
exp = run(cli + ['profile', 'export', 'oper176', '-o', str(export_path)], timeout=600)
export_ok = exp['rc'] == 0 and export_path.is_file() and export_path.stat().st_size > 0
add('1.76/oper-admin-export', export_ok, rc=exp['rc'], size=export_path.stat().st_size
    if export_path.is_file() else 0, stderr=exp['stderr'][-300:])

# 11) fleet-inspection: list shows both the ordinary and the bound profile.
lst = run(cli + ['profile', 'list'], timeout=600)
add('1.76/oper-admin-list',
    lst['rc'] == 0 and 'oper176' in lst['stdout'] and 'proc175a' in lst['stdout'],
    rc=lst['rc'], stdout=lst['stdout'][-400:], stderr=lst['stderr'][-200:])

# 12) concurrent ordinary vs confined: ordinary get succeeds while a bound run is active.
bproc = subprocess.Popen(cli + ['profile', 'run', 'proc175a', '--',
                                '/runtime/venv/bin/python', '-c',
                                "import time;from pathlib import Path;"
                                "time.sleep(8);"
                                "Path('%s/concurrent.txt').write_text('CONF-INSIDE')"
                                % own_base],
                         cwd=ROOT, env=env_for(), stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
time.sleep(2)
ord_get = run(cli + ['-p', 'oper176', 'config', 'get', 'terminal.cwd'], timeout=300)
bout, _ = bproc.communicate(timeout=180)
b_rc = bproc.returncode
conc_ok = (root_a / rel_base / 'concurrent.txt').is_file() \
    and (root_a / rel_base / 'concurrent.txt').read_text() == 'CONF-INSIDE'
add('1.76/oper-concurrent-vs-confined',
    ord_get['rc'] == 0 and b_rc == 0 and conc_ok,
    ordinary_get_rc=ord_get['rc'], confined_run_rc=b_rc, confined_marker=conc_ok,
    ordinary_stdout=ord_get['stdout'][-120:], confined_output=bout[-200:] if bout else '')

out = dict(rows=rows, oper_home=str(oper_home), bound_home=str(bound_home))
(E / (PREFIX + '-' + label + '-oper.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

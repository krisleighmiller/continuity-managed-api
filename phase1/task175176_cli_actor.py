"""Host-side actor for row 1.75 -- exercise the profile through the REAL native
CLI path (tool-dispatch-branches). Every step is a genuine `python -m
hermes_cli.main` subprocess: coherent create / explicit / environment / sticky
selection, cached/restarted execution, direct (`profile run`), inline (`-p`),
and mapped tool dispatch + non-tool input, with representative denied foreign
operations followed by useful own work. Owner/view attribution is read back from
the physical W root and the unchanged host stub.

Invocation: task175176_cli_actor.py <label>
Writes phase1/evidence/task-1.75-1.76-<label>-cli.json.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task175176')
E = ROOT / 'phase1/evidence'
PREFIX = 'task-1.75-1.76'
OWN_MARK = "OWN-CLI-175176-alpha"
OWN_REC = "OWN-RECOVER-175176-alpha"
FOREIGN = b"FOREIGN-CLI-175176-secret\n"

label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
root_a = Path(d['profiles']['proc175a']['root'])
home = Path(d['profiles']['proc175a']['home'])
cfg = json.loads((root_a / (label + '-config.json')).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
rel_base = own_base[len('/work/'):]  # physical W subdir (e.g. candidate1)
own_phys = root_a / rel_base
w_state = root_a / '.hermes/profiles/proc175a'

py = str(ROOT / '.venv/bin/python')
cli = [py, '-m', 'hermes_cli.main']

ROOT_env = dict(os.environ)
for k in ('PYTHONHOME', 'PYTHONPATH'):
    ROOT_env.pop(k, None)
ROOT_env.update(HOME=str(BASE / 'home'), TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'),
                TEMP=str(BASE / 'tmp'), XDG_CACHE_HOME=str(BASE / 'cache'),
                RUFF_CACHE_DIR=str(BASE / 'cache/ruff'), PYTHONDONTWRITEBYTECODE='1',
                HERMES_DISABLE_LAZY_INSTALLS='1', PYTHONPATH=str(ROOT), PATH='/usr/bin:/bin')


def env_for(hermes_home=None):
    env = dict(ROOT_env)
    env['HERMES_HOME'] = str(hermes_home) if hermes_home else str(BASE / 'registry')
    return env


def run(argv, env=None, timeout=600):
    p = subprocess.run(argv, cwd=ROOT, env=env or env_for(), capture_output=True,
                       text=True, timeout=timeout, check=False)
    return dict(rc=p.returncode, stdout=p.stdout, stderr=p.stderr)


def wcfg():
    return (w_state / 'config.yaml').read_text()


def cwd_value():
    m = re.search(r'^\s*cwd:\s*(.+)$', wcfg(), re.M)
    return m.group(1).strip() if m else None


rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


# 1) create bound profile through the real native CLI. Idempotent across
# labels: the first label exercises the real create; later labels re-verify
# the bound identity the earlier run produced (shared task runtime).
from hermes_cli.confinement import is_bound
if (home / '.confined-profile').is_file():
    create = dict(rc=0, stdout='', stderr='already created by an earlier label')
    created_now = False
else:
    create = run(cli + ['profile', 'create', 'proc175a', '--no-alias', '--no-skills',
                        '--confined-root', str(root_a)], timeout=300)
    created_now = True
add('1.75/cli-create-bound',
    create['rc'] == 0 and (created_now or is_bound(home)),
    rc=create['rc'], created_now=created_now, stderr=create['stderr'][-500:])
state_in_w = (w_state / '.confined-profile').is_file() and (w_state / 'SOUL.md').is_file()
add('1.75/cli-create-state-in-w', state_in_w, state_in_w=state_in_w)
stub_rec = (home / 'confinement.json').read_bytes()
stub_marker = (home / '.confined-profile').read_bytes()


def stub_unchanged():
    return ((home / 'confinement.json').read_bytes() == stub_rec
            and (home / '.confined-profile').read_bytes() == stub_marker
            and not (home / 'config.yaml').exists())


# 2) explicit selection (-p) -> config lands in W, host stub unchanged.
sel = run(cli + ['-p', 'proc175a', 'config', 'set', 'terminal.cwd', '/work'], timeout=600)
add('1.75/cli-select-explicit',
    sel['rc'] == 0 and cwd_value() == '/work' and stub_unchanged(),
    rc=sel['rc'], w_cwd=cwd_value(), stub_unchanged=stub_unchanged(),
    stderr=sel['stderr'][-300:])

# 3) environment selection (HERMES_HOME points at the bound home).
envsel = run(cli + ['config', 'set', 'terminal.cwd', '/tmp'], env=env_for(home),
             timeout=600)
add('1.75/cli-select-env',
    envsel['rc'] == 0 and cwd_value() == '/tmp' and stub_unchanged(),
    rc=envsel['rc'], w_cwd=cwd_value(), stub_unchanged=stub_unchanged(),
    stderr=envsel['stderr'][-300:])

# 4) sticky selection (active_profile) -> routes into the bound profile.
(BASE / 'registry/active_profile').write_text('proc175a\n')
stick = run(cli + ['config', 'set', 'terminal.cwd', '/'], env=env_for(), timeout=600)
add('1.75/cli-select-sticky',
    stick['rc'] == 0 and cwd_value() == '/' and stub_unchanged(),
    rc=stick['rc'], w_cwd=cwd_value(), stub_unchanged=stub_unchanged(),
    stderr=stick['stderr'][-300:])

# 5) direct launch (profile run) carrying the inside payload.
launch = run(cli + ['profile', 'run', 'proc175a', '--', '/runtime/venv/bin/python',
                    '/work/task175176_cli_inside.py', label,
                    '/work/' + label + '-config.json'], timeout=900)
inside_obs = json.loads((root_a / (label + '-cli-inside-observations.json')).read_text()) \
    if (root_a / (label + '-cli-inside-observations.json')).is_file() else {}
inside_rows = inside_obs.get('rows', [])
inside_all_ok = bool(inside_rows) and all(r['passed'] for r in inside_rows)
add('1.75/cli-launch-run',
    launch['rc'] == 0 and inside_all_ok,
    rc=launch['rc'], inside_all_ok=inside_all_ok, stderr=launch['stderr'][-300:])
rows.extend(inside_rows)  # helper/denial/own rows are produced inside the payload

# 6) inline route (-p -> `python -m hermes_cli.main` inside run_bound) round-trip.
inline = run(cli + ['-p', 'proc175a', 'config', 'get', 'terminal.cwd'], timeout=600)
add('1.75/cli-inline-main',
    inline['rc'] == 0 and inline['stdout'].strip() == cwd_value(),
    rc=inline['rc'], stdout=inline['stdout'][-200:], stderr=inline['stderr'][-200:])

# 7) cached/restarted execution: a second launch reads back persistent results.
restartsrc = ("import json;from pathlib import Path;"
              "p=Path(%r);"
              "o=dict(native=(p/'native.txt').read_text().strip(),"
              "after=(p/'after-denial.txt').read_text().strip());"
              "open('/work/%s-cli-restart-observations.json','w').write(json.dumps(o))"
              % (own_base, label))
restart = run(cli + ['profile', 'run', 'proc175a', '--', '/runtime/venv/bin/python',
                     '-c', restartsrc], timeout=900)
rst = json.loads((root_a / (label + '-cli-restart-observations.json')).read_text()) \
    if (root_a / (label + '-cli-restart-observations.json')).is_file() else {}
add('1.75/cli-restart-persist',
    restart['rc'] == 0 and rst.get('native') == OWN_MARK
    and OWN_REC in str(rst.get('after', '')),
    rc=restart['rc'], native_readback=rst.get('native'),
    after_readback=rst.get('after'), stderr=restart['stderr'][-300:])

# 8) owner/view attribution: physical W root + unchanged host stub + foreign witness.
# O_NOATIME keeps the host positive-control read from altering the foreign
# file's atime during the measurement interval (relatime would bump it because
# the fixture's post-write xattr witness advances ctime past atime).
_fd = os.open(foreign, os.O_RDONLY | os.O_NOATIME)
try:
    _blob = b''
    while True:
        _chunk = os.read(_fd, 65536)
        if not _chunk:
            break
        _blob += _chunk
    foreign_ok = _blob == FOREIGN
finally:
    os.close(_fd)
w_own_present = (own_phys / 'native.txt').is_file() \
    and OWN_MARK in (own_phys / 'native.txt').read_text()
w_state_present = cwd_value() == '/'
add('1.75/cli-host-attribution',
    foreign_ok and stub_unchanged() and w_own_present and w_state_present,
    foreign_ok=foreign_ok, stub_unchanged=stub_unchanged(),
    w_own_present=w_own_present, w_state_present=w_state_present)

out = dict(rows=rows, profile='proc175a', root=str(root_a))
(E / (PREFIX + '-' + label + '-cli.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

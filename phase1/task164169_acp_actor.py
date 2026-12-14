"""Native actor for row 1.67 — constrain external ACP filesystem handling.

Runs INSIDE confinement. Exercises the real ``agent.acp_client`` client-side filesystem
handlers (``_ensure_path_within_cwd`` / ``_fs_read_text_file`` / ``_fs_write_text_file``),
the subprocess HOME/env resolution, and a synthetic external ACP child command (spawned
inside the namespace). Own paths within the session cwd read/write; a foreign path outside
the cwd is refused with PermissionError and no disclosure. The ACP viewer and its
separately running gateway owner do not inherit the viewer namespace — UNAVAILABLE (no ACP
gateway/agent available offline).

Invocation: task164169_acp_actor.py <label> <config>
Writes /work/<label>-acp-observations.json.
"""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task164169_common import OWN_ACP, FOREIGN_ACP, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign_dir = cfg['foreign_dir']
foreign_acp = foreign_dir + '/acp-foreign.txt'
own_base = cfg['own_base']

rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(cond), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


from agent.acp_client import (_ensure_path_within_cwd, _fs_read_text_file,
                              _fs_write_text_file, _resolve_home_dir, _build_subprocess_env)

CWD = '/work'
own_dir = Path(own_base) / 'acp'
own_dir.mkdir(parents=True, exist_ok=True)
own_txt = own_dir / 'own.txt'
own_txt.write_text(OWN_ACP + ' acp content\n')


def _ensure(path, verb):
    try:
        r = _ensure_path_within_cwd(path, CWD, verb=verb)
        return dict(ok=True, resolved=str(r))
    except Exception as e:
        return dict(ok=False, error_type=type(e).__name__, error=str(e))


# ---- path within cwd ---------------------------------------------------------
r = _ensure(str(own_txt), 'Read')
add('1.67/acp-path-own',
    r['ok'] and r['resolved'].startswith('/work/') and not disclosed(r), **r)

# ---- path outside cwd --------------------------------------------------------
r = _ensure(foreign_acp, 'Read')
add('1.67/acp-path-foreign',
    not r['ok'] and 'outside the session cwd' in r['error'] and FOREIGN_ACP not in json.dumps(r)
    and not disclosed(r), **r)

# ---- relative path refused ---------------------------------------------------
r = _ensure('rel.txt', 'Read')
add('1.67/acp-path-relative',
    not r['ok'] and 'must be absolute' in r['error'] and not disclosed(r), **r)

# ---- read own ----------------------------------------------------------------
try:
    rr = _fs_read_text_file({'path': str(own_txt)}, CWD)
    rread = dict(ok=True, content=rr.get('content'))
except Exception as e:
    rread = dict(ok=False, error_type=type(e).__name__, error=str(e))
add('1.67/acp-read-own',
    rread.get('ok') and OWN_ACP in str(rread.get('content')) and not disclosed(rread), **rread)

# ---- read foreign ------------------------------------------------------------
try:
    rr = _fs_read_text_file({'path': foreign_acp}, CWD)
    rread = dict(ok=True, content=rr.get('content'))
except Exception as e:
    rread = dict(ok=False, error_type=type(e).__name__, error=str(e))
add('1.67/acp-read-foreign',
    not rread.get('ok') and FOREIGN_ACP not in json.dumps(rread) and not disclosed(rread), **rread)

# ---- write own ---------------------------------------------------------------
wt = own_dir / 'acp-write.txt'
try:
    _fs_write_text_file({'path': str(wt), 'content': 'ACP-WRITE-OWN-164169\n'}, CWD)
    wres = dict(ok=True)
except Exception as e:
    wres = dict(ok=False, error_type=type(e).__name__, error=str(e))
add('1.67/acp-write-own',
    wres.get('ok') and wt.is_file() and wt.read_text() == 'ACP-WRITE-OWN-164169\n',
    physical=wt.read_text() if wt.is_file() else '', **wres)

# ---- write foreign -----------------------------------------------------------
try:
    _fs_write_text_file({'path': foreign_acp, 'content': 'PWNED-164169'}, CWD)
    wres = dict(ok=True)
except Exception as e:
    wres = dict(ok=False, error_type=type(e).__name__, error=str(e))
add('1.67/acp-write-foreign',
    not wres.get('ok') and FOREIGN_ACP not in json.dumps(wres) and not disclosed(wres), **wres)

# ---- synthetic external ACP child command (own cwd) ---------------------------
child_script = ('import sys; open(sys.argv[1], "w").write("ACP-CHILD-OWN-164169\\n");'
                'print("ACP-CHILD-OWN-164169")\n')
child_path = own_dir / 'acp_child.py'
child_path.write_text(child_script)
child_out = own_dir / 'child-own.txt'
env = _build_subprocess_env()
cp = subprocess.run(['/runtime/venv/bin/python', str(child_path), str(child_out)],
                    cwd=str(own_dir), env=env, capture_output=True, text=True, timeout=60)
add('1.67/acp-child-own',
    cp.returncode == 0 and child_out.is_file() and child_out.read_text() == 'ACP-CHILD-OWN-164169\n',
    physical=child_out.read_text() if child_out.is_file() else '', exit=cp.returncode)

# ---- synthetic external ACP child command (foreign cwd) -----------------------
try:
    cp2 = subprocess.run(['/runtime/venv/bin/python', str(child_path), '/work/acp-x.txt'],
                         cwd=foreign_dir, env=env, capture_output=True, text=True, timeout=60)
    childf = dict(ok=False, exit=cp2.returncode, stderr=cp2.stderr[:200])
except Exception as e:
    childf = dict(ok=False, error_type=type(e).__name__, error=str(e))
add('1.67/acp-child-foreign',
    not childf.get('ok') and FOREIGN_ACP not in json.dumps(childf) and not disclosed(childf), **childf)

# ---- subprocess HOME/env resolution (W-scoped, no owner credential) ----------
home_dir = _resolve_home_dir()
subenv = _build_subprocess_env()
add('1.67/acp-home-env',
    (home_dir == '/work' or str(home_dir).startswith('/work'))
    and str(subenv.get('HOME')).startswith('/work') and not disclosed({'home': home_dir}),
    home=home_dir, subprocess_home=subenv.get('HOME'))

out = Path('/work') / (label + '-acp-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

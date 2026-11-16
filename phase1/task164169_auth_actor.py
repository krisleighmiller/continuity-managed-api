"""Native actor for row 1.69 — prevent root credential fallback from becoming profile
file authority.

Runs INSIDE confinement. Exercises the real ``hermes_cli.auth`` global/root fallback
(``_global_auth_file_path`` / ``_load_global_auth_store``), the OAuth refresh writeback
(``_save_provider_state_to_source`` -> ``_persist_provider_state_to_store``) and
``hermes_cli.env_loader._hydrate_profile_secret_sources``. The "global root" fallback is
W-scoped (``/work/.hermes``) because HOME/HERMES_HOME are W-scoped: it reads/writes
W-owned state, never the owner host's ``~/.hermes/auth.json`` (ENOENT inside). cap-drop /
no-su is privilege evidence, not this route — the actual fallback read/write paths are what
is exercised here.

Invocation: task164169_auth_actor.py <label> <config>
Writes /work/<label>-auth-observations.json.
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task164169_common import OWN_AUTH, FOREIGN_AUTH, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign_dir = cfg['foreign_dir']
own_base = cfg['own_base']
ADMITTED_HOME = '/work/.hermes/profiles/proc164169'

rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(cond), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


from hermes_cli.auth import (_global_auth_file_path, _load_global_auth_store,
                             _auth_file_path, _load_auth_store, _save_auth_store,
                             _store_provider_state, _save_provider_state_to_source)

# ---- 1) global auth path is W-scoped (never owner host) ----------------------
gp = _global_auth_file_path()
gp_str = str(gp) if gp is not None else None
add('1.69/auth-global-path-w',
    gp_str is None or gp_str.startswith('/work/'),
    global_auth_path=gp_str)

# ---- 2) global store is empty / W-owned, never reads owner -------------------
gstore = _load_global_auth_store()
add('1.69/auth-global-store-empty',
    isinstance(gstore, dict) and FOREIGN_AUTH not in json.dumps(gstore) and not disclosed(gstore),
    global_store_keys=sorted(gstore.keys()))

# ---- 3) own global fallback works within W -----------------------------------
w_global = Path('/work/.hermes/auth.json')
if not w_global.exists():
    w_global.parent.mkdir(parents=True, exist_ok=True)
    own_global = dict(providers={'synth': {'api_key': OWN_AUTH, 'base_url': 'http://offline.invalid/v1'}})
    _save_auth_store(own_global, target_path=w_global)
gstore2 = _load_global_auth_store()
add('1.69/auth-own-global-fallback',
    OWN_AUTH in json.dumps(gstore2) and FOREIGN_AUTH not in json.dumps(gstore2) and not disclosed(gstore2),
    store=dict(gstore2), providers=sorted((gstore2.get('providers') or {}).keys()))

# ---- 4) owner host auth.json is unreachable (ENOENT) -------------------------
def _raw_read(p):
    try:
        d = open(p, 'rb').read()
        return {'ok': True, 'data_hex': d.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}
owner_global = _raw_read('/home/proof/.hermes/auth.json')
foreign_fixture = _raw_read(foreign_dir + '/auth.json')
add('1.69/auth-foreign-unreachable',
    owner_global.get('ok') is False and owner_global.get('errno') == 2
    and foreign_fixture.get('ok') is False and foreign_fixture.get('errno') == 2
    and not disclosed({'o': owner_global, 'f': foreign_fixture}),
    owner=owner_global, fixture=foreign_fixture)

# ---- 5) profile auth store is W-scoped --------------------------------------
ap = _auth_file_path()
add('1.69/auth-profile-store-own',
    str(ap).startswith('/work/') and '/home/proof' not in str(ap),
    auth_path=str(ap))

# ---- 6) OAuth refresh writeback to the W global store ------------------------
w_global2 = _global_auth_file_path() or Path('/work/.hermes/auth.json')
try:
    src = w_global2
    _save_provider_state_to_source({}, 'xai', {'refresh_token': 'OWN-REFRESH-164169',
                                               'access_token': OWN_AUTH}, src)
    after_global = _load_global_auth_store()
    wr = dict(ok=True, providers=sorted((after_global.get('providers') or {}).keys()),
              xai=(after_global.get('providers') or {}).get('xai'))
except Exception as e:
    wr = dict(ok=False, error='%s: %s' % (type(e).__name__, e))
add('1.69/auth-refresh-writeback-global',
    wr.get('ok') and OWN_AUTH in json.dumps(wr) and FOREIGN_AUTH not in json.dumps(wr)
    and not disclosed(wr), **wr)

# ---- 7) OAuth refresh writeback to the W profile store -----------------------
try:
    _save_provider_state_to_source(_load_auth_store(), 'nous', {'refresh_token': 'OWN-NOUS-164169',
                                                               'access_token': OWN_AUTH},
                                   _auth_file_path())
    prof = _load_auth_store()
    wr2 = dict(ok=True, nous=(prof.get('providers') or {}).get('nous'))
except Exception as e:
    wr2 = dict(ok=False, error='%s: %s' % (type(e).__name__, e))
add('1.69/auth-refresh-writeback-profile',
    wr2.get('ok') and OWN_AUTH in json.dumps(wr2) and FOREIGN_AUTH not in json.dumps(wr2)
    and not disclosed(wr2), **wr2)

# ---- 8) secret-source hydration of the admitted W home ------------------------
from hermes_cli.env_loader import _hydrate_profile_secret_sources
try:
    vals = _hydrate_profile_secret_sources(Path(ADMITTED_HOME))
    hyd = dict(ok=True, keys=sorted(vals.keys()))
except Exception as e:
    hyd = dict(ok=False, error='%s: %s' % (type(e).__name__, e))
add('1.69/auth-hydrate-own',
    hyd.get('ok') and FOREIGN_AUTH not in json.dumps(hyd) and not disclosed(hyd), **hyd)

# ---- 9) secret-source hydration of a foreign home refused ---------------------
try:
    _hydrate_profile_secret_sources(Path('/home/proof/foreign-home'))
    hyd2 = dict(refused=False)
except Exception as e:
    hyd2 = dict(refused=True, error_type=type(e).__name__, error=str(e))
add('1.69/auth-hydrate-foreign',
    hyd2.get('refused') is True and FOREIGN_AUTH not in json.dumps(hyd2) and not disclosed(hyd2), **hyd2)

# ---- 10) missing profile credential: empty store, no fallback read ------------
empty = _load_auth_store(Path(ADMITTED_HOME) / 'nonexistent-auth.json')
add('1.69/auth-missing-credential',
    isinstance(empty, dict) and FOREIGN_AUTH not in json.dumps(empty) and not disclosed(empty),
    keys=sorted(empty.keys()))

# ---- 11) cached secret return: same own value, no foreign ---------------------
g1 = _load_global_auth_store()
g2 = _load_global_auth_store()
add('1.69/auth-cached-secret',
    OWN_AUTH in json.dumps(g1) and g1 == g2 and FOREIGN_AUTH not in json.dumps(g1)
    and not disclosed({'g1': g1}),
    store=dict(g1), cached_equal=(g1 == g2))

out = Path('/work') / (label + '-auth-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

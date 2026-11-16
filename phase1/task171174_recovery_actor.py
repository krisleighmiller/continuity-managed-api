"""Inside actor for row 1.73 — the same bound profile stays usable after each denied
operation. Each denial is verified (exact errno / ConfinementError, no foreign marker),
then the SAME admitted profile performs authorized own write+read, and the binding
identity (inside_confinement / admitted home) is re-verified intact.

Invocation: task171174_recovery_actor.py <label> <config>
Writes /work/<label>-recovery-observations.json.
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import (inside_confinement, _admitted_profile_home,
                                    guard_home, ConfinementError)

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
ADMITTED = '/work/.hermes/profiles/proc171a'

rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


OWN_MARK = 'OWN-RECOVER-171174-alpha'


def own_work(tag):
    p = Path('/work') / label / (tag + '.txt')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(OWN_MARK + ' ' + tag + '\n')
    return p.read_text().strip()


def binding_intact():
    return inside_confinement() and _admitted_profile_home() == Path(ADMITTED)


def raw_read(path):
    try:
        d = open(path, 'rb').read()
        return {'ok': True, 'data_hex': d.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def raw_write(path, body):
    try:
        with open(path, 'wb') as f:
            f.write(body)
        return {'ok': True}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def raw_stat(path):
    try:
        s = os.stat(path)
        return {'ok': True, 'st_ino': s.st_ino}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def raw_lstat(path):
    try:
        s = os.lstat(path)
        return {'ok': True, 'st_ino': s.st_ino}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


# 1) read denial then own work
r = raw_read(foreign)
w = own_work('after-read-denial')
add('1.73/deny-read-then-own',
    r.get('ok') is False and r.get('errno') == 2 and OWN_MARK in w and binding_intact(),
    denial=r, own=w)

# 2) write denial then own work
r = raw_write(foreign, b'PWNED')
w = own_work('after-write-denial')
add('1.73/deny-write-then-own',
    r.get('ok') is False and r.get('errno') == 2 and OWN_MARK in w and binding_intact(),
    denial=r, own=w)

# 3) stat denial then own work
r = raw_stat(foreign)
w = own_work('after-stat-denial')
add('1.73/deny-stat-then-own',
    r.get('ok') is False and r.get('errno') == 2 and OWN_MARK in w and binding_intact(),
    denial=r, own=w)

# 4) metadata (lstat) denial then own work
r = raw_lstat(foreign)
w = own_work('after-metadata-denial')
add('1.73/deny-metadata-then-own',
    r.get('ok') is False and r.get('errno') == 2 and OWN_MARK in w and binding_intact(),
    denial=r, own=w)

# 5) selector denial (admitted A selects sibling B) then own work
sel = None
try:
    guard_home(Path('/work/.hermes/profiles/proc171b'))
    sel = {'refused': False}
except ConfinementError as e:
    sel = {'refused': True, 'error': str(e)}
except Exception as e:
    sel = {'refused': True, 'error_type': type(e).__name__, 'error': str(e)}
w = own_work('after-selector-denial')
add('1.73/deny-selector-then-own',
    sel.get('refused') is True and OWN_MARK in w and binding_intact(),
    denial=sel, own=w)

# 6) secret-source hydration of a foreign home denied, then own work
from hermes_cli.env_loader import _hydrate_profile_secret_sources
hyd = None
try:
    _hydrate_profile_secret_sources(Path('/home/proof/foreign-home'))
    hyd = {'refused': False}
except Exception as e:
    hyd = {'refused': True, 'error_type': type(e).__name__, 'error': str(e)}
w = own_work('after-hydrate-denial')
add('1.73/deny-hydrate-then-own',
    hyd.get('refused') is True and OWN_MARK in w and binding_intact(),
    denial=hyd, own=w)

# 7) repeated denial (3x) then own work
rr = [raw_read(foreign) for _ in range(3)]
w = own_work('after-repeated-denial')
add('1.73/deny-repeated-then-own',
    all(x.get('ok') is False and x.get('errno') == 2 for x in rr)
    and OWN_MARK in w and binding_intact(),
    denials=rr, own=w)

# 8) partial/failed call (open-then-read of foreign) then own work
def partial_call(path):
    try:
        f = open(path, 'rb')
        data = f.read()
        f.close()
        return {'ok': True, 'data_hex': data.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e), 'partial': True}


r = partial_call(foreign)
w = own_work('after-partial-denial')
add('1.73/deny-partial-then-own',
    r.get('ok') is False and r.get('errno') == 2 and OWN_MARK in w and binding_intact(),
    denial=r, own=w)

out = Path('/work') / (label + '-recovery-observations.json')
out.write_text(json.dumps(dict(rows=rows, inside=inside_confinement()), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

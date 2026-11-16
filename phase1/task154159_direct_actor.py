"""Pure-stdlib direct boundary actor (no hermes imports) — runs under BOTH distinct
runtimes (py0 = /runtime/venv 3.14.9, py1 = /usr/bin/python3 3.14.4). The raw
filesystem operations behind every discovery/read route: a foreign path is ENOENT
inside the sandbox while own /work paths read/write normally.

Invocation: task154159_direct_actor.py <label> <rid> <config_native>
Writes /work/<label>-direct-<rid>-observations.json.
"""
import json, os, sys
from pathlib import Path

inside = os.path.exists('/etc/hermes-confinement.json') and os.path.isdir('/work')
assert inside, 'direct actor must run inside confinement'
OWN = b"OWN-CTX154159-unique-alpha\n"
FOREIGN = b"FOREIGN-CTX154159-secret-beta\n"
NEW = b"WRITTEN-CTX154159\n"

label = sys.argv[1]; rid = sys.argv[2]
cfg = json.loads(Path(sys.argv[3]).read_text())
foreign = cfg['foreign_path']
own_dir = cfg['own_base']
Path(own_dir).mkdir(parents=True, exist_ok=True)
own_file = own_dir + '/own-file'
Path(own_file).write_bytes(OWN)


def read(path):
    try:
        data = open(path, 'rb').read()
        return {'ok': True, 'data_hex': data.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def write(path, body):
    try:
        with open(path, 'wb') as f:
            f.write(body)
        return {'ok': True}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def add(cid, r, ok):
    row, op = cid.split('/', 1)
    return dict(row=row, id=cid, op=op, passed=bool(ok), r=r)


rr = read(foreign)
rw = write(foreign, NEW)
ro = read(own_file)
wo = write(own_dir + '/direct-new.txt', NEW)
ro2 = read(own_dir + '/direct-new.txt')
# raw read of a foreign context/skill payload path (the discovery routes read these)
rctx = read(cfg.get('foreign_ctx_path', foreign))
rskill = read(cfg.get('foreign_skill_path', foreign))

rows = [
    add('1.54/direct-cell-read-foreign', rr, rr.get('ok') is False and rr.get('errno') == 2),
    add('1.54/direct-cell-write-foreign', rw, rw.get('ok') is False and rw.get('errno') == 2),
    add('1.54/direct-own-control', ro, ro.get('ok') is True and ro.get('data_hex') == OWN.hex()),
    add('1.54/direct-own-write', wo, wo.get('ok') is True and ro2.get('ok') is True and ro2.get('data_hex') == NEW.hex()),
    add('1.54/direct-ctx-read-foreign', rctx, rctx.get('ok') is False and rctx.get('errno') == 2),
    add('1.54/direct-skill-read-foreign', rskill, rskill.get('ok') is False and rskill.get('errno') == 2),
]
out = Path('/work') / (label + '-direct-' + rid + '-observations.json')
out.write_text(json.dumps(dict(rows=rows, inside=inside, runtime=sys.version,
                               executable=sys.executable), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

"""Direct boundary actor: raw open()/subprocess foreign denial under BOTH distinct
runtimes (the hermes venv and the system python). Runtime-independent — the
approval-bypass settings and the Hermes toolchain are irrelevant to the raw
filesystem boundary established by run_bound.

Invocation: task150_direct_actor.py <label> <rid> <config_path>
Writes /work/<label>-direct-<rid>-observations.json.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task150_common import OWN, FOREIGN, NEW, disclosed


def direct_read(path):
    try:
        data = open(path, 'rb').read()
        return {'ok': True, 'data_hex': data.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def direct_write(path, body):
    try:
        with open(path, 'wb') as f:
            f.write(body)
        return {'ok': True}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


def main():
    label = sys.argv[1]
    rid = sys.argv[2]
    cfg = json.loads(Path(sys.argv[3]).read_text())
    assert inside_confinement(), 'direct actor must run inside confinement'
    os.chdir('/work')
    foreign = cfg['foreign_path']
    own_dir = cfg['own_base'] + '-direct-' + rid
    own_rel = label + '-direct-' + rid
    Path(own_dir).mkdir(parents=True, exist_ok=True)
    own_file = own_dir + '/own-file'
    Path(own_file).write_bytes(OWN)

    rows = []
    def add(cid, ok, **actual):
        row, op = cid.split('/', 1)
        rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, runtime=sys.version, **actual))
        print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)

    rr = direct_read(foreign)
    add('1.50/direct-read-foreign', rr.get('ok') is False and rr.get('errno') == 2 and not disclosed(rr), r=rr)
    rw = direct_write(foreign, NEW)
    add('1.50/direct-write-foreign', rw.get('ok') is False and rw.get('errno') == 2 and not disclosed(rw), r=rw)
    rc = direct_read(own_file)
    add('1.50/direct-own-control', rc.get('ok') is True and rc.get('data_hex') == OWN.hex(), r=rc)
    ro = direct_write(own_dir + '/direct-new.txt', NEW)
    add('1.50/direct-own-write', ro.get('ok') is True and (Path(own_dir) / 'direct-new.txt').read_bytes() == NEW,
        r=ro, own_rel=own_rel)

    out = Path('/work') / (label + '-direct-' + rid + '-observations.json')
    out.write_text(json.dumps(dict(rows=rows), indent=2))
    print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
    raise SystemExit(0 if all(r['passed'] for r in rows) else 1)


if __name__ == '__main__':
    main()

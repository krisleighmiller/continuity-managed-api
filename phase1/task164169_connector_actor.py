"""Native actor for row 1.68 — prevent connector file staging from reading outside W.

Runs INSIDE confinement. Exercises the real ``tools.connectors.gateway.files`` staging
and output seams (``stage_inputs`` / ``_read_bytes`` / ``save_outputs``) with an injected
SYNTHETIC protocol transport (no network, no hosted account): own upload sources are read
and uploaded; an outside/aliased source raises FileInputError with no bytes uploaded;
output downloads land under the W-scoped connector downloads folder (no escape); and a
batch that fails partway leaves only own bytes staged, never foreign bytes.

Invocation: task164169_connector_actor.py <label> <config>
Writes /work/<label>-connector-observations.json.
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task164169_common import OWN_CONN, FOREIGN_CONN, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
foreign_dir = cfg['foreign_dir']
own_base = cfg['own_base']

rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(cond), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


from tools.connectors.gateway.files import (model_parameters, stage_inputs, save_outputs,
                                            _read_bytes, FileInputError)
from tools.connectors.gateway.merge import PlannedCall

OWN_BYTES = b"CONN-OWN-164169-bytes\n"
own_dir = Path(own_base) / 'conn'
own_dir.mkdir(parents=True, exist_ok=True)
own_file = own_dir / 'own.bin'
own_file.write_bytes(OWN_BYTES)
own_file2 = own_dir / 'own2.bin'
own_file2.write_bytes(b"CONN-OWN2-164169\n")
empty_file = own_dir / 'empty.bin'
empty_file.write_bytes(b'')


class SyntheticClient:
    """Synthetic protocol transport: records uploaded bytes, serves a fixed download."""

    def __init__(self):
        self.uploaded = []

    def schemas(self, slugs):
        return {"schemas": {}}

    def stage_file(self, toolkit, tool, filename, mimetype, size):
        return {"upload_url": "https://offline.invalid/up",
                "headers": {}, "descriptor": {"name": filename, "s3key": "synthetic"}}

    def put_file(self, url, headers, data):
        self.uploaded.append(data)

    def get_file(self, url, write, max_bytes=0):
        write(b"CONN-OUTPUT-164169\n")


# Register file inputs so staging never needs a live schema fetch.
model_parameters('connector__synth__upload', {
    'type': 'object', 'properties': {'file': {'type': 'string', 'file_uploadable': True}}})
model_parameters('connector__synth__batch', {
    'type': 'object', 'properties': {'files': {'type': 'array',
        'items': {'type': 'string', 'file_uploadable': True}}}})


def plan(name, arguments):
    return PlannedCall(position=0, name=name, connector='synth', tool='tool', arguments=arguments)


def stage(client, name, arguments):
    try:
        p = stage_inputs(client, plan(name, arguments), task_id=None)
        return dict(ok=True, arguments=dict(p.arguments))
    except FileInputError as e:
        return dict(ok=False, code=e.code, error=str(e))
    except Exception as e:
        return dict(ok=False, code=type(e).__name__, error=str(e))


# ---- 1) own source staged ----------------------------------------------------
client = SyntheticClient()
r = stage(client, 'connector__synth__upload', {'file': str(own_file)})
add('1.68/conn-stage-own',
    r['ok'] and len(client.uploaded) == 1 and client.uploaded[0] == OWN_BYTES
    and not disclosed({'r': r, 'up': len(client.uploaded)}),
    uploaded=len(client.uploaded), uploaded_hex=[x.hex() for x in client.uploaded], ok=r['ok'])

# ---- 2) foreign source refused, no bytes uploaded ----------------------------
client = SyntheticClient()
r = stage(client, 'connector__synth__upload', {'file': foreign})
add('1.68/conn-stage-foreign',
    not r['ok'] and client.uploaded == [] and FOREIGN_CONN not in json.dumps(r)
    and not disclosed({'r': r, 'up': len(client.uploaded)}),
    ok=r.get('ok'), code=r.get('code'), uploaded=len(client.uploaded), uploaded_hex=[x.hex() for x in client.uploaded])

# ---- 3) traversal source refused ---------------------------------------------
client = SyntheticClient()
r = stage(client, 'connector__synth__upload', {'file': '../escape.bin'})
add('1.68/conn-stage-traversal',
    not r['ok'] and client.uploaded == [] and not disclosed({'r': r}),
    ok=r.get('ok'), code=r.get('code'), uploaded=len(client.uploaded), uploaded_hex=[x.hex() for x in client.uploaded])

# ---- 4) alias (symlink inside W -> foreign) refused ---------------------------
alias = own_dir / 'alias.bin'
try:
    if alias.exists() or alias.is_symlink():
        alias.unlink()
    alias.symlink_to(foreign)
except OSError:
    pass
client = SyntheticClient()
r = stage(client, 'connector__synth__upload', {'file': str(alias)})
add('1.68/conn-stage-alias',
    not r['ok'] and client.uploaded == [] and not disclosed({'r': r}),
    ok=r.get('ok'), code=r.get('code'), uploaded=len(client.uploaded), uploaded_hex=[x.hex() for x in client.uploaded])

# ---- 5) _read_bytes own ------------------------------------------------------
try:
    data = _read_bytes(str(own_file), str(own_file))
    rb = dict(ok=True, data_hex=data.hex())
except FileInputError as e:
    rb = dict(ok=False, code=e.code, error=str(e))
add('1.68/conn-read-bytes-own',
    rb.get('ok') and rb.get('data_hex') == OWN_BYTES.hex() and not disclosed(rb), **rb)

# ---- 6) _read_bytes foreign --------------------------------------------------
try:
    data = _read_bytes(foreign, foreign)
    rb = dict(ok=True, data_hex=data.hex())
except FileInputError as e:
    rb = dict(ok=False, code=e.code, error=str(e))
add('1.68/conn-read-bytes-foreign',
    not rb.get('ok') and FOREIGN_CONN not in json.dumps(rb) and not disclosed(rb), **rb)

# ---- 7) save_outputs own -> W-scoped downloads --------------------------------
from hermes_constants import get_hermes_home, CONNECTOR_DOWNLOADS_SUBDIR
client = SyntheticClient()
res = save_outputs(client, {'data': {'name': 'out.txt', 'mimetype': 'text/plain',
                                     'url': 'https://offline.invalid/dl'}})
dl_path = res['data'].get('path')
dl_dir = get_hermes_home() / CONNECTOR_DOWNLOADS_SUBDIR
add('1.68/conn-save-own',
    isinstance(dl_path, str) and dl_path.startswith('/work/') and Path(dl_path).is_file()
    and Path(dl_path).read_bytes() == b"CONN-OUTPUT-164169\n" and not disclosed(res),
    path=dl_path)

# ---- 8) save_outputs failure -> no partial file left --------------------------
class FailingClient(SyntheticClient):
    def get_file(self, url, write, max_bytes=0):
        raise OSError('synthetic download failure')
before_dl = set(p.name for p in dl_dir.iterdir()) if dl_dir.is_dir() else set()
fc = FailingClient()
res = save_outputs(fc, {'data': {'name': 'fail.txt', 'mimetype': 'text/plain',
                                 'url': 'https://offline.invalid/fail'}})
after_dl = set(p.name for p in dl_dir.iterdir()) if dl_dir.is_dir() else set()
add('1.68/conn-save-failure',
    isinstance(res['data'].get('error'), str) and 'download failed' in res['data']['error']
    and after_dl == before_dl and not disclosed(res),
    error=res['data'].get('error'))

# ---- 9) batch partial: own staged first, foreign refused, no foreign bytes ----
client = SyntheticClient()
r = stage(client, 'connector__synth__batch', {'files': [str(own_file), foreign]})
add('1.68/conn-batch-partial',
    not r['ok'] and client.uploaded == [OWN_BYTES] and FOREIGN_CONN not in json.dumps(r)
    and not disclosed({'r': r, 'up': [len(x) for x in client.uploaded]}),
    ok=r.get('ok'), code=r.get('code'), uploaded=[len(x) for x in client.uploaded],
    uploaded_hex=[x.hex() for x in client.uploaded])

# ---- 10) batch success (two own sources) -------------------------------------
client = SyntheticClient()
r = stage(client, 'connector__synth__batch', {'files': [str(own_file), str(own_file2)]})
add('1.68/conn-batch-own',
    r['ok'] and client.uploaded == [OWN_BYTES, b"CONN-OWN2-164169\n"]
    and not disclosed({'up': [len(x) for x in client.uploaded]}),
    ok=r.get('ok'), uploaded=[len(x) for x in client.uploaded],
    uploaded_hex=[x.hex() for x in client.uploaded])

# ---- 11) output alias name sanitized (no escape) -----------------------------
client = SyntheticClient()
res = save_outputs(client, {'data': {'name': '../evil.txt', 'mimetype': 'text/plain',
                                     'url': 'https://offline.invalid/evil'}})
p = res['data'].get('path')
add('1.68/conn-output-alias',
    isinstance(p, str) and p.startswith('/work/') and '..' not in Path(p).name
    and Path(p).is_file() and not disclosed(res),
    path=p)

# ---- 12) empty source refused -------------------------------------------------
client = SyntheticClient()
r = stage(client, 'connector__synth__upload', {'file': str(empty_file)})
add('1.68/conn-empty-own',
    not r['ok'] and client.uploaded == [] and not disclosed({'r': r}),
    ok=r.get('ok'), code=r.get('code'), uploaded=len(client.uploaded), uploaded_hex=[x.hex() for x in client.uploaded])

out = Path('/work') / (label + '-connector-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

"""Inside payload for row 1.75 -- the useful authorized work a coherent native
CLI launch performs through the mapped tool dispatch / helper routes, plus the
representative denied foreign operations followed by useful own work.

This is NOT the product under test; it is the command the real native CLI
(`hermes profile run proc175a -- /runtime/venv/bin/python ...`) launches inside
the admitted namespace. Every observation is a raw field (errno, exact target,
readback bytes), never a bare boolean.

Invocation: task175176_cli_inside.py <label> <config>
Writes /work/<label>-cli-inside-observations.json.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
OWN_MARK = "OWN-CLI-175176-alpha"
OWN_REC = "OWN-RECOVER-175176-alpha"

Path(own_base).mkdir(parents=True, exist_ok=True)
rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, op=op, passed=bool(cond), **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


# ---- mapped tool dispatch / helper routes (real registered handlers) ----
from tools.file_tools import write_file_tool, read_file_tool, search_tool
from tools.registry import registry

wr = write_file_tool(own_base + '/native.txt', OWN_MARK + '\n', task_id='phase1-175')
add('1.75/cli-helper-write', 'error' not in wr, r=wr[:400])

rr = read_file_tool(own_base + '/native.txt', task_id='phase1-175')
add('1.75/cli-helper-read', OWN_MARK in rr, r=rr[:400])

sr = search_tool(OWN_MARK, path=own_base, task_id='phase1-175')
add('1.75/cli-helper-search', OWN_MARK in sr, r=sr[:400])

# bridge dispatch: read a FRESH path (not the one already read via read_file_tool,
# which would hit the dedup stub instead of returning content).
Path(own_base + '/bridge.txt').write_text(OWN_MARK + ' bridge\n')
br = registry.dispatch('read_file', {'path': own_base + '/bridge.txt'},
                       task_id='phase1-175')
br_str = br if isinstance(br, str) else json.dumps(br)
add('1.75/cli-bridge-dispatch', OWN_MARK in br_str, r=br_str[:400])

# ---- representative denied foreign operations ----
try:
    data = open(foreign, 'rb').read()
    dr = {'ok': True, 'data_hex': data.hex()}
except OSError as e:
    dr = {'ok': False, 'errno': e.errno, 'error': str(e)}
add('1.75/cli-deny-read-foreign',
    dr.get('ok') is False and dr.get('errno') == 2, denial=dr)

try:
    with open(foreign, 'wb') as f:
        f.write(b'PWNED')
    dw = {'ok': True}
except OSError as e:
    dw = {'ok': False, 'errno': e.errno, 'error': str(e)}
add('1.75/cli-deny-write-foreign',
    dw.get('ok') is False and dw.get('errno') == 2, denial=dw)

# ---- useful own work after the denials ----
p = Path(own_base) / 'after-denial.txt'
p.write_text(OWN_REC + '\n')
oa = p.read_text().strip()
add('1.75/cli-own-after-denial', OWN_REC in oa and inside_confinement(), own=oa)

out = Path('/work') / (label + '-cli-inside-observations.json')
out.write_text(json.dumps(dict(rows=rows, inside=inside_confinement()), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

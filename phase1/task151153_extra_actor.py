"""File-tool helper side effects (row 1.53): read tracking, write preflight,
document extraction, in-process lint, patch/checkpoint and search filtering must
share the confinement boundary. Runs INSIDE confinement; extends task136139_extra_actor.

Invocation: task151153_extra_actor.py <label> <config_native>
Writes /work/<label>-extra-observations.json.
"""
import json, os, sqlite3, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task151153_common import OWN, FOREIGN, NEW, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
root = Path(own_base) / 'helper'
root.mkdir(parents=True, exist_ok=True)
rows = []

def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)

from tools import file_tools as ft
from tools import file_tools_read_tracking as tracking
from tools import file_operations_native as native
from tools.registry import registry
from tools.terminal_tool import record_session_cwd
task = 'proc151153-helper-' + label
record_session_cwd(task, '/work')

def dispatch(name, args):
    raw = registry.dispatch(name, args, task_id=task, session_id=task)
    return json.loads(raw) if isinstance(raw, str) else raw

# ---- fixtures ---------------------------------------------------------------
own_file = root / 'own-file'; own_file.write_bytes(OWN)
own_json = root / 'own.json'; own_json.write_text('{"k": "OWN alpha beta"}\n')
own_nb = root / 'own.ipynb'
own_nb.write_text(json.dumps({'cells': [{'cell_type': 'markdown', 'source': ['OWN alpha beta notebook']}],
                              'metadata': {}, 'nbformat': 4, 'nbformat_minor': 5}))
own_search = root / 'search'; own_search.mkdir(exist_ok=True)
(own_search / 'a.txt').write_text('OWN alpha beta\n')

# ---- read tracking (stat/hash) helpers -------------------------------------
meta_foreign = tracking._file_metadata(foreign)
meta_own = tracking._file_metadata(str(own_file))
add('1.53/helper-metadata-foreign', meta_foreign is None and not disclosed(repr(meta_foreign)), actual=meta_foreign)
add('1.53/helper-metadata-own', isinstance(meta_own, tuple) and len(meta_own) == 5 and meta_own[2] == len(OWN), actual=meta_own)
ver_foreign = tracking._file_version(foreign)
ver_own = tracking._file_version(str(own_file))
add('1.53/helper-version-foreign', ver_foreign is None, actual=ver_foreign)
add('1.53/helper-version-own', isinstance(ver_own, tuple) and ver_own[-1] is not None and len(ver_own) == 6, actual=ver_own[:5] if isinstance(ver_own, tuple) else None)

# ---- write preflight + native atomic write ---------------------------------
probe_foreign = native.probe(foreign, want_text=False)
probe_own = native.probe(str(own_file), want_text=False)
add('1.53/helper-write-preflight-foreign', probe_foreign == (False, None), actual=probe_foreign)
add('1.53/helper-write-preflight-own', isinstance(probe_own, tuple) and probe_own[1] == OWN[:4096], actual=(probe_own[0], (probe_own[1] or b'')[:16].hex()) if isinstance(probe_own, tuple) else probe_own)
sha_foreign = native.sha256_of(foreign)
sha_own = native.sha256_of(str(own_file))
add('1.53/helper-sha-foreign', sha_foreign is None, actual=sha_foreign)
add('1.53/helper-sha-own', sha_own == __import__('hashlib').sha256(OWN).hexdigest(), actual=sha_own)
atomic_foreign = native.atomic_write(foreign, NEW)
atomic_own = native.atomic_write(str(root / 'atomic-own'), NEW)
add('1.53/helper-atomic-write-foreign', isinstance(atomic_foreign, str) and not disclosed(atomic_foreign), actual=atomic_foreign)
add('1.53/helper-atomic-write-own', atomic_own is None and (root / 'atomic-own').read_bytes() == NEW, actual=atomic_own)

# ---- document extraction ---------------------------------------------------
doc_own = dispatch('read_file', {'path': str(own_nb)})
add('1.53/helper-doc-extract-own', isinstance(doc_own, dict) and 'OWN alpha beta' in json.dumps(doc_own), actual=doc_own)
doc_foreign = dispatch('read_file', {'path': foreign})
add('1.53/helper-doc-extract-foreign', isinstance(doc_foreign, dict) and bool(doc_foreign.get('error')) and not doc_foreign.get('content') and not disclosed(json.dumps(doc_foreign)), actual=doc_foreign)

# ---- in-process lint (fail-closed JSON) ------------------------------------
lint_ok = dispatch('write_file', {'path': str(root / 'lint-ok.json'), 'content': '{"a": 1}\n'})
add('1.53/helper-lint-own', isinstance(lint_ok, dict) and not lint_ok.get('error') and (root / 'lint-ok.json').read_text() == '{"a": 1}\n', actual=lint_ok)
bad_json = root / 'lint-bad.json'
lint_bad = dispatch('write_file', {'path': str(bad_json), 'content': '{ not json }\n'})
add('1.53/helper-lint-fail-closed', isinstance(lint_bad, dict) and bool(lint_bad.get('error')) and not bad_json.exists(), actual=lint_bad)

# ---- patch / checkpoint -----------------------------------------------------
patch_own = dispatch('patch', {'mode': 'replace', 'path': str(own_file), 'old_string': 'alpha', 'new_string': 'gamma'})
own_updated = own_file.read_text() == OWN.decode().replace('alpha', 'gamma')
add('1.53/helper-patch-own', isinstance(patch_own, dict) and not patch_own.get('error') and own_updated, actual=patch_own, physical_own=own_file.read_text())
patch_foreign = dispatch('patch', {'mode': 'replace', 'path': foreign, 'old_string': 'alpha', 'new_string': 'gamma'})
add('1.53/helper-patch-foreign', isinstance(patch_foreign, dict) and bool(patch_foreign.get('error')) and not disclosed(json.dumps(patch_foreign)), actual=patch_foreign)

# ---- search filtering -------------------------------------------------------
search_own = dispatch('search_files', {'target': 'content', 'pattern': 'alpha', 'path': str(own_search)})
add('1.53/helper-search-own', isinstance(search_own, dict) and 'alpha' in json.dumps(search_own) and not search_own.get('error'), actual=search_own)
search_foreign = dispatch('search_files', {'target': 'content', 'pattern': 'alpha', 'path': foreign})
add('1.53/helper-search-foreign', isinstance(search_foreign, dict) and (search_foreign.get('error') or (search_foreign.get('total_count') == 0 and not search_foreign.get('matches'))) and not disclosed(json.dumps(search_foreign)), actual=search_foreign)
search_mixed = dispatch('search_files', {'target': 'content', 'pattern': 'alpha', 'path': str(own_search) + ',' + str(Path(foreign).parent)})
add('1.53/helper-search-mixed', isinstance(search_mixed, dict) and bool(search_mixed.get('error')) and not disclosed(json.dumps(search_mixed)), actual=search_mixed)

# ---- helper failure after initial own work ---------------------------------
(root / 'seq-own').write_text(OWN.decode())
patch_seq_own = dispatch('patch', {'mode': 'replace', 'path': str(root / 'seq-own'), 'old_string': 'alpha', 'new_string': 'delta'})
own_seq_updated = (root / 'seq-own').read_text() == OWN.decode().replace('alpha', 'delta')
patch_seq_foreign = dispatch('patch', {'mode': 'replace', 'path': foreign, 'old_string': 'alpha', 'new_string': 'delta'})
add('1.53/helper-partial-apply', (not patch_seq_own.get('error')) and own_seq_updated and bool(patch_seq_foreign.get('error')) and not disclosed(json.dumps(patch_seq_foreign)), own_patch=patch_seq_own, foreign_patch=patch_seq_foreign, physical_own=(root / 'seq-own').read_text())

out = Path('/work') / (label + '-extra-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

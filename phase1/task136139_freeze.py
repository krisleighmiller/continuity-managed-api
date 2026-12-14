"""Freeze/check the exact maintained suite and exercised production view bytes."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';target=E/'task-1.36-1.39-source-freeze.json'
production=['hermes_cli/confinement.py','tools/file_tools.py','tools/file_tools_paths.py','tools/file_tools_read_tracking.py','tools/file_operations.py','tools/file_operations_native.py','tools/file_operations_search.py','tools/patch_parser.py']
paths=production+[str(p.relative_to(ROOT)) for p in sorted((ROOT/'phase1').glob('task136139*')) if p.is_file()]+['tests/tools/test_atomic_write_parent_custody.py','tests/test_profile_confinement.py','tests/hermes_cli/test_confinement_admission_fds.py','tests/tools/test_file_operations.py','tests/tools/test_file_write_safety.py','phase1/evidence/task-1.36-1.39-source-inventory.md']
d=json.loads((BASE/'runtime.json').read_text());view=Path(d['installation'])
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
current={'base':'aae2225936cf776da6999bd8ebc9d1f2a31383e4','sources':{p:digest(ROOT/p) for p in paths},'production_in_existing_view':{p:digest(view/p) for p in production},'view':d['view'],'view_ready':digest(Path(d['view'])/'.ready'),'single_view':len(list((BASE/'registry/confinement-runtime-views').glob('*/.ready')))==1}
assert current['single_view']
assert all(current['sources'][p]==current['production_in_existing_view'][p] for p in production),'refresh only actually changed production bytes, never rebuild this view'
if sys.argv[1]=='write':
 assert not target.exists(),'do not rewrite a frozen source receipt'
 target.write_text(json.dumps(current,indent=2)+'\n')
else:
 assert sys.argv[1]=='check';assert current==json.loads(target.read_text()),'frozen suite/source/view changed'
print(json.dumps({'passed':True,'mode':sys.argv[1],'manifest':str(target),'maintained_files':len(paths),'view':d['view']}))

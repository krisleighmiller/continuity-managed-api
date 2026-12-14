"""Reproduce one task-owned view without installs; reuse existing view during review."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence'
assert Path(sys.executable).absolute()==ROOT/'.venv/bin/python'
for n in ['home','registry','work','tmp']:(BASE/n).mkdir(parents=True,exist_ok=True)
receipt=E/'task-1.35-runtime-reuse.json'
if receipt.exists():
    d=json.loads(receipt.read_text());assert Path(d['view']).is_dir(),'retained receipt points to cleaned runtime; explicitly archive/replace the receipt before fresh preparation'
else:
    # Root-source import is used only to materialize public bytes, never to admit overlapping W.
    sys.path.insert(0,str(ROOT));os.environ.update(HOME=str(BASE/'home'),HERMES_HOME=str(BASE/'registry'),TMPDIR=str(BASE/'tmp'))
    from hermes_cli import confinement as c
    view=c._runtime_view(BASE/'registry/profiles/rename135');d={'view':str(view),'key':c._runtime_key(),'registry':str(BASE/'registry'),'work':str(BASE/'work'),'installation':str(view/'runtime/hermes')}
    env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
    code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';print(c.__file__);c.create_bound_profile("rename135",'+repr(d['work'])+')'
    p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True)
    (BASE/'prepare-admission.log').write_text(p.stdout+p.stderr);(BASE/'prepare-admission.exit').write_text(str(p.returncode)+'\n');assert p.returncode==0,p.stdout+p.stderr;receipt.write_text(json.dumps(d,indent=2)+'\n')
assert len(list((BASE/'registry/confinement-runtime-views').glob('*/.ready')))==1
for name in ['tools/file_operations.py','tools/patch_parser.py']:
    assert (ROOT/name).read_bytes()==(Path(d['installation'])/name).read_bytes(),'prepared product bytes differ; do not silently refresh frozen candidate'
for name in ['common','actor']:(Path(d['work'])/('task135_'+name+'.py')).write_bytes((ROOT/'phase1'/('task135_'+name+'.py')).read_bytes())
# Task-local adaptation of canonical runner: suppress whole-repo compileall, preserve task temp/env and label.
s=(ROOT/'scripts/run_tests.sh').read_text().replace('SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"','SCRIPT_DIR="'+str(ROOT/'scripts')+'"')
s=s.replace('"$PYTHON" -m compileall -q -j 0 -- $(git ls-files \'*.py\') >/dev/null 2>&1 || true',': # task135: no whole-repo bytecode writes')
s=s.replace('  TZ=UTC \\', '  PYTHONDONTWRITEBYTECODE=1 \\\n  HERMES_DISABLE_LAZY_INSTALLS=1 \\\n  TMPDIR="'+str(BASE/'tmp')+'" \\\n  TZ=UTC \\')
s=s.replace('for _test_var in HERMES_TEST_IMAGE','for _test_var in TASK135_PATCH_LABEL HERMES_TEST_IMAGE')
parallel=(ROOT/'scripts/run_tests_parallel.py').read_text().replace('_DURATIONS_FILE = \"test_durations.json\"','_DURATIONS_FILE = '+repr(str(BASE/'test_durations.json')))
parallel_path=BASE/'run_tests_parallel.py';parallel_path.write_text(parallel)
s=s.replace('\"$SCRIPT_DIR/run_tests_parallel.py\"','\"'+str(parallel_path)+'\"')
p=BASE/'run-tests.sh';p.write_text(s);p.chmod(0o755)
print(json.dumps({'runtime':d,'python':sys.executable,'single_view':True,'runner':str(p)}))

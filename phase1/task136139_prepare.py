"""One checkout-owned runtime, no installs or review-time rebuilds."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence'
for n in ['home','tmp','registry','work']:(BASE/n).mkdir(parents=True,exist_ok=True)
os.environ.update(HOME=str(BASE/'home'),HERMES_HOME=str(BASE/'registry'),TMPDIR=str(BASE/'tmp'),PYTHONDONTWRITEBYTECODE='1',HERMES_DISABLE_LAZY_INSTALLS='1')
(BASE/'work/.task136139/tmp').mkdir(parents=True,exist_ok=True)
receipt=BASE/'runtime.json'
if receipt.exists():
 d=json.loads(receipt.read_text());assert Path(d['view']).is_dir()
else:
 sys.path.insert(0,str(ROOT))
 from hermes_cli import confinement as c
 view=c._runtime_view(BASE/'registry/profiles/aliases136139')
 d={'view':str(view),'key':c._runtime_key(),'registry':str(BASE/'registry'),'work':str(BASE/'work'),'installation':str(view/'runtime/hermes')}
 env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
 code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';c.create_bound_profile("aliases136139",'+repr(d['work'])+')'
 p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True)
 (BASE/'admission.log').write_text(p.stdout+p.stderr);(BASE/'admission.exit').write_text(str(p.returncode)+'\n');assert p.returncode==0,p.stdout+p.stderr
 receipt.write_text(json.dumps(d,indent=2)+'\n')
assert len(list((BASE/'registry/confinement-runtime-views').glob('*/.ready')))==1
print(json.dumps(d))

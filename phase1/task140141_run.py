"""Environment-safe entry point, durable true exits for independent execution."""
import json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task140141';E=ROOT/'phase1/evidence'
for name in ('home','tmp','cache'):(BASE/name).mkdir(parents=True,exist_ok=True)
env=dict(os.environ)
for key in ('PYTHONPATH','PYTHONHOME'):env.pop(key,None)
env.update(HOME=str(BASE/'home'),TMPDIR=str(BASE/'tmp'),TMP=str(BASE/'tmp'),TEMP=str(BASE/'tmp'),XDG_CACHE_HOME=str(BASE/'cache'),RUFF_CACHE_DIR=str(BASE/'cache/ruff'),PYTHONDONTWRITEBYTECODE='1',HERMES_DISABLE_LAZY_INSTALLS='1')
if sys.argv[1]=='inventory':
    from task140141_common import inventory
    cases=inventory();(E/'task-1.40-1.41-inventory.json').write_text(json.dumps(cases,indent=2)+'\n')
    print(json.dumps({'cases':len(cases),'rows':{r:len([c for c in cases if c['row']==r]) for r in ('1.40','1.41')}}));raise SystemExit(0)
label=sys.argv[1];assert label.replace('-','').isalnum()
stem=E/f'task-1.40-1.41-{label}-execution'
assert not Path(str(stem)+'.exit').exists() and not Path(str(stem)+'.log').exists(),'fresh label required'
argv=[str(ROOT/'.venv/bin/python'),str(ROOT/'phase1/task140141_suite.py'),label]+sys.argv[2:]
with Path(str(stem)+'.log').open('w') as f:p=subprocess.run(argv,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n')
Path(str(stem)+'.json').write_text(json.dumps(dict(argv=argv,cwd=str(ROOT),environment={k:env[k] for k in ('HOME','TMPDIR','TMP','TEMP','XDG_CACHE_HOME','RUFF_CACHE_DIR','PYTHONDONTWRITEBYTECODE','HERMES_DISABLE_LAZY_INSTALLS')},unset=['PYTHONPATH','PYTHONHOME'],exit=p.returncode),indent=2)+'\n')
print(json.dumps(dict(label=label,exit=p.returncode,log=str(stem)+'.log')),flush=True)
raise SystemExit(p.returncode)

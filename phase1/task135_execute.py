"""Serial implementer/parent commands with real logs and exit receipts; no reviewer."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();stages=sys.argv[2:] or ['main','check','patch','supplement'];assert set(stages)<=set(['main','check','patch','supplement'])
env=dict(os.environ);env.pop('PYTHONPATH',None);env.pop('PYTHONHOME',None);env.update(HOME=str(BASE/'home'),TMPDIR=str(BASE/'tmp'),TMP=str(BASE/'tmp'),TEMP=str(BASE/'tmp'),HERMES_DISABLE_LAZY_INSTALLS='1',PYTHONDONTWRITEBYTECODE='1',HERMES_PYTHON=str(ROOT/'.venv/bin/python'),TASK135_PATCH_LABEL=label+'-patchreg')
commands={'main':[str(ROOT/'.venv/bin/python'),'phase1/task135_suite.py',label],'check':[str(ROOT/'.venv/bin/python'),'phase1/task135_check.py',label],'patch':[str(BASE/'run-tests.sh'),'phase1/task135_patch_regression.py','-j','1','--file-retries','0','--file-timeout','1800','--basetemp='+str(BASE/('pytest-'+label+'-patchreg')),'-p','no:cacheprovider','-q'],'supplement':[str(ROOT/'.venv/bin/python'),'phase1/task135_supplement.py',label]}
results=[]
for stage in stages:
 stem=E/('task-1.35-'+label+'-'+stage+'-command');log=Path(str(stem)+'.log');receipt=Path(str(stem)+'.exit');assert not log.exists() and not receipt.exists(),'use a fresh label'
 with log.open('w') as stream:p=subprocess.run(commands[stage],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
 receipt.write_text(str(p.returncode)+'\n');results.append({'stage':stage,'command':commands[stage],'exit':p.returncode,'log':str(log)});print(json.dumps(results[-1]),flush=True)
(E/('task-1.35-'+label+'-execution.json')).write_text(json.dumps(results,indent=2)+'\n');raise SystemExit(0 if all(r['exit']==0 for r in results) else 1)

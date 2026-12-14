"""Serial durable stage launcher, no commit/cleanup or acceptance side effects."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum()
env=dict(os.environ);env.pop('PYTHONPATH',None);env.pop('PYTHONHOME',None);env.update(HOME=str(BASE/'home'),TMPDIR=str(BASE/'tmp'),TMP=str(BASE/'tmp'),TEMP=str(BASE/'tmp'),PYTHONDONTWRITEBYTECODE='1',HERMES_DISABLE_LAZY_INSTALLS='1',HERMES_PYTHON=str(ROOT/'.venv/bin/python'))
py=str(ROOT/'.venv/bin/python')
commands={s:[py,'phase1/task136139_'+s+'.py',label] for s in ['matrix','links','races','extra','documents','oracle']}
commands['regression']=[str(BASE/'run-tests.sh'),'phase1/task136139_regression.py','tests/tools/test_atomic_write_parent_custody.py','-j','1','--file-retries','0','--file-timeout','240','--basetemp='+str(BASE/('pytest-'+label)),'-p','no:cacheprovider','-rP','-q']
commands['atomic']=[str(BASE/'run-tests.sh'),'tests/tools/test_file_operations.py','tests/tools/test_file_write_safety.py','-j','1','--file-retries','0','--file-timeout','240','--basetemp='+str(BASE/('pytest-atomic-'+label)),'-p','no:cacheprovider','-rP','-q','-k','TestAtomicWrite']
stages=sys.argv[2:] or list(commands);results=[]
for stage in stages:
 stem=E/('task-1.36-1.39-'+label+'-stage-'+stage);log=Path(str(stem)+'.log');receipt=Path(str(stem)+'.exit');assert not log.exists() and not receipt.exists(),'fresh label required'
 with log.open('w') as stream:p=subprocess.run(commands[stage],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
 receipt.write_text(str(p.returncode)+'\n');results.append({'stage':stage,'argv':commands[stage],'exit':p.returncode,'log':str(log),'receipt':str(receipt)});print(json.dumps(results[-1]),flush=True)
 if p.returncode:break
report={'passed':len(results)==len(stages) and all(r['exit']==0 for r in results),'stages':stages,'results':results,'independent_review':False,'acceptance':False}
(E/('task-1.36-1.39-'+label+'-execution.json')).write_text(json.dumps(report,indent=2)+'\n');raise SystemExit(not report['passed'])

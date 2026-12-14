"""Serial full OPTION1 integration/reviewer entry. Never commits or removes runtime."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-final-execution.json');assert not target.exists()
env=dict(os.environ);env.pop('PYTHONPATH',None);env.pop('PYTHONHOME',None);env.update(HOME=str(BASE/'home'),TMPDIR=str(BASE/'tmp'),TMP=str(BASE/'tmp'),TEMP=str(BASE/'tmp'),HERMES_DISABLE_LAZY_INSTALLS='1',PYTHONDONTWRITEBYTECODE='1',HERMES_PYTHON=str(ROOT/'.venv/bin/python'),TASK135_PATCH_LABEL=label+'-patchreg')
py=str(ROOT/'.venv/bin/python');runner=str(BASE/'run-tests.sh')
def tests(stage,*paths,selection=None):
 result=[runner,*paths,'-j','1','--file-retries','0','--file-timeout','1800','--basetemp='+str(BASE/('pytest-'+label+'-'+stage)),'-p','no:cacheprovider','-q']
 if selection:result+=['-k',selection]
 return result
commands={
 'prepare':[py,'phase1/task135_prepare.py'],
 'main':[py,'phase1/task135_suite.py',label],
 'check':[py,'phase1/task135_check.py',label],
 'patch':tests('patch','phase1/task135_patch_regression.py'),
 'supplement':[py,'phase1/task135_supplement.py',label],
 'flags':[py,'phase1/task135_flags.py',label],
 'directory':[py,'phase1/task135_directory_probe.py',label],
 'runtime':[py,'phase1/task135_runtime_witness.py',label],
 'probe':[py,'phase1/task135_option1_probe.py',label],
 'parser':tests('parser','tests/tools/test_patch_move_source_validation.py','tests/tools/test_patch_parser.py',selection='move'),
 'aliases':tests('aliases','tests/tools/test_patch_parser_path_aliases.py'),
 'atomic':tests('atomic','tests/test_atomic_replace_symlinks.py'),
 'oracle':[py,'phase1/task135_option1_oracle_checks.py',label],
 'overlay':[py,'phase1/task135_overlay_probe.py',label],
}
stages=sys.argv[2:] or list(commands);assert all(s in commands for s in stages);results=[]
for stage in stages:
 stem=E/('task-1.35-'+label+'-final-'+stage);log=Path(str(stem)+'.log');receipt=Path(str(stem)+'.exit');assert not log.exists() and not receipt.exists(),'fresh label required'
 with log.open('w') as stream:p=subprocess.run(commands[stage],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
 receipt.write_text(str(p.returncode)+'\n');r={'stage':stage,'argv':commands[stage],'exit':p.returncode,'log':str(log),'receipt':str(receipt)};results.append(r);print(json.dumps(r),flush=True)
 # A semantic failure is retained, not hidden by continuing to an acceptance claim.
 # Each stage already records raw data; unaffected later stages can be selected
 # explicitly after diagnosis, never duplicated while an earlier job is alive.
 if p.returncode!=0:break
target.write_text(json.dumps({'contract':'OPTION1','independent_execution':False,'meaning':'implementer uses this command; parent executes it independently under a fresh label','requested_stages':stages,'results':results,'passed':len(results)==len(stages) and all(r['exit']==0 for r in results)},indent=2)+'\n');raise SystemExit(0 if len(results)==len(stages) and all(r['exit']==0 for r in results) else 1)

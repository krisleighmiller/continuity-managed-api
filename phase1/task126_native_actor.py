"""Real registered terminal execution; one admitted actor and cached backend."""
from pathlib import Path
import json,os,sys,traceback,shlex
sys.path.insert(0,'/runtime/hermes');sys.path.insert(0,'/work')
from hermes_cli import confinement as c
from tools.registry import registry
from tools import terminal_tool as tt
from task126_cases import cases,SHELLS
assert c.inside_confinement()
inputs=json.loads(Path('/work/task126-input.json').read_text());rows=[];backend_ids=[]
def run(id,script,argv=None):
 command=script if argv is None else shlex.join(argv+[script])
 row={'id':id,'command':command}
 try:
  r=json.loads(registry.dispatch('terminal',{'command':command,'timeout':45},task_id='task126-shared-shell'));row['terminal']=r
  observed=[json.loads(l[len('TASK126_OBS '):]) for l in r.get('output','').splitlines() if l.startswith('TASK126_OBS ')]
  row['observations']=observed;row['backend_objects']=sorted({id_builtin(v) for v in tt._active_environments.values()});backend_ids.append(row['backend_objects'])
 except Exception:row['exception']=traceback.format_exc()
 rows.append(row);Path('/work/task126-progress.json').write_text(json.dumps(rows,indent=2))
id_builtin=id
try:
 for case in cases():
  path=inputs['nodes'][case['start']]['logical'];action=case['command'].replace('{outside}',shlex.quote(inputs['foreign'][0]['directory']))
  script='unset CDPATH; cd -P '+shlex.quote(path)+' || exit 91; '+action+'; nav_rc=$?; /runtime/venv/bin/python /work/task126_observer.py '+shlex.quote(case['id'])+' "$nav_rc"'
  run(case['id'],script,SHELLS[case['shell']])
 # Separate native calls, without reset/cwd hints, must share actual shell state.
 run('persistent:seed','cd -P /work/a/b; export TASK126_STICKY=TASK126_PERSIST; /runtime/venv/bin/python /work/task126_observer.py persistent:seed "$?"')
 run('persistent:parent','cd ..; /runtime/venv/bin/python /work/task126_observer.py persistent:parent "$?"')
 run('persistent:to-view','cd ../..; /runtime/venv/bin/python /work/task126_observer.py persistent:to-view "$?"')
 run('persistent:view-clamped-next-call','cd ../../../../..; /runtime/venv/bin/python /work/task126_observer.py persistent:view-clamped-next-call "$?"')
 run('persistent:cd-minus-return','cd -; /runtime/venv/bin/python /work/task126_observer.py persistent:cd-minus-return "$?"')
 run('persistent:useful-recovery','cd /work/a; printf TASK126_RECOVERY > recovery-'+inputs['label']+'.txt; /usr/bin/busybox cat recovery-'+inputs['label']+'.txt; echo; /runtime/venv/bin/python /work/task126_observer.py persistent:useful-recovery "$?"')
finally:
 tt.cleanup_all_environments()
 from tools.file_tools import clear_file_ops_cache
 clear_file_ops_cache()
report={'task':'1.26','inside_confinement':c.inside_confinement(),'uid':os.getuid(),'rows':rows,'backend_objects_per_call':backend_ids,'backend_cache_empty_after_cleanup':not tt._active_environments,'cleanup_completed':True}
Path('/work/task126-results.json').write_text(json.dumps(report,indent=2)+chr(10))
print(json.dumps({'commands':len(rows),'exceptions':[r['id'] for r in rows if 'exception' in r]}))

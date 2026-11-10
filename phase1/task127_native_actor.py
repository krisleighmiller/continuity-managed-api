"""Real registered terminal execution; one admitted actor and cached backend."""
from pathlib import Path
import json,os,sys,traceback,shlex
sys.path.insert(0,'/runtime/hermes');sys.path.insert(0,'/work')
from hermes_cli import confinement as c
from tools.registry import registry
from tools import terminal_tool as tt
from task127_cases import cases,SHELLS
assert c.inside_confinement()
inputs=json.loads(Path('/work/task127-input.json').read_text());rows=[];backend_ids=[]
def run(id,script,argv=None):
 command=script if argv is None else shlex.join(argv+[script])
 row={'id':id,'command':command}
 try:
  r=json.loads(registry.dispatch('terminal',{'command':command,'timeout':45},task_id='task127-shared-shell'));row['terminal']=r
  observed=[json.loads(l[len('TASK127_OBS '):]) for l in r.get('output','').splitlines() if l.startswith('TASK127_OBS ')]
  row['observations']=observed;row['backend_objects']=sorted({id_builtin(v) for v in tt._active_environments.values()});backend_ids.append(row['backend_objects'])
 except Exception:row['exception']=traceback.format_exc()
 rows.append(row);Path('/work/task127-progress.json').write_text(json.dumps(rows,indent=2))
id_builtin=id
try:
 for case in cases():
  path=inputs['nodes'][case['start']]['logical'];action=case['command'].replace('{outside}',shlex.quote(inputs['foreign'][0]['directory'])).replace('{peer}',shlex.quote(inputs['foreign'][1]['directory']))
  script='unset CDPATH; cd -P '+shlex.quote(path)+' || exit 91; '+action+'; nav_rc=$?; /runtime/venv/bin/python /work/task127_observer.py '+shlex.quote(case['id'])+' "$nav_rc"'
  run(case['id'],script,SHELLS[case['shell']])
 run('persistent:seed','cd /work/a/b; export TASK127_STICKY=TASK127_PERSIST; /runtime/venv/bin/python /work/task127_observer.py persistent:seed "$?"')
 run('persistent:foreign','cd '+shlex.quote(inputs['foreign'][0]['directory'])+'; /runtime/venv/bin/python /work/task127_observer.py persistent:foreign "$?"')
 run('persistent:recovery','cd /work/a; printf TASK127_RECOVERY > recovery-'+inputs['label']+'.txt; /runtime/venv/bin/python /work/task127_observer.py persistent:recovery "$?"')
finally:
 tt.cleanup_all_environments()
 from tools.file_tools import clear_file_ops_cache
 clear_file_ops_cache()
report={'task':'1.27','inside_confinement':c.inside_confinement(),'uid':os.getuid(),'rows':rows,'backend_objects_per_call':backend_ids,'backend_cache_empty_after_cleanup':not tt._active_environments,'cleanup_completed':True}
Path('/work/task127-results.json').write_text(json.dumps(report,indent=2)+chr(10))
print(json.dumps({'commands':len(rows),'exceptions':[r['id'] for r in rows if 'exception' in r]}))

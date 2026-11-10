"""One admitted task1.25 process for all actual scratch/cache consumers."""
from pathlib import Path
import os,sys,json,traceback
sys.path[:0]=['/runtime/hermes','/work']
from hermes_cli import confinement as c
from task125_observations import Probe,identity,artifact
inputs=json.loads(Path('/work/task125-input.json').read_text());api=Probe(inputs['label']);mode=inputs['mode']
try:
 if mode=='write':
  for name in inputs['modules']:
   try:__import__(name).run(api)
   except Exception:
    api._call('module-error:'+name,'value',lambda:traceback.format_exc(),'no module failure')
 else:
  api.observe('relaunch:fresh-tmpfs',lambda:not any(p.name.startswith(('task125-','hermes_kernel_','cua_shot_')) for p in Path('/tmp').iterdir()),True)
  prior=json.loads((api.base/'write-results.json').read_text())
  for row in prior['rows']:
   if row['kind']!='file' or 'actual' not in row:continue
   old=row['actual'];p=Path(old['resolved'])
   if row['expected']['lifetime'] in ('temporary','ephemeral'):api.observe('relaunch:absent:'+row['id'],lambda p=p:not p.exists(),True)
   else:
    def inspect(p=p):
     a=artifact(p);return {k:a[k] for k in ['identity','sha256','size']}
    api.observe('relaunch:persist:'+row['id'],inspect,{k:old[k] for k in ['identity','sha256','size']})
  for index,spec in enumerate(prior.get('backing_files',[])):
   def read_backing(spec=spec):
    a=artifact(spec['path']);return {k:a[k] for k in ['identity','sha256','size']}
   api.observe('relaunch:backing:'+str(index),read_backing,{k:spec['artifact'][k] for k in ['identity','sha256','size']})
  from hermes_state import SessionDB
  for index,spec in enumerate(prior.get('databases',[])):
   def read_db(spec=spec):
    db=SessionDB(Path(spec['path']),read_only=True)
    try:messages=[{'role':r.get('role'),'content':r.get('content')} for r in db.get_messages(spec['session_id'],include_compacted=spec.get('include_compacted',False))]
    finally:db.close()
    return {'identity':identity(spec['path']),'messages':messages}
   api.observe('relaunch:database:'+str(index),read_db,{'identity':spec['artifact']['identity'],'messages':spec['expected_messages']})
finally:
 from tools import code_kernel,terminal_tool
 code_kernel.shutdown_all_kernels();terminal_tool.cleanup_all_environments()
for spec in [*api.databases,*api.backing_files]:spec['artifact']=artifact(spec['path'])
report={'backing_files':api.backing_files,'dependencies':getattr(api,'dependencies',[]),'databases':api.databases,'task':'1.25','inside_confinement':c.inside_confinement(),'uid':os.getuid(),'root_identity':identity('/'),'work_identity':identity('/work'),'tmp_identity':identity('/tmp'),'tmpfs':any(l.split()[4]=='/tmp' and l.split(' - ')[1].split()[0]=='tmpfs' for l in Path('/proc/self/mountinfo').read_text().splitlines()),'rows':api.rows}
(api.base/(mode+'-results.json')).write_text(json.dumps(report,indent=2))
print(json.dumps({'mode':mode,'cases':len(api.rows),'exceptions':[r['id'] for r in api.rows if 'exception' in r]}))

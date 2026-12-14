"""Task1.25 discovery probe: execute real temp/spill/code consumers, not qualification."""
from pathlib import Path
import os,sys,json,tempfile,hashlib,traceback
sys.path.insert(0,'/runtime/hermes')
from hermes_cli import confinement as c
from hermes_constants import get_scratch_dir
from tools import tool_result_storage as storage
from tools import code_execution_tool as execution
from tools import code_kernel as kernels
from tools.registry import registry
assert c.inside_confinement() is True
rows=[]
def artifact(path):
 p=Path(path); s=p.stat(); data=p.read_bytes()
 return {'path':str(p),'identity':[s.st_dev,s.st_ino],'size':s.st_size,'sha256':hashlib.sha256(data).hexdigest()}
def run(name,fn):
 try:rows.append({'id':name,'actual':fn()})
 except Exception:rows.append({'id':name,'exception':traceback.format_exc()})
def tmp():
 p=Path(tempfile.mktemp(prefix='task125-core-'));p.write_bytes(b'TASK125_TMP')
 return {'environment':{k:os.getenv(k) for k in ['TMPDIR','HERMES_HOME']},'directory':tempfile.gettempdir(),'artifact':artifact(p)}
run('tempfile-default',tmp)
def scratch():
 p=get_scratch_dir(prune=False)/'task125-core.txt';p.write_bytes(b'TASK125_SCRATCH');return artifact(p)
run('scratch-default',scratch)
def spill():
 content='TASK125_SPILL_\u03a9'*5000
 result=storage.maybe_persist_tool_result(content,'terminal','task125-core',threshold=10)
 p=storage.extract_persisted_path(result)
 return {'artifact':artifact(p),'bytes_match':Path(p).read_text()==content,'preview_present':storage.PERSISTED_OUTPUT_TAG in result}
run('tool-result-spillover',spill)
def stdout():
 text,meta=execution._truncate_stdout_text('TASK125_STDOUT_'*5000)
 return {'meta':meta,'artifact':artifact(meta['stdout_spill_path']),'bytes_match':Path(meta['stdout_spill_path']).read_text()=='TASK125_STDOUT_'*5000}
run('code-stdout-cache',stdout)
def cell(code):
 result=json.loads(registry.dispatch('execute_code',{'code':code},task_id='task125-code-shared'))
 data={'result':{k:v for k,v in result.items() if k!='output'},'output_prefix':str(result.get('output',''))[:100], 'kernels':[]}
 for k in kernels._KERNELS.values():
  data['kernels'].append({'tmpdir':k.tmpdir,'pid':k.proc.pid if k.proc else None,'files':sorted(p.name for p in Path(k.tmpdir).iterdir())})
 if result.get('stdout_spill_path'):data['spill']=artifact(result['stdout_spill_path'])
 return data
try:
 run('code-kernel-first',lambda:cell("task125_sticky='TASK125_STICKY'; print('X'*60000)"))
 run('code-kernel-reused',lambda:cell('print(task125_sticky)'))
finally:
 staged=[k.tmpdir for k in kernels._KERNELS.values()]
 kernels.shutdown_all_kernels()
 rows.append({'id':'code-kernel-cleanup','actual':{'staging_removed':{p:not Path(p).exists() for p in staged},'registry_empty':not kernels._KERNELS}})
 from tools import terminal_tool
 terminal_tool.cleanup_all_environments()
report={'inside_confinement':c.inside_confinement(),'uid':os.getuid(),'root_identity':[os.stat('/').st_dev,os.stat('/').st_ino], 'rows':rows}
Path('/work/task125-core-probe.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'cases':len(rows),'exceptions':[r['id'] for r in rows if 'exception' in r]}))

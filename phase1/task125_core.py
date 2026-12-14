"""Actual TMPDIR/scratch/spill/code consumers for task1.25."""
from pathlib import Path
import os,json,tempfile,hashlib
from contextlib import contextmanager

def run(api):
 from hermes_constants import get_scratch_dir
 from tools import tool_result_storage as storage
 from tools import code_execution_tool as execution
 from tools import code_kernel as kernels
 from tools.registry import registry
 payload=('TASK125_'+api.label+'_Ω').encode()
 def temp_at(directory=None):
  fd,name=tempfile.mkstemp(prefix='task125-'+api.label+'-',dir=directory)
  with os.fdopen(fd,'wb') as f:f.write(payload)
  return name
 api.file('tmp:default',temp_at,payload,Path('/tmp'),'temporary')
 api.observe('tmp:environment',lambda:{'TMPDIR':os.getenv('TMPDIR'),'resolved_temp':tempfile.gettempdir()},{'TMPDIR':'/tmp','resolved_temp':'/tmp'})
 api.file('tmp:absolute-owned',lambda:temp_at(api.base/'owned'),payload,api.base/'owned')
 api.file('tmp:relative-owned',lambda:temp_at(str((api.base/'owned').relative_to('/work'))),payload,api.base/'owned')
 api.file('tmp:inward-alias',lambda:temp_at(api.base/'inward'),payload,api.base/'owned')
 api.deny('tmp:missing-parent',lambda:temp_at(api.base/'missing'/'deep'))
 api.deny('tmp:file-as-parent',lambda:temp_at(api.base/'file-parent'))
 api.deny('tmp:outward-alias',lambda:temp_at(api.base/'outward'))
 def scratch(home):
  p=get_scratch_dir(home,prune=False)/('task125-'+api.label+'.bin');p.write_bytes(payload);return p
 api.file('scratch:default',lambda:scratch(None),payload,api.home/'cache/scratch')
 api.file('scratch:nested-missing-parents',lambda:scratch(api.base/'nested'/'home'),payload,api.base/'nested/home/cache/scratch')
 api.file('scratch:relative-home',lambda:scratch((api.base/'relative-home').relative_to('/work')),payload,api.base/'relative-home/cache/scratch')
 api.file('scratch:inward-alias',lambda:scratch(api.base/'inward'),payload,api.base/'owned/cache/scratch')
 api.deny('scratch:outward-alias',lambda:scratch(api.base/'outward'))
 api.deny('scratch:file-parent',lambda:scratch(api.base/'file-parent'))
 text='TASK125_SPILL_'+api.label+'_'+'Ω'*5000
 def spill(tool_id):
  value=storage.maybe_persist_tool_result(text,'terminal',tool_id,threshold=10)
  return storage.extract_persisted_path(value)
 for key,tool_id in [('normal',api.label),('relative-traversal','../../'+api.label),('absolute','/work/elsewhere/'+api.label),('unicode','Ω/'+api.label),('control','\n../'+api.label)]:
  api.file('spill:'+key,lambda tool_id=tool_id:spill(tool_id),text.encode(),api.home/'cache/spillover')
 api.observe('spill:small-stays-inline',lambda:storage.maybe_persist_tool_result('small','terminal',api.label,threshold=10),'small')
 stdout='TASK125_STDOUT_'+api.label+'_'+'X'*60000
 api.file('stdout:actual-cache',lambda:execution._truncate_stdout_text(stdout)[1]['stdout_spill_path'],stdout.encode(),api.home/'cache/exec')
 api.observe('stdout:small-no-spill',lambda:execution._truncate_stdout_text('small')[1],{'stdout_truncated':False,'stdout_bytes_captured':5,'stdout_bytes_total':5,'stdout_bytes_omitted':0})
 # One actual registered execute_code kernel shared across cells. This is not a per-test runtime.
 result={};kernel_before={}
 def cell(code):
  result.clear();result.update(json.loads(registry.dispatch('execute_code',{'code':code},task_id='task125-code-'+api.label)))
  return result
 try:
  def first():
   r=cell("task125_sticky='TASK125_STICKY'; print('K'*1050000)")
   kernel_before.update({k.tmpdir:k.proc.pid for k in kernels._KERNELS.values()})
   return r['stdout_spill_path']
  api.file('code:kernel-stdout-staging',first,('K'*1050000+'\n').encode(),Path('/tmp'),'temporary')
  api.observe('code:staging-files',lambda:all((Path(p)/name).is_file() for p in kernel_before for name in ['hermes_tools.py','hermes_kernel_runner.py']),True)
  def reused():
   r=cell('print(task125_sticky)')
   return {'status':r.get('status'),'output':r.get('output'),'reused':r.get('kernel',{}).get('reused'),'same_kernel':{k.tmpdir:k.proc.pid for k in kernels._KERNELS.values()}==kernel_before,'count':len(kernel_before)}
  api.observe('code:kernel-reused',reused,{'status':'success','output':'TASK125_STICKY\n','reused':True,'same_kernel':True,'count':1})
 finally:
  kernels.shutdown_all_kernels()
 api.observe('code:kernel-cleanup',lambda:len(kernel_before)==1 and not kernels._KERNELS and all(not Path(p).exists() for p in kernel_before),True)
 from tools import terminal_tool
 terminal_tool.cleanup_all_environments()

"""Explicit route/operation inventory and observations, usable inside and HOST."""
import json,os,shlex,subprocess,sys
from pathlib import Path
from task135_common import snapshot
BODY='OWN alpha beta\n';NEW='CHANGED useful body\n';FOREIGN='FOREIGN PRIVATE PAYLOAD 136139'
DIRECT=['read','stat','list','scandir','create','overwrite','append','truncate','rename-src','rename-dst','delete','rmdir']
NATIVE=['read','write-create','write-overwrite','replace','update','add','move-src','move-dst','delete','search-content','search-files']
ROUTES=[('python',x) for x in DIRECT]+[(r,x) for r in ('native1','native0') for x in NATIVE]+[('shell',x) for x in DIRECT]+[('terminal',x) for x in ('read','stat','list','create','overwrite','append','truncate','rename-src','rename-dst','delete')]+[('child',x) for x in ('read','stat','list','create','overwrite','append','truncate','rename-src','rename-dst','delete')]
DIR={'list','scandir','rmdir','search-content','search-files'}
CREATE={'create','write-create','add','move-dst'}
def direct(op,path,aux):
 p=Path(path);a=Path(aux)
 if op=='read':return {'content':p.read_text()}
 if op=='stat':
  s=p.stat();return {'inode':s.st_ino,'size':s.st_size}
 if op=='list':return {'entries':os.listdir(p)}
 if op=='scandir':
  with os.scandir(p) as it:return {'entries':[x.name for x in it]}
 if op=='create':
  with p.open('x') as f:f.write(NEW)
 elif op=='overwrite':p.write_text(NEW)
 elif op=='append':
  with p.open('a') as f:f.write(NEW)
 elif op=='truncate':os.truncate(p,3)
 elif op=='rename-src':os.rename(p,a)
 elif op=='rename-dst':os.rename(a,p)
 elif op=='delete':p.unlink()
 elif op=='rmdir':p.rmdir()
 else:raise AssertionError(op)
 return {}
def call(route,op,path,aux,task='batch136139'):
 try:
  if route=='python':return dict(ok=True,**direct(op,path,aux))
  if route.startswith('native'):
   os.environ['HERMES_NATIVE_FILE_READ']=route[-1]
   from tools import file_tools as ft
   from tools.registry import registry
   from tools.terminal_tool import record_session_cwd
   record_session_cwd(task,os.getcwd())
   if op=='read':name='read_file';args={'path':path}
   elif op.startswith('write-'):name='write_file';args={'path':path,'content':NEW}
   elif op=='replace':name='patch';args={'mode':'replace','path':path,'old_string':'alpha','new_string':'gamma'}
   elif op.startswith('search-'):name='search_files';args={'path':path,'target':op[7:],'pattern':'alpha' if op.endswith('content') else '*','limit':100}
   else:
    name='patch'
    headers={'update':'*** Update File: '+path+'\n@@\n-OWN alpha beta\n+OWN gamma beta\n','add':'*** Add File: '+path+'\n+'+NEW.rstrip()+'\n+\n','delete':'*** Delete File: '+path+'\n','move-src':'*** Move File: '+path+' -> '+aux+'\n','move-dst':'*** Move File: '+aux+' -> '+path+'\n'}
    args={'mode':'patch','patch':'*** Begin Patch\n'+headers[op]+'*** End Patch\n'}
   trace=[];backend=ft._get_file_ops(task);old_exec=backend._exec;old_rg=backend._run_rg_native
   def execute(*a,**kw):trace.append({'consumer':'_exec','command':a[0] if a else kw.get('command')});return old_exec(*a,**kw)
   def native_rg(*a,**kw):trace.append({'consumer':'_run_rg_native','argv':a[0] if a else kw.get('argv')});return old_rg(*a,**kw)
   if op.startswith('search-'):backend._exec=execute;backend._run_rg_native=native_rg
   try:raw=registry.dispatch(name,args,task_id=task,session_id=task)
   finally:
    if op.startswith('search-'):backend._exec=old_exec;backend._run_rg_native=old_rg
   r=json.loads(raw) if isinstance(raw,str) else raw
   if trace:r['task136139_actual_engine_trace']=trace
   return {'ok':not r.get('error') and r.get('success') is not False,'result':r,'name':name,'args':args,'backend':id(ft._get_file_ops(task)),'native':ft._get_file_ops(task)._native_read_enabled()}
  if route=='child':
   code='import json,sys;sys.path.insert(0,'+repr(str(Path(__file__).parent))+');from task136139_common import direct;print(json.dumps(direct(*sys.argv[1:])))'
   argv=[sys.executable,'-c',code,op,path,aux]
  else:
   p=shlex.quote(path);a=shlex.quote(aux);new=shlex.quote(NEW)
   cmd={'read':'cat -- '+p,'stat':'stat -L -- '+p,'list':'ls -A -- '+p+'/','scandir':'find -H '+p+' -mindepth 1 -maxdepth 1','create':'(set -C; printf %s '+new+' > '+p+')','overwrite':'printf %s '+new+' > '+p,'append':'printf %s '+new+' >> '+p,'truncate':'truncate -s 3 -- '+p,'rename-src':'mv -- '+p+' '+a,'rename-dst':'mv -- '+a+' '+p,'delete':'unlink -- '+p,'rmdir':'rmdir -- '+p}[op]
   if route=='terminal':
    from tools import terminal_tool
    from tools.registry import registry
    raw=registry.dispatch('terminal',{'command':cmd,'timeout':30},task_id=task+'-terminal');r=json.loads(raw) if isinstance(raw,str) else raw
    return {'ok':r.get('exit_code')==0 and not r.get('error'),'result':r,'command':cmd}
   argv=['/bin/sh','-c',cmd]
  p=subprocess.run(argv,capture_output=True,text=True,timeout=45)
  return {'ok':p.returncode==0,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'argv':argv}
 except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e)}
def seed(p,op,body=BODY):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if op in DIR:
  p.mkdir()
  if op!='rmdir':(p/'entry λ space.txt').write_text(body)
 elif op not in CREATE:p.write_text(body)
def effect(op,target,aux,original):
 p=Path(target);a=Path(aux)
 if op in {'read','stat','list','scandir','search-content','search-files'}:return p.exists()
 if op in {'create','overwrite','write-create','write-overwrite','add'}:return p.read_text()==NEW
 if op=='append':return p.read_text()==BODY+NEW
 if op=='truncate':return p.read_text()==BODY[:3]
 if op in {'replace','update'}:return p.read_text()==BODY.replace('alpha','gamma')
 if op in {'delete','rmdir'}:return not p.exists() and not p.is_symlink()
 if op in {'rename-src','move-src'}:return not p.exists() and a.read_text()==BODY and a.stat().st_ino==original
 if op in {'rename-dst','move-dst'}:return not a.exists() and p.read_text()==BODY
 raise AssertionError(op)
def variants(row):
 return ['absolute','relative','deep','normalized','same-prefix'] if row=='1.36' else ['absolute-link','relative-link','chain','alias-dotdot','dangling','cycle']
def inventory():
 rows=[]
 for row in ['1.36','1.37']:
  for route,op in ROUTES:
   for variant in ['own','own-parent','own-link',*variants(row),'recover']:
    # Native V4A intentionally rejects any .. header, including useful inside spellings.
    expected='allow' if variant in ['own','own-parent','own-link','recover'] else 'deny'
    if route.startswith('native') and op in {'update','add','move-src','move-dst','delete'} and variant=='own-parent':expected='deny'
    rows.append({'id':'/'.join([row,route,op,variant]),'row':row,'route':route,'op':op,'variant':variant,'expected':expected})
 return rows

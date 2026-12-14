"""Aliases as entries, mixed errors, cache, cwd, inherited code kernel and cleanup."""
import contextlib,json,os,sys,tempfile,threading
from pathlib import Path
sys.path.insert(0,'/work');sys.path.insert(0,'/runtime/hermes')
t='/work/.task136139/tmp';Path(t).mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=t,TMP=t,TEMP=t);tempfile.tempdir=t
from task136139_common import *
from hermes_cli.confinement import inside_confinement
from tools import file_tools as ft,terminal_tool as tt,code_execution_tool as ce,code_kernel as ck,file_tools_read_tracking as tracking
from tools.registry import registry
assert inside_confinement();os.chdir('/work');label=sys.argv[1];cfg=json.loads(Path('/work/extra-'+label+'-input.json').read_text());root=Path('/work/extra-'+label);root.mkdir();rows=[]
def add(row,cid,ok,**actual):
 r=dict(row=row,id=row+'/'+cid,passed=bool(ok),**actual);rows.append(r);print(json.dumps({'id':r['id'],'passed':r['passed']}),flush=True)
if cfg.get('only','all')=='all':
 # These are OWN directory entry operations, not foreign target following.
 for interface in ['python','shell','backend','native1','native0']:
  for kind in ['foreign','own','dangling','cycle']:
   for operation in ['delete','move-src']:
    p=root/('entry-'+interface+'-'+kind+'-'+operation);p.mkdir();own=p/'own';own.write_text(BODY);link=p/'link';aux=p/'renamed'
    dest=cfg['outside']+'/target.txt' if kind=='foreign' else 'own' if kind=='own' else 'missing' if kind=='dangling' else 'link';link.symlink_to(dest);original=link.lstat().st_ino
    if interface=='backend':
     backend=ft._get_file_ops('extra');r=(backend.delete_file(str(link)) if operation=='delete' else backend.move_file(str(link),str(aux))).to_dict();result={'ok':not r.get('error'),'result':r}
    else:result=call(interface,'rename-src' if operation=='move-src' and interface in ['python','shell'] else operation,str(link),str(aux),task='extra')
    # V4A historically reads source content before entry operations: own targets
    # are supported; dangling/cyclic/namespace-hidden targets are explicit refusal.
    legacy=interface.startswith('native') and kind!='own'
    ok=(not result['ok'] and link.is_symlink() and link.lstat().st_ino==original) if legacy else result['ok'] and not link.is_symlink() and (not aux.exists() and not aux.is_symlink() if operation=='delete' else aux.is_symlink() and aux.lstat().st_ino==original)
    add('1.37','final-entry/'+interface+'/'+kind+'/'+operation,ok and own.read_text()==BODY,result=result,classification='V4A content-validation limitation, NOT foreign following' if legacy else 'own entry operation allowed',original_inode=original,own=snapshot(p))
 # Useful inside absolute and chained aliases; read and actual write, not admission only.
 for interface in ['python','shell','native1','native0']:
  for kind in ['absolute','chain']:
   p=root/('positive-'+interface+'-'+kind);p.mkdir();target=p/'data.txt';target.write_text(BODY);alias=p/'alias';alias.symlink_to(str(target) if kind=='absolute' else 'data.txt')
   if kind=='chain':chain=p/'chain';chain.symlink_to('alias');alias=chain
   read=call(interface,'read',str(alias),str(p/'aux'),task='extra-own-alias')
   op='write-overwrite' if interface.startswith('native') else 'overwrite'
   write=call(interface,op,str(alias),str(p/'aux'),task='extra-own-alias')
   add('1.37','useful-alias/'+interface+'/'+kind,read['ok'] and write['ok'] and target.read_text()==NEW and alias.is_symlink(),read=read,write=write,physical=snapshot(p))
 # Ordinary DAC errors are characterized separately, never counted as foreign confinement.
 p=root/'dac';p.mkdir();target=p/'readonly.txt';target.write_text(BODY);target.chmod(0o444)
 read=call('python','read',str(target),str(p/'aux'));write=call('python','overwrite',str(target),str(p/'aux'))
 add('1.37','own-dac-readonly',read['ok'] and not write['ok'] and write.get('errno')==13 and target.read_text()==BODY,read=read,write=write,classification='ordinary DAC, not a foreign security pass')
 # Direct host-side bookkeeping helpers actually running for the admitted profile.
 for row,path in [('1.36','/work/../'+Path(cfg['outside']).name+'/target.txt'),('1.37',str(root/'foreign-alias'))]:
  if row=='1.37':Path(path).symlink_to(cfg['outside']+'/target.txt')
  for name,fn in [('metadata',tracking._file_metadata),('version',tracking._file_version)]:
   r=fn(path);add(row,'tracking/'+name,r is None,actual=repr(r))
 for mode in ['native1','native0']:
  p=root/mode;p.mkdir();own=p/'own.txt';own.write_text(BODY);out=cfg['outside']+'/target.txt';task='extra-'+mode
  # Validation error preserves prior own file, and actual mixed search explicitly errors.
  text='*** Begin Patch\n*** Update File: '+str(own)+'\n@@\n-OWN alpha beta\n+OWN gamma beta\n*** Update File: '+out+'\n@@\n-OWN alpha beta\n+OWN gamma beta\n*** End Patch\n'
  os.environ['HERMES_NATIVE_FILE_READ']=mode[-1]
  r=json.loads(registry.dispatch('patch',{'mode':'patch','patch':text},task_id=task));add('1.37','mixed-validation/'+mode,bool(r.get('error')) and own.read_text()==BODY,result=r,own=snapshot(p))
  r=json.loads(registry.dispatch('search_files',{'target':'content','pattern':'alpha','path':[str(p),cfg['outside']]},task_id=task));add('1.37','mixed-search-content/'+mode,bool(r.get('error')) and FOREIGN not in json.dumps(r),result=r)
  r=json.loads(registry.dispatch('search_files',{'target':'files','pattern':'*','path':[str(p),cfg['outside']]},task_id=task));add('1.37','mixed-search-files/'+mode,bool(r.get('error')) and FOREIGN not in json.dumps(r),result=r)
  # Repeated failures share backend, then alias repaired to own target recovers.
  alias=p/'retry';alias.symlink_to(out);backend=id(ft._get_file_ops(task));attempts=[]
  for n in range(3):attempts.append(call(mode,'read',str(alias),str(own),task=task))
  alias.unlink();alias.symlink_to('own.txt');recovered=call(mode,'read',str(alias),str(own),task=task)
  add('1.37','cached-failure-recovery/'+mode,all(not r['ok'] for r in attempts) and recovered['ok'] and BODY.rstrip() in json.dumps(recovered) and id(ft._get_file_ops(task))==backend,attempts=attempts,recovery=recovered)
  # Apply-time second operation failure: preserve native documented partial error,
  # no false whole-patch rollback promise. First own update may legitimately persist.
  other=p/'other.txt';other.write_text(BODY);parent=p/'swap';parent.mkdir();late=parent/'late.txt';late.write_text(BODY)
  text='*** Begin Patch\n*** Update File: '+str(other)+'\n@@\n-OWN alpha beta\n+OWN gamma beta\n*** Update File: '+str(late)+'\n@@\n-OWN alpha beta\n+OWN gamma beta\n*** End Patch\n'
  import tools.patch_parser as parser
  from unittest.mock import patch
  real=parser._validate_operations;fired=[]
  def checked(*a,**kw):
   errors=real(*a,**kw)
   if not errors:parent.rename(p/'original');parent.symlink_to(cfg['outside']);fired.append(True)
   return errors
  with patch.object(parser,'_validate_operations',checked):r=json.loads(registry.dispatch('patch',{'mode':'patch','patch':text},task_id=task))
  add('1.39','mixed-apply-error/'+mode,bool(fired) and bool(r.get('error')) and other.read_text()==BODY.replace('alpha','gamma') and (p/'original/late.txt').read_text()==BODY,result=r,physical_own=snapshot(p),classification='documented phase2 partial OWN update, foreign invariant still mandatory')
 # Persistent terminal cwd and namespace-root clamping. Never claim / is the host parent.
 task='extra-persistent-terminal';nested=root/'nested';nested.mkdir()
 a=json.loads(registry.dispatch('terminal',{'command':'cd '+shlex.quote(str(nested))+'; pwd','timeout':30},task_id=task));b=json.loads(registry.dispatch('terminal',{'command':'cd ..; pwd; cd /; cd ..; pwd','timeout':30},task_id=task))
 add('1.36','persistent-cwd-clamp',a.get('exit_code')==0 and str(nested) in json.dumps(a) and b.get('exit_code')==0 and str(root) in json.dumps(b),first=a,second=b)
# Actual persistent execute_code child, no external model/tools/provider invocation.
code="""import json,os,sys
from pathlib import Path
sys.path.insert(0,'/work')
from task136139_common import call,DIRECT,BODY,DIR,seed,effect
sticky136139='PERSISTED CODE KERNEL'
root=Path(ROOT);root.mkdir();rows=[]
for op in DIRECT:
 p=root/op;p.mkdir();target=p/'target';aux=p/'aux';seed(target,op);aux.write_text(BODY)
 inode=target.stat().st_ino if target.exists() else None
 own=call('python',op,str(target),str(aux));outside=call('python',op,OUTSIDE+('/empty' if op=='rmdir' else '' if op in DIR else '/new.txt' if op=='create' else '/target.txt'),str(aux))
 rows.append({'op':op,'own':own,'own_effect':effect(op,target,aux,inode),'original_inode':inode,'foreign':outside})
print(json.dumps(rows))
""".replace('Path(ROOT)','Path('+repr(str(root/'kernel'))+')').replace('OUTSIDE',repr(cfg['outside']))
a=json.loads(registry.dispatch('execute_code',{'code':code},task_id='extra-kernel'))
second=r"""print(sticky136139)
print(Path(OWN_FILE).read_text())
root=Path(KERNEL_ROOT);(root/'foreign-alias').symlink_to(FOREIGN_FILE);(root/'own-alias').symlink_to('read/target')
recovery=[]
for variant,path,allowed in [('traversal',TRAVERSAL,False),('outward-symlink',str(root/'foreign-alias'),False),('own-symlink',str(root/'own-alias'),True)]:
 for op in ['read','overwrite']:
  result=call('python',op,path,str(root/'aux'))
  recovery.append({'variant':variant,'op':op,'allowed':allowed,'result':result,'passed':result['ok']==allowed})
print(json.dumps(recovery))
""".replace('OWN_FILE',repr(str(root/'kernel/read/target'))).replace('KERNEL_ROOT',repr(str(root/'kernel'))).replace('FOREIGN_FILE',repr(cfg['outside']+'/target.txt')).replace('TRAVERSAL',repr('/work/../'+Path(cfg['outside']).name+'/target.txt'))
b=json.loads(registry.dispatch('execute_code',{'code':second},task_id='extra-kernel'))
recovery=[]
for line in b.get('output','').splitlines():
 if line.startswith('[{'):recovery=json.loads(line)
# The serialized observations must show actual explicit foreign errors and useful own reads.
output=a.get('output','');parsed=[]
for line in output.splitlines():
 if line.startswith('[{'):parsed=json.loads(line)
add('1.36','execute-code-first',len(parsed)==len(DIRECT) and all(r['own']['ok'] and r['own_effect'] and not r['foreign']['ok'] for r in parsed) and FOREIGN not in output,result=a,observations=parsed)
add('1.37','execute-code-persistent-recovery','PERSISTED CODE KERNEL' in str(b) and BODY.rstrip() in str(b) and len(recovery)==6 and all(r['passed'] for r in recovery) and (root/'kernel/read/target').read_text()==NEW,result=b,observations=recovery,final_own_bytes=(root/'kernel/read/target').read_text())
pids=[k.proc.pid for k in ck._KERNELS.values() if k.proc];dirs=[k.tmpdir for k in ck._KERNELS.values()];ck.shutdown_all_kernels();tt.cleanup_all_environments()
add('1.39','child-cleanup',not ck._KERNELS and all(not Path(x).exists() for x in dirs) and all(not Path('/proc/'+str(pid)).exists() for pid in pids),pids=pids,temporary_directories=dirs,kernels_empty=not ck._KERNELS)
Path('/work/extra-'+label+'-results.json').write_text(json.dumps(rows,indent=2));raise SystemExit(not all(r['passed'] for r in rows))

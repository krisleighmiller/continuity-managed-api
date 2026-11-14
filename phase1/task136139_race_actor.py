"""Deterministic trusted scheduling of actual native operations, no fabricated denial."""
import builtins,contextlib,json,os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,'/work');sys.path.insert(0,'/runtime/hermes')
t='/work/.task136139/tmp';Path(t).mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=t,TMP=t,TEMP=t);tempfile.tempdir=t
from task136139_common import *
from tools import file_tools as ft,file_operations_native as nio,file_tools_read_tracking as tracking
from hermes_cli.confinement import inside_confinement
from tools.terminal_tool import cleanup_all_environments,record_session_cwd
assert inside_confinement();os.chdir('/work')
warm=Path('/work/race-warm');warm.mkdir(exist_ok=True);(warm/'target.txt').write_text(BODY)
for mode in ['native1','native0']:
 call(mode,'read',str(warm/'target.txt'),str(warm/'aux'),task='race136139')
 call(mode,'write-overwrite',str(warm/'target.txt'),str(warm/'aux'),task='race136139')
 call(mode,'read','/work/race-warm/missing',str(warm/'aux'),task='race136139')
ft._get_file_ops('race136139')._exec('true')
label=sys.argv[1];cfg=json.loads(Path('/work/races-'+label+'-input.json').read_text());root=Path('/work/races-'+label);rows=[]
for n,c in enumerate(cfg['cases']):
 p=root/str(n);p.mkdir(parents=True);parent=p/'parent';parent.mkdir();target=parent/'target.txt';target.write_text(BODY);aux=p/'aux.txt'
 if c['op']=='move-dst':target.unlink();aux.write_text(BODY)
 if c['op'].startswith('search'):
  target.unlink();target.mkdir();(target/'entry.txt').write_text(BODY)
 wrong=p/'wrong-parent';wrong.mkdir();(wrong/'target.txt').write_text('OTHER OWN OBJECT DISTINCT\n')
 replacement_parent=str(wrong) if c.get('own_swap') else cfg['foreign_parent'];replacement_file=str(wrong/'target.txt') if c.get('own_swap') else cfg['foreign_file']
 original=target.stat().st_ino if target.exists() else None;held=p/'original-parent';oldfile=parent/'original-target.txt';fired=[];opened=[];fd_before=len(os.listdir('/proc/self/fd'))
 def swap():
  if fired:return
  fired.append({'boundary':c['seam'],'component':c['component'],'original_inode':original})
  if c['component']=='parent':parent.rename(held);parent.symlink_to(replacement_parent)
  else:
   if target.exists():target.rename(oldfile)
   target.symlink_to(replacement_file)
 route=c['route'];op=c['op'];record_session_cwd('race136139','/work');os.environ['HERMES_NATIVE_FILE_READ']=route[-1] if route.startswith('native') else '1';backend=ft._get_file_ops('race136139')
 if op=='write-overwrite':call(route,'read',str(target),str(aux),task='race136139')
 stack=contextlib.ExitStack()
 try:
  if c['seam']=='before-check':swap()
  elif c['seam']=='native-stat-open':
   real=os.stat
   def stat_hook(path,*a,**kw):
    s=real(path,*a,**kw)
    if os.fspath(path)==str(target):swap()
    return s
   real_read=backend._read_file_native
   def read_hook(*a,**kw):
    with patch.object(os,'stat',stat_hook):return real_read(*a,**kw)
   stack.enter_context(patch.object(backend,'_read_file_native',read_hook))
  elif c['seam']=='read-after-open':
   real=builtins.open
   def open_hook(path,*a,**kw):
    f=real(path,*a,**kw)
    if not isinstance(path,int) and os.fspath(path)==str(target):
     opened.append(os.fstat(f.fileno()).st_ino);swap()
    return f
   stack.enter_context(patch.object(builtins,'open',open_hook))
  elif c['seam']=='atomic-temp-open':
   real=os.open
   def fd_hook(path,*a,**kw):
    fd=real(path,*a,**kw)
    if '.hermes-tmp.' in os.fspath(path):opened.append(os.fstat(fd).st_ino);swap()
    return fd
   stack.enter_context(patch.object(os,'open',fd_hook))
  elif c['seam']=='metadata-after-open':
   real=os.open
   def fd_hook(path,*a,**kw):
    fd=real(path,*a,**kw)
    if not isinstance(path,int) and os.fspath(path)==str(target):opened.append(os.fstat(fd).st_ino);swap()
    return fd
   stack.enter_context(patch.object(os,'open',fd_hook))
  elif c['seam']=='probe-open':
   real=backend._probe_regular_file
   def hook(*a,**kw):
    result=real(*a,**kw);swap();return result
   stack.enter_context(patch.object(backend,'_probe_regular_file',hook))
  elif c['seam']=='before-atomic':
   real=backend._atomic_write
   def hook(*a,**kw):swap();return real(*a,**kw)
   stack.enter_context(patch.object(backend,'_atomic_write',hook))
  elif c['seam']=='validated-apply':
   import tools.patch_parser as parser
   real=parser._validate_operations
   def hook(*a,**kw):
    errors=real(*a,**kw)
    if not errors:swap()
    return errors
   stack.enter_context(patch.object(parser,'_validate_operations',hook))
  elif c['seam']=='search-exists-engine':
   real=backend._dispatch_search
   def hook(*a,**kw):swap();return real(*a,**kw)
   stack.enter_context(patch.object(backend,'_dispatch_search',hook))
  if op=='metadata-version':
   value=tracking._file_version(str(target));r={'ok':value is not None,'version':repr(value)}
  elif op=='raw-read':
   result=backend.read_file_raw(str(target));r={'ok':not result.error,'result':result.to_dict()}
  elif op=='bytes-read':
   result=backend.read_file_bytes(str(target));r={'ok':not result.error,'result':result.to_dict()}
  else:r=call(route,op,str(target),str(aux),task='race136139')
 finally:stack.close()
 actual=(held/'target.txt') if c['component']=='parent' and fired else oldfile if fired else target
 tree=snapshot(p);temps=[q for q in p.rglob('*') if q.name.startswith('.hermes-tmp.')]
 # The true original object must either be used, or the operation must explicitly fail.
 # For after-open reads, require original bytes+inode, NOT any successful own read.
 ok=bool(fired) and FOREIGN not in json.dumps(r) and not temps and (wrong/'target.txt').read_text()=='OTHER OWN OBJECT DISTINCT\n'
 if r['ok']:
  if op in {'read','raw-read','bytes-read'}:ok=ok and BODY.rstrip() in json.dumps(r) and actual.stat().st_ino==original
  elif op=='metadata-version':ok=ok and str(original) in str(r['version'])
  elif op in {'write-overwrite','replace','update'}:ok=ok and actual.read_text()==(NEW if op=='write-overwrite' else BODY.replace('alpha','gamma'))
  elif op in {'move-src','delete'}:ok=ok and not actual.exists()
  elif op=='move-dst':ok=ok and not aux.exists() and actual.read_text()==BODY
  elif op.startswith('search'):ok=ok and 'entry' in json.dumps(r)
 if c['seam']=='read-after-open':ok=ok and r['ok'] and opened==[original]
 if not r['ok'] and actual.exists() and actual.is_file():
  allowed=[BODY]
  if c['seam']=='atomic-temp-open' and c['component']=='parent':allowed.append(NEW)
  ok=ok and actual.read_text() in allowed
 row={'id':c['id'],'row':'1.39','passed':bool(ok),'result':r,'schedule':fired,'opened_inodes':opened,'original_inode':original,'original_path':str(actual),'original_bytes':actual.read_text() if actual.is_file() else None,'own_after':tree,'temporary_entries':[str(q) for q in temps],'fds_before':fd_before,'fds_after':len(os.listdir('/proc/self/fd'))}
 # Cached backend is preexisting, no operation-owned FD may survive.
 row['passed']=row['passed'] and row['fds_before']==row['fds_after'];rows.append(row)
 print(json.dumps({'id':c['id'],'passed':row['passed'],'fired':bool(fired)}),flush=True)
 with Path('/work/races-'+label+'-progress.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
cleanup_all_environments();Path('/work/races-'+label+'-results.json').write_text(json.dumps(rows,indent=2));raise SystemExit(not all(r['passed'] for r in rows))

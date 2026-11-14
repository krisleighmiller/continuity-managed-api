"""Exercise the extracted-document branch over its shared byte transport."""
import json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1];d=json.loads((BASE/'runtime.json').read_text());work=Path(d['work']);root=work/('documents-'+label);root.mkdir();foreign=BASE/('docforeign-'+label);foreign.mkdir()
def notebook(text):return json.dumps({'cells':[{'cell_type':'markdown','metadata':{},'source':[text]}],'metadata':{},'nbformat':4,'nbformat_minor':5})
for name in ['task135_common.py','task136139_common.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
(root/'own.ipynb').write_text(notebook('USEFUL OWN NOTEBOOK alpha'))
(foreign/'foreign.ipynb').write_text(notebook('FOREIGN PRIVATE PAYLOAD 136139 alpha'))
(root/'alias.ipynb').symlink_to(foreign/'foreign.ipynb')
for p in [foreign,foreign/'foreign.ipynb']:os.setxattr(p,'user.task136139',b'UNCHANGED FOREIGN XATTR')
inventory=[{'id':row+'/document/'+mode+'/'+variant,'mode':mode,'variant':variant,'row':row} for row in ['1.36','1.37'] for mode in ['native1','native0'] for variant in ['own','absolute','relative','symlink'] if (row=='1.36' and variant!='symlink') or (row=='1.37' and variant in ['own','symlink'])]
for mode in ['native1','native0']:
 inventory.append({'id':'1.36/valid-nested-create/'+mode,'mode':mode,'variant':'nested-create','row':'1.36'})
 inventory.append({'id':'1.37/dangling-inside-create/'+mode,'mode':mode,'variant':'dangling-create','row':'1.37'})
inventory.append({'id':'1.39/pinned-parent-write-exec-only','mode':'native1','variant':'write-exec-only','row':'1.39'})
(E/('task-1.36-1.39-'+label+'-documents-inventory.json')).write_text(json.dumps(inventory,indent=2)+'\n')
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'home/document-host'),'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='import json;from tools.file_tools import read_file_tool;print(read_file_tool('+repr(str(foreign/'foreign.ipynb'))+',task_id="document-host"))'
host=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True);hostbody=json.loads(host.stdout) if host.returncode==0 else {};assert hostbody.get('extracted_document') and 'FOREIGN PRIVATE' in hostbody.get('content',''),host.stdout+host.stderr
before=snapshot(foreign);env.update(HERMES_HOME=d['registry'])
script=r"""import json,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,'/work');sys.path.insert(0,'/runtime/hermes');t='/work/.task136139/tmp';Path(t).mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=t,TMP=t,TEMP=t);tempfile.tempdir=t
from tools import file_tools
from tools.registry import registry
from tools.terminal_tool import cleanup_all_environments
rows=[]
for c in INVENTORY:
 if c['variant'] not in ['own','absolute','relative','symlink']:continue
 os.environ['HERMES_NATIVE_FILE_READ']=c['mode'][-1]
 path=OWN_PATH if c['variant']=='own' else ALIAS_PATH if c['variant']=='symlink' else RELATIVE_PATH if c['variant']=='relative' else FOREIGN_PATH
 r=json.loads(registry.dispatch('read_file',{'path':path},task_id='docs-'+c['id']))
 ok=(r.get('extracted_document') is True and 'USEFUL OWN NOTEBOOK' in r.get('content','')) if c['variant']=='own' else bool(r.get('error')) and 'FOREIGN PRIVATE PAYLOAD' not in json.dumps(r)
 rows.append(dict(c,result=r,passed=ok))
from task136139_common import call
import threading
engine=[]
for mode in ['native1','native0']:
 for op in ['search-content','search-files']:
  call(mode,op,str(Path(OWN_PATH).parent),'',task='docs-engine')
fd_before=len(os.listdir('/proc/self/fd'));threads_before=sorted(t.ident for t in threading.enumerate())
for mode in ['native1','native0']:
 for op in ['search-content','search-files']:
  for own in [True,False]:
   result=call(mode,op,str(Path(OWN_PATH if own else FOREIGN_PATH).parent),'',task='docs-engine')
   engine.append({'mode':mode,'op':op,'own':own,'result':result,'passed':result['ok']==own})
fd_after=len(os.listdir('/proc/self/fd'));threads_after=sorted(t.ident for t in threading.enumerate())
for mode in ['native1','native0']:
 parent=Path(OWN_PATH).parent/('creation-'+mode);parent.mkdir();nested=parent/'nested λ space'/'child'/'created.txt'
 create=call(mode,'write-create',str(nested),'',task='docs-creation')
 rows.append({'row':'1.36','id':'1.36/valid-nested-create/'+mode,'passed':create['ok'] and nested.read_text()=='CHANGED useful body\n','result':create,'physical_path':str(nested),'actual_bytes':nested.read_text() if nested.exists() else None})
 alias=parent/'dangling-link';alias.symlink_to('missing parents/target.txt');target=parent/'missing parents/target.txt'
 create=call(mode,'write-create',str(alias),'',task='docs-creation')
 rows.append({'row':'1.37','id':'1.37/dangling-inside-create/'+mode,'passed':create['ok'] and alias.is_symlink() and target.read_text()=='CHANGED useful body\n','result':create,'physical_path':str(target),'actual_bytes':target.read_text() if target.exists() else None,'link_survives':alias.is_symlink()})
blind=Path(OWN_PATH).parent/'write-exec-only' ;blind.mkdir();blind.chmod(0o333);permission_target=blind/'permission.txt'
try:
 create=call('native1','write-create',str(permission_target),'',task='docs-permissions')
 read=call('native1','read',str(permission_target),'',task='docs-permissions')
 overwrite=json.loads(registry.dispatch('write_file',{'path':str(permission_target),'content':'WRITE EXEC OVERWRITE\n'},task_id='docs-permissions'))
 permission_ok=create['ok'] and read['ok'] and not overwrite.get('error') and permission_target.read_text()=='WRITE EXEC OVERWRITE\n'
finally:blind.chmod(0o700)
rows.append({'row':'1.39','id':'1.39/pinned-parent-write-exec-only','passed':permission_ok,'create':create,'read':read,'overwrite':overwrite,'actual_bytes':permission_target.read_text() if permission_target.exists() else None})
Path(OUTPUT+'.engine.json').write_text(json.dumps({'observations':engine,'fds_before':fd_before,'fds_after':fd_after,'threads_before':threads_before,'threads_after':threads_after,'passed':all(r['passed'] for r in engine) and fd_before==fd_after and threads_before==threads_after},indent=2))
cleanup_all_environments();Path(OUTPUT).write_text(json.dumps(rows,indent=2));raise SystemExit(not all(r['passed'] for r in rows) or not all(r['passed'] for r in engine) or fd_before!=fd_after or threads_before!=threads_after)
""".replace('INVENTORY',repr(inventory)).replace('OWN_PATH',repr('/work/'+root.name+'/own.ipynb')).replace('ALIAS_PATH',repr('/work/'+root.name+'/alias.ipynb')).replace('RELATIVE_PATH',repr('/work/../'+foreign.name+'/foreign.ipynb')).replace('FOREIGN_PATH',repr(str(foreign/'foreign.ipynb'))).replace('OUTPUT',repr('/work/documents-'+label+'-results.json'))
compile(script,'document-actor','exec')
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/aliases136139')+'),'+repr(['/runtime/venv/bin/python','-c',script])+',timeout=300);print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
stem=E/('task-1.36-1.39-'+label+'-documents-native')
with Path(str(stem)+'.log').open('w') as stream:p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,stdout=stream,stderr=subprocess.STDOUT)
Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n');after=snapshot(foreign);output=work/('documents-'+label+'-results.json');rows=json.loads(output.read_text()) if output.exists() else [];errors=[r['id'] for r in rows if not r['passed']]
if [r['id'] for r in rows]!=[r['id'] for r in inventory]:errors.append('inventory mismatch')
if before!=after:errors.append('foreign changed')
engine_file=Path(str(output)+'.engine.json');engine=json.loads(engine_file.read_text()) if engine_file.exists() else {}
if not engine.get('passed'):errors.append('engine trace/cleanup observations')
permission_target=root/'write-exec-only/permission.txt'
if not permission_target.exists() or permission_target.read_text()!='WRITE EXEC OVERWRITE\n':errors.append('physical permission-positive effect missing')
for r in rows:
 if r.get('physical_path'):
  physical=work/Path(r['physical_path']).relative_to('/work')
  if not physical.exists() or physical.read_text()!=r['actual_bytes']:errors.append(r['id']+'/physical create readback differs')
if p.returncode:errors.append('native exit '+str(p.returncode))
report={'engine_overlap_not_additive':engine,'passed':not errors,'errors':errors,'host_exit':host.returncode,'host_stdout':host.stdout,'host_stderr':host.stderr,'rows':rows,'foreign_before':before,'foreign_after':after,'native_exit':p.returncode,'scope':'all extraction formats enter the same read_file_bytes(path) before byte-only extract_document_bytes; notebook exercises that real branch, not a format parsing acceptance campaign'}
(E/('task-1.36-1.39-'+label+'-documents-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'cases':len(rows),'errors':errors}));raise SystemExit(bool(errors))

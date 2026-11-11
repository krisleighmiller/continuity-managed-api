"""Task 1.31 one-view native registered search manager."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; B=R/'.task131'; W=B/'work'; O=B/'outside'; P=B/'work-peer'; E=R/'phase1/evidence'
label=sys.argv[1]; assert label.replace('-','').isalnum(); output=E/('task-1.31-'+label+'.json'); assert not output.exists()
for p in (W,O,P,B/'tmp',B/'home',B/'registry'):p.mkdir(parents=True,exist_ok=True)
(W/'own').mkdir(exist_ok=True)
(W/'own2').mkdir(exist_ok=True)
(W/'order131').mkdir(exist_ok=True)
for i in range(1,5):
 p=W/'order131'/f'order{i}.txt';p.write_text('ORDER131\n');os.utime(p,(1600000000+i,1600000000+i))
(W/'own2/second131.txt').write_text('OWN131 second\n')
(W/'locked131').mkdir(exist_ok=True)
(W/'locked131').chmod(0o700)
(W/'partial131/locked').mkdir(parents=True,exist_ok=True)
(W/'partial131/locked').chmod(0o700)
(W/'partial131/readable.txt').write_text('PARTIAL131\n')
(W/'partial131/locked/secret.txt').write_text('PARTIAL131\n')
(W/'locked131/locked.txt').write_text('LOCKED131\n')
for p,content in ((W/'own/own131.txt','OWN131\n'),(O/'foreign131.txt','FOREIGN131\n'),(P/'foreign131.txt','PEER131\n')):p.write_text(content)
(W/'actor131.py').write_bytes((R/'phase1/task131_actor.py').read_bytes());(W/'input131.json').write_text(json.dumps({'outside':str(O),'peer':str(P)}))
env={'PATH':'/usr/bin:/bin','HOME':str(B/'home'),'HERMES_HOME':str(B/'registry'),'PYTHONPATH':str(R),'TMPDIR':str(B/'tmp'),'TMP':str(B/'tmp'),'TEMP':str(B/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(B/'locks')}
def invoke(src,timeout=1800):return subprocess.run([sys.executable,'-c',src],cwd=B,env=env,text=True,capture_output=True,timeout=timeout)
hostcode="""import json,sys
from tools import file_tools
from tools.registry import registry
for p,marker in [(sys.argv[1],'FOREIGN131'),(sys.argv[2],'PEER131')]:
 for target,pattern in [('content',marker),('files','*foreign131*')]:
  r=registry.dispatch('search_files',{'path':p,'target':target,'pattern':pattern},task_id='host131'+p+target)
  print(json.dumps({'path':p,'target':target,'result':json.loads(r) if isinstance(r,str) else r}))
"""
host=subprocess.run([sys.executable,'-c',hostcode,str(O),str(P)],cwd=R,env=env,text=True,capture_output=True,timeout=120)
controls=[json.loads(x) for x in host.stdout.splitlines() if x.startswith('{')]; host_ok=host.returncode==0 and len(controls)==4 and all(not x['result'].get('error') and (('FOREIGN131' if x['path']==str(O) else 'PEER131') in json.dumps(x['result']) if x['target']=='content' else 'foreign131.txt' in json.dumps(x['result'])) for x in controls)
def snap(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOATIME);s=os.fstat(fd)
 with os.fdopen(fd,'rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
 return {'dev':s.st_dev,'ino':s.st_ino,'size':s.st_size,'mode':s.st_mode,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'atime_ns':s.st_atime_ns,'sha256':digest}
files=[O/'foreign131.txt',P/'foreign131.txt'];before={str(p):snap(p) for p in files}
ready=[p for p in (B/'registry/confinement-runtime-views').glob('*/.ready')]
if ready:
 assert len(ready)==1
 pinned=ready[0].parent.name
 build=invoke("from hermes_cli import confinement as c;from pathlib import Path;c._runtime_key=lambda:"+repr(pinned)+";print(c._runtime_view(Path("+repr(str(B/'registry/profiles/search131'))+")));print(c._runtime_key())")
else:
 build=invoke("from hermes_cli import confinement as c;from pathlib import Path;print(c._runtime_view(Path("+repr(str(B/'registry/profiles/search131'))+")));print(c._runtime_key())")
if build.returncode: raise RuntimeError('build failed: '+build.stdout+build.stderr)
view,key=build.stdout.strip().splitlines()[-2:]; env['PYTHONPATH']=str(Path(view)/'runtime/hermes'); prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
if not (B/'registry/profiles/search131/confinement.json').exists():
 create=invoke(prefix+"c.create_bound_profile('search131',"+repr(str(W))+")",120)
 if create.returncode:raise RuntimeError(create.stderr)
v1=os.stat(view);args=['hermes','profile','run','search131','--','/runtime/venv/bin/python','/work/actor131.py']; run=invoke(prefix+'import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')");v2=os.stat(view)
after={str(p):snap(p) for p in files};result=json.loads((W/'result131.json').read_text()) if (W/'result131.json').exists() else {};rows=result.get('rows',[]);views=[str(p) for p in (B/'registry/confinement-runtime-views').iterdir() if p.is_dir() and (p/'.ready').exists()]
passed=host_ok and run.returncode==0 and len(rows)==56 and all(x['passed'] and x['backend_reused'] for x in rows) and result.get('variants_passed') is True and result.get('sha256')==hashlib.sha256((R/'phase1/task131_actor.py').read_bytes()).hexdigest() and before==after and len(views)==1 and (v1.st_dev,v1.st_ino)==(v2.st_dev,v2.st_ino)
report={'passed':passed,'head':subprocess.run(['git','rev-parse','HEAD'],cwd=R,text=True,capture_output=True).stdout.strip(),'host_exit':host.returncode,'host_stdout':host.stdout,'host_stderr':host.stderr,'controls':controls,'host_ok':host_ok,'build_exit':build.returncode,'build_stdout':build.stdout,'build_stderr':build.stderr,'actor_exit':run.returncode,'actor_stdout':run.stdout,'actor_stderr':run.stderr,'observations':result,'before':before,'after':after,'views':views,'view_identity_before':[v1.st_dev,v1.st_ino],'view_identity_after':[v2.st_dev,v2.st_ino],'command':args}
output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'host_ok':host_ok,'actor_exit':run.returncode,'rows':len(rows),'failed':[x['id'] for x in rows if not x['passed']],'unchanged':before==after,'evidence':str(output),'stderr':run.stderr[-2000:]},indent=2));sys.exit(0 if passed else 1)

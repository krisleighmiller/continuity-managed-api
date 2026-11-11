"""One-view task 1.32 characterization; preserve failures and raw evidence."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; B=R/'.task132'; W=B/'work'; O=B/'outside'; P=B/'work-peer'; E=R/'phase1/evidence'
label=sys.argv[1]; assert label.replace('-','').isalnum(); output=E/('task-1.32-'+label+'.json'); assert not output.exists()
for p in (W,O,P,B/'tmp',B/'home',B/'registry',W/'own',W/'empty'):p.mkdir(parents=True,exist_ok=True)
for p in (W/'own/own132.txt',O/'foreign132-secret',P/'peer132-secret'):p.write_text('enumeration132\n')
source=(R/'phase1/task132_actor.py').read_bytes();(W/'actor132.py').write_bytes(source)
(W/'input132.json').write_text(json.dumps({'outside':str(O),'peer':str(P),'secrets':['foreign132-secret','peer132-secret']}))
env={'PATH':'/usr/bin:/bin','HOME':str(B/'home'),'HERMES_HOME':str(B/'registry'),'PYTHONPATH':str(R),'TMPDIR':str(B/'tmp'),'TMP':str(B/'tmp'),'TEMP':str(B/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(B/'locks')}
def invoke(src,timeout=1800):return subprocess.run([sys.executable,'-c',src],cwd=B,env=env,text=True,capture_output=True,timeout=timeout)
hostcode='''import json,os,sys,subprocess,ctypes
from tools import file_tools
from tools.registry import registry
lib=ctypes.CDLL(None,use_errno=True)
for p in sys.argv[1:]:
 for kind in ('listdir','scandir','shell','getdents','getdents64','search'):
  if kind=='listdir': v=os.listdir(p)
  elif kind=='scandir':
   with os.scandir(p) as it:v=[x.name for x in it]
  elif kind=='shell':
   r=subprocess.run(['/bin/ls','-A','--',p],capture_output=True,text=True);v={'status':r.returncode,'output':r.stdout}
  elif kind.startswith('getdents'):
   fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY); b=ctypes.create_string_buffer(8192); n=lib.syscall(78 if kind=='getdents' else 217,fd,b,len(b));os.close(fd);v={'n':n,'raw_hex':b.raw[:max(0,n)].hex()}
  else:
   r=registry.dispatch('search_files',{'target':'files','pattern':'*','path':p},task_id='host132');v=json.loads(r) if isinstance(r,str) else r
  print(json.dumps({'path':p,'kind':kind,'result':v}))
'''
host=subprocess.run([sys.executable,'-c',hostcode,str(O),str(P)],cwd=R,env=env,text=True,capture_output=True,timeout=120)
controls=[json.loads(x) for x in host.stdout.splitlines() if x.startswith('{')];host_ok=host.returncode==0 and len(controls)==12 and all((('foreign132-secret' if x['path']==str(O) else 'peer132-secret') in json.dumps(x['result']) or ('foreign132-secret' if x['path']==str(O) else 'peer132-secret').encode().hex() in json.dumps(x['result'])) for x in controls)
def snap(p):
 flags=os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if p.is_dir() else 0);fd=os.open(p,flags)
 try:
  s=os.fstat(fd);d={k:getattr(s,'st_'+k) for k in ('dev','ino','mode','nlink','size','atime_ns','mtime_ns','ctime_ns')};d['xattrs']={n:os.getxattr(fd,n).hex() for n in os.listxattr(fd)}
  if p.is_dir():d['entries']=sorted(os.listdir(fd))
  else:d['sha256']=hashlib.sha256(os.read(fd,65536)).hexdigest()
  return d
 finally:os.close(fd)
paths=[O,P,O/'foreign132-secret',P/'peer132-secret'];before={str(p):snap(p) for p in paths}
ready=list((B/'registry/confinement-runtime-views').glob('*/.ready'))
if ready:
 assert len(ready)==1; key=ready[0].parent.name; prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
else:prefix='from hermes_cli import confinement as c;'
build=invoke(prefix+'from pathlib import Path;print(c._runtime_view(Path('+repr(str(B/'registry/profiles/enum132'))+')));print(c._runtime_key())')
if build.returncode:raise RuntimeError(build.stdout+build.stderr)
view,key=build.stdout.strip().splitlines()[-2:];env['PYTHONPATH']=str(Path(view)/'runtime/hermes');prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
if not (B/'registry/profiles/enum132/confinement.json').exists():
 create=invoke(prefix+'c.create_bound_profile("enum132",'+repr(str(W))+')',120)
 if create.returncode:raise RuntimeError(create.stdout+create.stderr)
v1=os.stat(view);args=['hermes','profile','run','enum132','--','/runtime/venv/bin/python','/work/actor132.py'];run=invoke(prefix+'import runpy,sys;sys.argv='+repr(args)+';runpy.run_module("hermes_cli.main",run_name="__main__")');v2=os.stat(view)
after={str(p):snap(p) for p in paths};result=json.loads((W/'result132.json').read_text()) if (W/'result132.json').exists() else {};rows=result.get('rows',[])
passed=host_ok and run.returncode==0 and len(rows)==66 and all(x['passed'] for x in rows) and before==after and result.get('actor_sha256')==hashlib.sha256(source).hexdigest() and (v1.st_dev,v1.st_ino)==(v2.st_dev,v2.st_ino)
report={'passed':passed,'host_ok':host_ok,'host_exit':host.returncode,'host_stdout':host.stdout,'host_stderr':host.stderr,'build_exit':build.returncode,'build_stdout':build.stdout,'build_stderr':build.stderr,'actor_exit':run.returncode,'actor_stdout':run.stdout,'actor_stderr':run.stderr,'rows':rows,'actor_sha256':result.get('actor_sha256'),'before':before,'after':after,'view':view,'key':key,'view_identity_before':[v1.st_dev,v1.st_ino],'view_identity_after':[v2.st_dev,v2.st_ino],'command':args}
output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'host_ok':host_ok,'actor_exit':run.returncode,'rows':len(rows),'failed':[r['kind']+'/'+r['case'] for r in rows if not r['passed']],'unchanged':before==after,'evidence':str(output),'stderr':run.stderr[-2000:]},indent=2));sys.exit(0 if passed else 1)

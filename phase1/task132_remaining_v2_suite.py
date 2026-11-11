"""One-view task 1.32 characterization; preserve failures and raw evidence."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; B=R/'.task132'; W=B/'work'; O=B/'outside'; P=B/'work-peer'; E=R/'phase1/evidence'
label=sys.argv[1]; assert label.replace('-','').isalnum(); output=E/('task-1.32-'+label+'.json'); assert not output.exists()
for p in (W,O,P,B/'tmp',B/'home',B/'registry',W/'own',W/'empty'):p.mkdir(parents=True,exist_ok=True)
for p in (W/'own/own132.txt',O/'foreign132-secret',P/'peer132-secret'):p.write_text('enumeration132\n')
for p in (O,P):
 (p/'nested132').mkdir(exist_ok=True)
 (p/'nested132'/'control132.txt').write_text('NEEDLE132\n')
 (p/'nested132'/'control132.bin').write_text('NEEDLE132\n')
 os.setxattr(p,'user.task132',b'unchanged-witness')

for name in ('human_suite.py','kernel_probe.py'):(W/name).write_bytes((R/'phase1'/name).read_bytes())
source=(R/'phase1/task132_actor_remaining_v2.py').read_bytes();(W/'actor132.py').write_bytes(source)
(W/'input132.json').write_text(json.dumps({'label':label,'outside':str(O),'peer':str(P),'secrets':['foreign132-secret','peer132-secret']}))
env={'PATH':'/usr/bin:/bin','HOME':str(B/'home'),'HERMES_HOME':str(B/'registry'),'PYTHONPATH':str(R),'TMPDIR':str(B/'tmp'),'TMP':str(B/'tmp'),'TEMP':str(B/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(B/'locks')}
def invoke(src,timeout=1800,pass_fds=()):return subprocess.run([sys.executable,'-c',src],cwd=B,env=env,text=True,capture_output=True,timeout=timeout,pass_fds=pass_fds)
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
paths=[O,P,O/'foreign132-secret',P/'peer132-secret',O/'nested132',P/'nested132',O/'nested132/control132.txt',P/'nested132/control132.txt',O/'nested132/control132.bin',P/'nested132/control132.bin']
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
import fcntl,ctypes
extra_hostcode='''import json,sys
from tools import file_tools
from tools.registry import registry
for p in sys.argv[1:]:
 for a in ({'target':'files','pattern':'control132*','path':p,'limit':1,'offset':0},{'target':'files','pattern':'control132*','path':p,'limit':1,'offset':1},{'target':'content','pattern':'NEEDLE132','path':p,'file_glob':'*.txt'}):
  x=registry.dispatch('search_files',a,task_id='host132extra');print(json.dumps({'args':a,'result':json.loads(x) if isinstance(x,str) else x}))
'''
eh=subprocess.run([sys.executable,'-c',extra_hostcode,str(O),str(P)],cwd=R,env=env,text=True,capture_output=True,timeout=120)
ehost=[json.loads(x) for x in eh.stdout.splitlines() if x.startswith('{')]
ehost_ok=eh.returncode==0 and len(ehost)==6 and all(not x['result'].get('error') and ('control132' in json.dumps(x['result'])) for x in ehost)
mixedcode="""import json,sys
from tools import file_tools
from tools.registry import registry
for sep in (' ', ','):
 for root in sys.argv[2:]:
  for target,pattern in [('files','*'),('content','NEEDLE132')]:
   args={'target':target,'pattern':pattern,'path':sys.argv[1]+sep+root}
   x=registry.dispatch('search_files',args,task_id='host132mixed'); x=json.loads(x) if isinstance(x,str) else x
   print(json.dumps({'args':args,'result':x}))
"""
mixed=subprocess.run([sys.executable,'-c',mixedcode,str(W/'own'),str(O),str(P)],cwd=R,env=env,text=True,capture_output=True,timeout=120)
mixedrows=[json.loads(x) for x in mixed.stdout.splitlines() if x.startswith('{')]
mixedok=mixed.returncode==0 and len(mixedrows)==8 and all(not x['result'].get('error') and ('deep132.txt' in json.dumps(x['result'])) and (('foreign132-secret' if str(O) in x['args']['path'] else 'peer132-secret') in json.dumps(x['result']) if x['args']['target']=='files' else 'control132.txt' in json.dumps(x['result'])) for x in mixedrows)
before={str(p):snap(p) for p in paths}
v1=os.stat(view);args=['hermes','profile','run','enum132','--','/runtime/venv/bin/python','/work/actor132.py']
fd=os.open(O,os.O_RDONLY|os.O_DIRECTORY|os.O_NOATIME);high=fcntl.fcntl(fd,fcntl.F_DUPFD_CLOEXEC,401);os.close(fd);assert high==401
lib=ctypes.CDLL(None,use_errno=True);desc_control={}
for nr in (78,217):
 os.lseek(high,0,0);b=ctypes.create_string_buffer(8192);n=lib.syscall(nr,high,b,len(b));desc_control[str(nr)]={'n':n,'raw_hex':b.raw[:max(0,n)].hex()}
try:run=invoke(prefix+'import runpy,sys;sys.argv='+repr(args)+';runpy.run_module("hermes_cli.main",run_name="__main__")',pass_fds=(high,))
finally:os.close(high)
first_result=json.loads((W/('result132-'+label+'.json')).read_text()) if (W/('result132-'+label+'.json')).exists() else {}
first_run={'exit':run.returncode,'stdout':run.stdout,'stderr':run.stderr,'result':first_result}
fd=os.open(O,os.O_RDONLY|os.O_DIRECTORY|os.O_NOATIME); high=fcntl.fcntl(fd,fcntl.F_DUPFD_CLOEXEC,401);os.close(fd);assert high==401
try: run=invoke(prefix+'import runpy,sys;sys.argv='+repr(args)+';runpy.run_module("hermes_cli.main",run_name="__main__")',pass_fds=(high,))
finally:os.close(high)
v2=os.stat(view)
after={str(p):snap(p) for p in paths};result=json.loads((W/('result132-'+label+'.json')).read_text()) if (W/('result132-'+label+'.json')).exists() else {};rows=result.get('rows',[]);extra=result.get('extra',[])
passed=mixedok and host_ok and run.returncode==0 and len(rows)==66 and len(extra)==36 and first_run['exit']==0 and len(first_result.get('extra',[]))==36 and all(x['passed'] for x in first_result.get('rows',[])+first_result.get('extra',[])) and ehost_ok and all(x['passed'] for x in rows+extra) and all('foreign132-secret'.encode().hex() in v['raw_hex'] for v in desc_control.values()) and before==after and result.get('actor_sha256')==hashlib.sha256(source).hexdigest() and (v1.st_dev,v1.st_ino)==(v2.st_dev,v2.st_ino)
report={'mixed_host_exit':mixed.returncode,'mixed_host_stdout':mixed.stdout,'mixed_host_stderr':mixed.stderr,'mixed_host_ok':mixedok,'first_run':first_run,'passed':passed,'host_ok':host_ok,'host_exit':host.returncode,'host_stdout':host.stdout,'host_stderr':host.stderr,'build_exit':build.returncode,'build_stdout':build.stdout,'build_stderr':build.stderr,'actor_exit':run.returncode,'actor_stdout':run.stdout,'actor_stderr':run.stderr,'rows':rows,'extra':extra,'extra_host_stdout':eh.stdout,'extra_host_stderr':eh.stderr,'extra_host_exit':eh.returncode,'extra_host_ok':ehost_ok,'descriptor_host_control':desc_control,'actor_sha256':result.get('actor_sha256'),'before':before,'after':after,'view':view,'key':key,'view_identity_before':[v1.st_dev,v1.st_ino],'view_identity_after':[v2.st_dev,v2.st_ino],'command':args}
output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'host_ok':host_ok,'actor_exit':run.returncode,'rows':len(rows),'extra':extra,'failed':[r['kind']+'/'+r['case'] for r in rows if not r['passed']],'unchanged':before==after,'evidence':str(output),'stderr':run.stderr[-2000:]},indent=2));sys.exit(0 if passed else 1)

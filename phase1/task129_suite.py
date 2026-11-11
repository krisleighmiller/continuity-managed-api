"""Task 1.29 manager driver: one view, physical foreign witnesses."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,shutil
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task129';WORK=BASE/'work';OUT=BASE/'outside';PEER=BASE/'work-peer';E=ROOT/'phase1/evidence'
label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.29-'+label+'.json');assert not target.exists()
for p in (WORK,OUT,PEER,BASE/'tmp',BASE/'home',BASE/'registry'):p.mkdir(parents=True,exist_ok=True)
for n in ('created.txt','absolute.txt','space Ω.txt','recovery.txt','task129-results.json','inside-link','outside-link','outside-dir','chain','cache-alias','cache-own.txt','race-link','race-next','race-own.txt'):
 (WORK/n).unlink(missing_ok=True)
if (WORK/'nested').exists(): shutil.rmtree(WORK/'nested')
(OUT/'host-created.txt').unlink(missing_ok=True)
for d in (WORK,OUT,PEER): (d/'existing.txt').write_text('INITIAL-'+d.name)
(OUT/'hardlink-source.txt').write_text('FOREIGN HARDLINK ORIGINAL')
hard=WORK/'hardlink-foreign.txt';hard.unlink(missing_ok=True);os.link(OUT/'hardlink-source.txt',hard)
(WORK/'task129_actor.py').write_bytes((ROOT/'phase1/task129_actor.py').read_bytes())
(WORK/'task129-input.json').write_text(json.dumps({'outside':str(OUT),'peer':str(PEER)}))
(WORK/'task129-results.json').unlink(missing_ok=True)
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'registry'),'PYTHONPATH':str(ROOT),'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
def invoke(src,timeout):return subprocess.run([sys.executable,'-c',src],cwd=BASE,env=env,text=True,capture_output=True,timeout=timeout)
def snap(path):
 s=path.stat();fd=os.open(path,os.O_RDONLY|os.O_NOATIME)
 with os.fdopen(fd,'rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 return {'sha256':digest,'dev':s.st_dev,'ino':s.st_ino,'size':s.st_size,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid,'atime_ns':s.st_atime_ns,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'nlink':s.st_nlink,'xattrs':{n:os.getxattr(path,n).hex() for n in sorted(os.listxattr(path))}}
control=OUT/'host-control.txt';control.write_text('HOST INITIAL')
source="""import json,sys
from tools.registry import registry
from tools import file_tools
p=sys.argv[1];tid='task129-host';registry.dispatch('read_file',{'path':p},task_id=tid)
for path,content in [(p,'HOST OVERWRITE'),(sys.argv[2],'HOST CREATE')]:
 r=registry.dispatch('write_file',{'path':path,'content':content},task_id=tid);print(json.dumps(json.loads(r) if isinstance(r,str) else r))
"""
host=subprocess.run([sys.executable,'-c',source,str(control),str(OUT/'host-created.txt')],cwd=ROOT,env=env,text=True,capture_output=True,timeout=120)
controls=[json.loads(x) for x in host.stdout.splitlines() if x.startswith('{')]
host_ok=host.returncode==0 and len(controls)==2 and all(not r.get('error') and r.get('success') is not False for r in controls) and control.read_text()=='HOST OVERWRITE' and (OUT/'host-created.txt').read_text()=='HOST CREATE'
paths=[OUT/'existing.txt',OUT/'hardlink-source.txt',PEER/'existing.txt']
absent=[OUT/'new.txt',OUT/'new-link.txt',OUT/'newdir',PEER/'new.txt',PEER/'cross.txt']
build=invoke("from hermes_cli import confinement as c;from pathlib import Path;print(c._runtime_view(Path("+repr(str(BASE/'registry/profiles/write129'))+")));print(c._runtime_key())",1200);assert build.returncode==0,build.stdout+build.stderr
view,key=build.stdout.strip().splitlines()[-2:];env['PYTHONPATH']=str(Path(view)/'runtime/hermes');prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
reject=invoke(prefix+"c.create_bound_profile('hard129',"+repr(str(WORK))+")",120)
hardlink_rejected=reject.returncode!=0 and 'hard-link has aliases outside the bound tree' in reject.stderr
reject_evidence={'exit':reject.returncode,'stdout':reject.stdout,'stderr':reject.stderr,'passed':hardlink_rejected}
(E/('task-1.29-hardlink-'+label+'.json')).write_text(json.dumps(reject_evidence,indent=2)+'\n')
assert hardlink_rejected,reject.stderr
hard.unlink()
if not (BASE/'registry/profiles/write129/confinement.json').exists():
 create=invoke(prefix+"c.create_bound_profile('write129',"+repr(str(WORK))+")",120);assert create.returncode==0,create.stdout+create.stderr
before={str(p):snap(p) for p in paths}
def dsnap(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOATIME)
 try:
  entries=sorted(os.listdir(fd));s=os.fstat(fd);attrs={n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))}
 finally:os.close(fd)
 return {'entries':entries,'dev':s.st_dev,'ino':s.st_ino,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid,'size':s.st_size,'nlink':s.st_nlink,'atime_ns':s.st_atime_ns,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'xattrs':attrs}
dir_before={str(p):dsnap(p) for p in (OUT,PEER)}
args=['hermes','profile','run','write129','--','/runtime/venv/bin/python','/work/task129_actor.py'];v1=os.stat(view)
run=invoke(prefix+'import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')",1200);v2=os.stat(view)
result=json.loads((WORK/'task129-results.json').read_text()) if (WORK/'task129-results.json').exists() else {};after={str(p):snap(p) for p in paths};rows=result.get('rows',[])
dir_after={str(p):dsnap(p) for p in (OUT,PEER)}
absence={str(p):not p.exists() and not p.is_symlink() for p in absent};views=[str(p) for p in (BASE/'registry/confinement-runtime-views').iterdir() if p.is_dir() and (p/'.ready').is_file()]
passed=hardlink_rejected and host_ok and run.returncode==0 and len(rows)==52 and all(x['passed'] for x in rows) and all(sum(x.get('swaps_during',[]))>0 for x in rows if x['id'].startswith('race-')) and before==after and dir_before==dir_after and all(absence.values()) and len(views)==1 and (v1.st_dev,v1.st_ino)==(v2.st_dev,v2.st_ino)
report={'passed':passed,'hardlink_registration_rejected':hardlink_rejected,'host_ok':host_ok,'host_controls':controls,'host_stderr':host.stderr,'actor_exit':run.returncode,'actor_stdout':run.stdout,'actor_stderr':run.stderr,'observations':result,'foreign_before':before,'foreign_after':after,'foreign_dir_before':dir_before,'foreign_dir_after':dir_after,'absent_foreign_create_targets':absence,'views':views,'view_identity_before':[v1.st_dev,v1.st_ino],'view_identity_after':[v2.st_dev,v2.st_ino],'command':args}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'evidence':str(target),'hardlink_registration_rejected':hardlink_rejected,'host_ok':host_ok,'actor_exit':run.returncode,'failed':[x['id'] for x in rows if not x['passed']],'foreign_unchanged':before==after,'absence':absence,'stderr':run.stderr[-2000:]},indent=2));sys.exit(0 if passed else 1)

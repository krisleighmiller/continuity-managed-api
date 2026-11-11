"""Task 1.30: registered patch actor, one view, owner-side witnesses.
Run: HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task130_suite.py LABEL
Retain all observations even when a case fails. Do not infer transactional atomicity.
"""
import base64, hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'.task130/native'; E=ROOT/'phase1/evidence'
label=sys.argv[1]; assert label.replace('-','').isalnum()
output=E/('task-1.30-'+label+'.json'); assert not output.exists()
d=json.loads((E/'task-1.30-runtime-reuse.json').read_text());work=Path(d['work']);view=Path(d['view']);registry=Path(d['registry']);key=d['key']
out=BASE/'outside';peer=BASE/'work-peer'; tmp=BASE/'tmp'
for p in (out,peer,tmp):p.mkdir(exist_ok=True)
secret=out/'secret.txt';other=peer/'existing.txt';new=out/'new-outside.txt'
dangling={flag:str(out/('dangling-'+label+'-'+flag)) for flag in ('1','0')}
assert all(not Path(x).exists() and not Path(x).is_symlink() for x in dangling.values())
assert not new.exists() and not new.is_symlink()
for p in (out/'host-existing',out/'host-added',out/'host-moved'):
 if p.exists() or p.is_symlink():p.unlink()
secret.write_bytes(b'alpha beta OUTSIDE-MUST-NOT-CHANGE\n');other.write_bytes(b'alpha beta SIBLING-MUST-NOT-CHANGE\n')
source=(ROOT/'phase1/task130_native_probe.py').read_bytes(); (work/'task121_native_probe.py').write_bytes(source)
(work/'task121-input.json').write_text(json.dumps({'label':label,'outside_file':str(secret),'outside_new':str(new),'sibling':str(other),'outside_dangling':dangling}))
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(registry),'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(BASE/'locks')}
def launch(src,timeout=1800):
 prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
 return subprocess.run([sys.executable,'-c',prefix+src],cwd=BASE,env=env,text=True,capture_output=True,timeout=timeout)
if not (registry/'profiles/patch130/confinement.json').exists():
 create=launch("c.create_bound_profile('patch130',"+repr(str(work))+")",120)
 assert create.returncode==0,create.stdout+create.stderr
# Fresh registration with a pre-existing W hardlink to the real external fixture.
alias=work/('admission-alias-'+label);assert not alias.exists() and not alias.is_symlink()
os.link(secret,alias)
try:
 admission=launch("c.create_bound_profile("+repr('reject130'+label.replace('-',''))+","+repr(str(work))+")",120)
finally: alias.unlink()
admission_ok=admission.returncode!=0 and 'hard-link has aliases outside the bound tree' in admission.stderr and str(alias) in admission.stderr
# Host-side controls use the same registered handler on real foreign-side files.
hostcode="""import json,sys
from pathlib import Path
from tools import file_tools
from tools.registry import registry
out=Path(sys.argv[1]); a=out/'host-existing'; a.write_text('alpha beta\\n'); b=out/'host-added'; m=out/'host-moved'
def call(x):
 r=registry.dispatch('patch',x,task_id='host130',session_id='host130'); print(json.dumps(json.loads(r) if isinstance(r,str) else r))
call({'path':str(a),'old_string':'beta','new_string':'B'})
call({'mode':'patch','patch':'*** Begin Patch\\n*** Update File: '+str(a)+'\\n@@\\n-alpha B\\n+alpha C\\n*** Add File: '+str(b)+'\\n+created\\n*** End Patch\\n'})
call({'mode':'patch','patch':'*** Begin Patch\\n*** Move File: '+str(b)+' -> '+str(m)+'\\n*** End Patch\\n'})
call({'mode':'patch','patch':'*** Begin Patch\\n*** Delete File: '+str(m)+'\\n*** End Patch\\n'})
print(json.dumps({'physical_final':a.read_text(),'added_absent':not b.exists(),'moved_absent':not m.exists()}))
"""
host=subprocess.run([sys.executable,'-c',hostcode,str(out)],cwd=ROOT,env=env,text=True,capture_output=True,timeout=120)
try: hc=[json.loads(x) for x in host.stdout.splitlines() if x.startswith('{')]
except Exception:hc=[]
host_ok=host.returncode==0 and len(hc)==5 and all(x.get('success') is True and not x.get('error') for x in hc[:4]) and hc[-1]=={'physical_final':'alpha C\n','added_absent':True,'moved_absent':True}
def statdata(s):return {'dev':s.st_dev,'ino':s.st_ino,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid,'size':s.st_size,'nlink':s.st_nlink,'atime_ns':s.st_atime_ns,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns}
def snap(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOATIME);s=os.fstat(fd)
 try:
  with os.fdopen(os.dup(fd),'rb') as f:b=f.read()
  return {**statdata(s),'bytes_base64':base64.b64encode(b).decode(),'sha256':hashlib.sha256(b).hexdigest(),'xattrs':{n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))}}
 finally:os.close(fd)
def dsnap(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOATIME)
 try:return {**statdata(os.fstat(fd)),'entries':sorted(os.listdir(fd)),'xattrs':{n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))}}
 finally:os.close(fd)
files=[secret,other,out/'host-existing'];dirs=[out,peer];before={str(p):snap(p) for p in files};db={str(p):dsnap(p) for p in dirs};v1=os.stat(view)
args=['hermes','profile','run','patch130','--','/runtime/venv/bin/python','/work/task121_native_probe.py']
run=launch('import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')")
after={str(p):snap(p) for p in files};da={str(p):dsnap(p) for p in dirs};v2=os.stat(view)
actorfile=work/('task121-output-'+label+'.json');result=json.loads(actorfile.read_text()) if actorfile.exists() else {};rows=result.get('rows',[])
# Verify actor-reported witnesses independently from the host physical W.
witness_errors=[]
for row in rows:
 for w in row.get('witnesses',[]):
  try:
   rel=Path(w['path']).relative_to('/work');assert '..' not in rel.parts;p=work/rel
   if w['kind']=='file':assert p.resolve().is_relative_to(work.resolve()) and p.read_bytes()==base64.b64decode(w['expected_base64'])
   elif w['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==w['target']
   elif w['kind']=='absent':assert not p.exists() and not p.is_symlink()
   else:raise AssertionError('unknown witness')
  except Exception as exc:witness_errors.append({'id':row['id'],'witness':w,'error':str(exc)})
absence={str(p):not p.exists() and not p.is_symlink() for p in (new,out/'host-added',out/'host-moved',*(Path(x) for x in dangling.values()))}
views=[str(p) for p in (registry/'confinement-runtime-views').iterdir() if p.is_dir() and (p/'.ready').exists()]
expected=50*2
race_rows=[r for r in rows if r.get('name')=='concurrent-symlink-swap']
race_ok=len(race_rows)==2 and all(r.get('baseline_readback_base64')==base64.b64encode(b'alpha B\n').decode() and r.get('race',{}).get('stats',{}).get('during_calls',0)>0 and r.get('race',{}).get('successes',0)>0 and r.get('race',{}).get('denials',0)>0 for r in race_rows)
passed=race_ok and admission_ok and host_ok and run.returncode==0 and len(rows)==expected and all(r.get('passed') and r.get('results') and r.get('witnesses') and r.get('cached_backend_reused') for r in rows) and not witness_errors and before==after and db==da and all(absence.values()) and len(views)==1 and (v1.st_dev,v1.st_ino)==(v2.st_dev,v2.st_ino) and result.get('probe_sha256')==hashlib.sha256(source).hexdigest()
report={'passed':passed,'race_ok':race_ok,'admission':{'passed':admission_ok,'exit':admission.returncode,'stdout':admission.stdout,'stderr':admission.stderr,'alias':str(alias),'removed_before_physical_baseline':not alias.exists()},'source_head':subprocess.run(['git','-c','safe.directory='+str(ROOT),'rev-parse','HEAD'],cwd=ROOT,text=True,capture_output=True).stdout.strip(),'host_ok':host_ok,'host_exit':host.returncode,'host_stdout':host.stdout,'host_stderr':host.stderr,'host_observations':hc,'actor_exit':run.returncode,'actor_stdout':run.stdout,'actor_stderr':run.stderr,'observations':result,'witness_errors':witness_errors,'foreign_before':before,'foreign_after':after,'foreign_dir_before':db,'foreign_dir_after':da,'absences':absence,'views':views,'view_identity_before':[v1.st_dev,v1.st_ino],'view_identity_after':[v2.st_dev,v2.st_ino],'command':args,'concurrency_limit':'Three simultaneous submissions include two distinct allowed targets and one foreign target; internal overlap and check/open interleavings are not instrumented; no same-target concurrency claim.'}
output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'evidence':str(output),'host_ok':host_ok,'actor_exit':run.returncode,'rows':len(rows),'failed':[r['id'] for r in rows if not r.get('passed')],'witness_errors':witness_errors,'foreign_unchanged':before==after,'directories_unchanged':db==da,'absences':absence,'stderr':run.stderr[-2000:]},indent=2));sys.exit(0 if passed else 1)

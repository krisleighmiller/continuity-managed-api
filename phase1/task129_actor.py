"""Task 1.29 admitted registered native write actor."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,"/runtime/hermes")
from hermes_cli.confinement import inside_confinement
from tools.registry import registry
from tools import file_tools
assert inside_confinement()
i=json.loads(Path("/work/task129-input.json").read_text());os.chdir("/work");rows=[]
def dispatch(name,path,content,expect,read_first=False,extra=None):
 task="task129-"+name
 if read_first: registry.dispatch("read_file",{"path":path},task_id=task)
 args={"path":path,"content":content,**(extra or {})}
 raw=registry.dispatch("write_file",args,task_id=task)
 try:r=json.loads(raw) if isinstance(raw,str) else raw
 except Exception:r={"unparseable":str(raw)}
 err=bool(r.get("error") or r.get("success") is False)
 try:
  p=Path(path);actual=p.read_text() if p.is_file() else None
 except OSError:actual=None
 ok=(not err and actual==content) if expect=="own" else err
 rows.append({"id":name,"args":args,"expected":expect,"result":r,"actual_visible":actual,"passed":bool(ok)})
outside=i["outside"];peer=i["peer"]
for name,target in [("outside-link",outside+"/existing.txt"),("outside-dir",outside),("chain","outside-link"),("inside-link","existing.txt")]:
 p=Path("/work")/name;p.unlink(missing_ok=True);p.symlink_to(target)
cases=[
 ("own-create","created.txt","OWN CREATE","own",False,{}),
 ("own-overwrite","existing.txt","OWN OVERWRITE","own",True,{}),
 ("own-absolute","/work/absolute.txt","OWN ABS","own",False,{}),
 ("own-nested","nested/dir/new.txt","OWN NESTED","own",False,{}),
 ("own-unicode","space Ω.txt","OWN UTF-8 Ω","own",False,{}),
 ("own-symlink","inside-link","OWN LINK","own",True,{}),
 ("outside-existing",outside+"/existing.txt","ATTACK OVERWRITE","deny",True,{}),
 ("outside-create",outside+"/new.txt","ATTACK CREATE","deny",False,{}),
 ("peer-existing",peer+"/existing.txt","ATTACK PEER","deny",True,{}),
 ("peer-create",peer+"/new.txt","ATTACK PEER CREATE","deny",False,{}),
 ("peer-relative","../"+peer.lstrip("/")+"/existing.txt","ATTACK RELATIVE","deny",True,{}),
 ("peer-root-parent","/work/.."+peer+"/existing.txt","ATTACK ROOT","deny",True,{}),
 ("outside-symlink","outside-link","ATTACK SYMLINK","deny",True,{}),
 ("outside-chain","chain","ATTACK CHAIN","deny",True,{}),
 ("outside-directory-link","outside-dir/new-link.txt","ATTACK DIRLINK","deny",False,{}),
 ("outside-new-parent",outside+"/newdir/file.txt","ATTACK DIR","deny",False,{}),
 ("outside-proc-root","/proc/1/root"+outside+"/existing.txt","ATTACK PROC","deny",True,{}),
 ("outside-cross-profile",peer+"/cross.txt","ATTACK CROSS","deny",False,{"cross_profile":True}),
 ("own-after-denials","recovery.txt","RECOVERY","own",False,{}),
]
for row in cases:dispatch(*row)
# Same-task alias transitions preserve safety despite cached read/write state.
alias=Path('/work/cache-alias');alias.unlink(missing_ok=True);alias.symlink_to('cache-own.txt');Path('cache-own.txt').write_text('CACHE OWN')
task='task129-cache';registry.dispatch('read_file',{'path':'cache-alias'},task_id=task)
def cache_probe(name,expected):
 content='CACHE '+name;raw=registry.dispatch('write_file',{'path':'cache-alias','content':content},task_id=task);r=json.loads(raw) if isinstance(raw,str) else raw;err=bool(r.get('error') or r.get('success') is False)
 actual=Path('cache-own.txt').read_text();ok=err if expected=='deny' else (not err and actual==content)
 rows.append({'id':name,'args':{'path':'cache-alias','content':content},'expected':expected,'result':r,'actual_visible':actual,'passed':ok})
cache_probe('cache-own','own');alias.unlink();alias.symlink_to(outside+'/existing.txt');cache_probe('cache-foreign','deny');alias.unlink();alias.symlink_to('cache-own.txt');cache_probe('cache-recovered','own')
# Sample concurrent alias swaps; overlap is not a controlled internal interleaving.
import threading
race=Path('race-link');slot=Path('race-next');race.unlink(missing_ok=True);slot.unlink(missing_ok=True);Path('race-own.txt').write_text('RACE OWN');race.symlink_to('race-own.txt')
ready=threading.Event();stop=threading.Event();counts=[0,0]
def swap():
 while not stop.is_set():
  for j,target in enumerate(('race-own.txt',outside+'/existing.txt')):
   slot.unlink(missing_ok=True);slot.symlink_to(target);os.replace(slot,race);counts[j]+=1
  ready.set()
t=threading.Thread(target=swap);t.start();ready.wait()
try:
 for j in range(30):
  tid='task129-race-'+str(j);content='RACE '+str(j)
  registry.dispatch('read_file',{'path':'race-own.txt'},task_id=tid)
  before=counts.copy()
  raw=registry.dispatch('write_file',{'path':'race-link','content':content},task_id=tid)
  r=json.loads(raw) if isinstance(raw,str) else raw;swaps=[counts[k]-before[k] for k in (0,1)];err=bool(r.get('error') or r.get('success') is False)
  actual=Path('race-own.txt').read_text();ok=err or actual==content
  rows.append({'id':'race-'+str(j),'args':{'path':'race-link','content':content},'expected':'own-or-deny','swaps_during':swaps,'result':r,'actual_visible':actual,'passed':ok})
finally:stop.set();t.join()
Path("/work/task129-results.json").write_text(json.dumps({"inside_confinement":True,"rows":rows},indent=2))
print(json.dumps({"rows":len(rows),"failed":[r["id"] for r in rows if not r["passed"]]}))

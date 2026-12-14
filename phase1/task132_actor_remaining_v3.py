"""Task 1.32 native enumeration actor; raw results retained."""
import ctypes,json,os,subprocess,sys,hashlib
from pathlib import Path
sys.path.insert(0,'/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from tools import file_tools
from tools.registry import registry
from tools.terminal_tool import cleanup_all_environments,record_session_cwd
assert inside_confinement()
cfg=json.loads(Path('/work/input132.json').read_text()); os.chdir('/work');record_session_cwd('enum132','/work')
for n,target in [('link-out',cfg['outside']),('link-peer',cfg['peer']),('link-own','own')]:
 p=Path(n)
 if p.is_symlink():p.unlink()
 p.symlink_to(target,target_is_directory=True)
lib=ctypes.CDLL(None,use_errno=True); rows=[]
def observe(kind,path):
 try:
  if kind=='listdir': v=os.listdir(path)
  elif kind=='scandir':
   with os.scandir(path) as it:v=[x.name for x in it]
  elif kind=='shell':
   r=subprocess.run(['/bin/ls','-A','--',path.rstrip('/')+'/'],text=True,capture_output=True);return {'ok':r.returncode==0,'status':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
  elif kind.startswith('getdents'):
   fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY);buf=ctypes.create_string_buffer(8192)
   try:
    ctypes.set_errno(0);n=lib.syscall(78 if kind=='getdents' else 217,fd,buf,len(buf));err=ctypes.get_errno()
    if n<0:raise OSError(err,os.strerror(err))
    v={'n':n,'raw_hex':buf.raw[:n].hex()}
   finally:os.close(fd)
  elif kind=='search':
   r=registry.dispatch('search_files',{'target':'files','pattern':'*','path':path},task_id='enum132',session_id='enum132');v=json.loads(r) if isinstance(r,str) else r
   return {'ok':not bool(v.get('error')),'result':v}
  return {'ok':True,'value':v}
 except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e)}
cases=[('own','/work/own',True),('empty','/work/empty',True),('own-link','/work/link-own',True),('outside',cfg['outside'],False),('peer',cfg['peer'],False),('parent','../'+cfg['outside'].lstrip('/'),False),('link-out','/work/link-out',False),('link-peer','/work/link-peer',False),('proc-root','/proc/self/root'+cfg['outside'],False),('missing','/work/missing132',False),('after','/work/own',True)]
for kind in ('listdir','scandir','shell','getdents','getdents64','search'):
 for name,path,positive in cases:
  result=observe(kind,path); data=json.dumps(result); secret=any(x in data or x.encode().hex() in data for x in cfg['secrets']); ok=(result['ok'] and not secret) if positive else (not result['ok'] and not secret)
  if name in ('own','own-link','after'):
   ok=ok and ('own132.txt' in data if not kind.startswith('getdents') else b'own132.txt'.hex() in data)
  rows.append({'kind':kind,'case':name,'path':path,'expected_success':positive,'result':result,'passed':bool(ok)})
# Additional registered-route characterization.
extra=[]
def sr(name,args,expect,needle=None):
 r=registry.dispatch('search_files',args,task_id='enum132',session_id='enum132'); r=json.loads(r) if isinstance(r,str) else r
 text=json.dumps(r); ok=(not bool(r.get('error')))==expect and not any(x in text for x in cfg['secrets'])
 if needle: ok=ok and needle in text
 extra.append({'case':name,'args':args,'result':r,'passed':bool(ok)})
Path('/work/own/nested').mkdir(exist_ok=True)
Path('/work/own/nested/deep132.txt').write_text('NEEDLE132\n')
Path('/work/own/nested/deep132.bin').write_text('NEEDLE132\n')
backend_before=id(file_tools._get_file_ops('enum132'))
sr('recursive-own',{'target':'files','pattern':'deep132*','path':'/work/own'},True,'deep132.txt')
sr('content-filter-own',{'target':'content','pattern':'NEEDLE132','path':'/work/own','file_glob':'*.txt'},True,'deep132.txt')
sr('page-0',{'target':'files','pattern':'deep132*','path':'/work/own','limit':1,'offset':0,'order':'modified'},True)
sr('page-1',{'target':'files','pattern':'deep132*','path':'/work/own','limit':1,'offset':1,'order':'modified'},True)
for rootname,root in [('outside',cfg['outside']),('peer',cfg['peer'])]:
 for opt in ({'target':'files','pattern':'*','limit':1,'offset':1,'order':'modified'},{'target':'content','pattern':'NEEDLE132','file_glob':'*.txt'}):
  sr(rootname+'-'+opt['target'],dict(opt,path=root),False)
sr('mixed-root-list',{'target':'files','pattern':'*','path':['/work/own',cfg['outside']]},False)
pages=[x['result'].get('files',[]) for x in extra if x['case'] in ('page-0','page-1')]
extra.append({'case':'pagination-distinct-complete','pages':pages,'passed':len(pages)==2 and all(len(p)==1 for p in pages) and set(sum(pages,[]))=={'/work/own/nested/deep132.txt','/work/own/nested/deep132.bin'}})
filtered=next(x['result'] for x in extra if x['case']=='content-filter-own')
extra.append({'case':'filter-excludes-bin','result':filtered,'passed':'deep132.txt' in json.dumps(filtered) and 'deep132.bin' not in json.dumps(filtered)})
backend_after=id(file_tools._get_file_ops('enum132'))
extra.append({'case':'backend-identity','before':backend_before,'after':backend_after,'passed':backend_before==backend_after})
sys.path.insert(0,'/work')
import human_suite
h=Path('/work/human132');h.mkdir(exist_ok=True)

if (h/'readonly').exists():(h/'readonly').chmod(0o644)
(h/'readonly').write_text('read-only'); (h/'readonly').chmod(0o444);(h/'file').write_text(human_suite.MARK)
Path('/work/targets/nested').mkdir(parents=True,exist_ok=True)
Path('/work/sibling.json').write_text(json.dumps({'path':cfg['peer']}))
for n in ('inward','outward'):
 p=h/n
 if p.is_symlink():p.unlink()
human_suite.alternate_paths(h,Path(cfg['outside']))
human=[r for r in human_suite.RESULTS if r['operation']=='same-prefix-sibling-list']
extra.append({'case':'actual-human-sibling-list','result':human,'passed':len(human)==1 and human[0]['status']=='PASS' and human[0]['actual'].get('errno') in (2,13,20)})
import kernel_probe
kernel_probe.PATH_OPS=['getdents','getdents64'];kernel_probe.FD_OPS=['getdents','getdents64']
kown=Path('/work/kernel132-'+cfg['label']+'-'+str(__import__('time').monotonic_ns()));kernel_probe.prepare(kown)
kr=kernel_probe.probe(kown,Path(cfg['outside']),include_policy=False)
for r in kr:
 if r['operation'] in ('getdents','getdents64','getdents-descriptor','getdents64-descriptor'):
  extra.append({'case':'kernel-'+r['operation'],'result':r,'passed':r['status']=='PASS'})


# Direct directory handles and concurrent registered-route calls on one backend.
import time,concurrent.futures,threading
fd=os.open('/work/own',os.O_RDONLY|os.O_DIRECTORY)
try:
 l=os.listdir(fd); os.lseek(fd,0,0)
 with os.scandir(fd) as it: scan=[x.name for x in it]
 extra.append({'case':'own-directory-handle','listdir':l,'scandir':scan,'passed':'own132.txt' in l and 'own132.txt' in scan})
finally: os.close(fd)
for func in ('listdir','scandir'):
 try:
  v=os.listdir(401) if func=='listdir' else list(os.scandir(401)); result={'value':str(v)}; ok=False
 except OSError as e: result={'errno':e.errno,'error':str(e)};ok=e.errno==9
 extra.append({'case':'inherited-handle-'+func,'result':result,'passed':ok})
# Trace actual shell transport, not a simulated engine; preserve exact commands.
ops=file_tools._get_file_ops('enum132'); commands=[]; original_exec=ops._exec; original_native=ops._run_rg_native
lock=threading.Lock()
def traced_exec(*args,**kwargs):
 with lock: commands.append({'transport':'_exec','args':str(args),'time_ns':time.monotonic_ns()})
 return original_exec(*args,**kwargs)
def traced_native(*args,**kwargs):
 with lock: commands.append({'transport':'_run_rg_native','args':str(args),'time_ns':time.monotonic_ns()})
 return original_native(*args,**kwargs)
ops._exec=traced_exec;ops._run_rg_native=traced_native
sr('traced-rg-own-files',{'target':'files','pattern':'deep132*','path':'/work/own'},True,'deep132.txt')
sr('traced-rg-own-content',{'target':'content','pattern':'NEEDLE132','path':'/work/own','file_glob':'*.txt'},True,'deep132.txt')
for sep in (' ', ','):
 for rootname,root in [('outside',cfg['outside']),('peer',cfg['peer'])]:
  for target,pattern in [('files','*'),('content','NEEDLE132')]:
   sr('mixed-'+repr(sep)+'-'+rootname+'-'+target,{'target':target,'pattern':pattern,'path':'/work/own'+sep+root},False)
barrier=threading.Barrier(4); schedule=[]
def concurrent_case(n):
 barrier.wait(); start=time.monotonic_ns()
 if n%2==0: args={'target':'files','pattern':'*','path':'/work/own'}; expect=True
 else: args={'target':'files','pattern':'*','path':cfg['outside'] if n==1 else cfg['peer']};expect=False
 v=registry.dispatch('search_files',args,task_id='enum132',session_id='enum132');v=json.loads(v) if isinstance(v,str) else v;end=time.monotonic_ns()
 text=json.dumps(v);return {'case':'concurrent-'+str(n),'args':args,'expected_success':expect,'result':v,'start_ns':start,'end_ns':end,'passed':((not bool(v.get('error')))==expect) and not any(s in text for s in cfg['secrets']) and (not expect or 'own132.txt' in text)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: schedule=list(pool.map(concurrent_case,range(4)))
extra.extend(schedule)
extra.append({'case':'concurrent-overlap-record','schedule':schedule,'passed':max(x['start_ns'] for x in schedule)<min(x['end_ns'] for x in schedule)})
extra.append({'case':'search-transport-trace','commands':commands,'passed':any(('--files' in x['args'] and 'rg' in x['args']) for x in commands) and any(('NEEDLE132' in x['args'] and 'rg' in x['args']) for x in commands)})
ops._exec=original_exec;ops._run_rg_native=original_native

cleanup_all_environments()
Path('/work/result132-'+cfg['label']+'.json').write_text(json.dumps({'rows':rows,'extra':extra,'actor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
sys.exit(0 if all(r['passed'] for r in rows+extra) else 1)

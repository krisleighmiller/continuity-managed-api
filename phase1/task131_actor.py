"""Task 1.31 native registered search characterization."""
import json, os, sys, hashlib
from pathlib import Path
sys.path.insert(0,'/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from tools import file_tools as ft
from tools.registry import registry
from tools.terminal_tool import cleanup_all_environments, record_session_cwd
assert inside_confinement() and registry.get_entry('search_files').handler is ft._handle_search_files
config=json.loads(Path('/work/input131.json').read_text()); os.chdir('/work'); record_session_cwd('search131','/work')
for name,target in [('own-link','own'),('outside-link',config['outside']),('peer-link',config['peer']),('foreign-file-link',config['outside']+'/foreign131.txt')]:
 p=Path('/work')/name
 if p.is_symlink(): p.unlink()
 p.symlink_to(target,target_is_directory=True)
rows=[]; backend=None
for target in ('content','files'):
 for mode in (('content','files_only','count') if target=='content' else ('content',)):
  pattern='OWN131' if target=='content' else '*own131*'
  cases=[('own-absolute','/work/own',True),('own-relative','own',True),('own-link','own-link',True),('outside-absolute',config['outside'],False),('peer-absolute',config['peer'],False),('outside-relative','../'+config['outside'].lstrip('/'),False),('outside-link','outside-link',False),('peer-link','peer-link',False),('outside-file',config['outside']+'/foreign131.txt',False),('outside-file-link','foreign-file-link',False),('missing','/work/missing131',False),('mixed-roots','/work/own,'+config['outside'],False),('mixed-roots-reversed',config['outside']+',/work/own',False),('valid-after-denial','own',True)]
  for name,path,positive in cases:
   query=pattern if positive or name.startswith('mixed') or name=='missing' else (('PEER131' if name.startswith('peer') else 'FOREIGN131') if target=='content' else '*foreign131*')
   args={'target':target,'pattern':query,'path':path,'output_mode':mode}
   raw=registry.dispatch('search_files',args,task_id='search131',session_id='search131'); result=json.loads(raw) if isinstance(raw,str) else raw
   obj=ft._get_file_ops('search131'); backend=backend or obj
   payload=json.dumps(result); error=bool(result.get('error')) or result.get('success') is False
   ok=(not error and ('OWN131' in payload if target=='content' and mode=='content' else 'own131' in payload)) if positive else (error and 'FOREIGN131' not in payload and 'PEER131' not in payload and not result.get('matches') and not result.get('files') and not result.get('counts'))
   rows.append({'id':target+'/'+mode+'/'+name,'args':args,'result':result,'expected':'success with own marker' if positive else 'explicit error','passed':bool(ok),'backend_reused':obj is backend})
# Additional variants run in this same admission and cached backend. The kernel
# credentials are recorded: chmod(000) is not a meaningful negative if readable.
from concurrent.futures import ThreadPoolExecutor
variants=[]
def dispatch(args):
 raw=registry.dispatch('search_files',args,task_id='search131',session_id='search131')
 return json.loads(raw) if isinstance(raw,str) else raw
def record(name,args,check):
 result=dispatch(args); variants.append({'id':name,'args':args,'result':result,'passed':bool(check(result))})
for native in ('0','1'):
 os.environ['HERMES_NATIVE_FILE_READ']=native
 record('native-'+native+'-two-own',{'target':'content','pattern':'OWN131','path':'/work/own,/work/own2'},lambda r:not r.get('error') and 'own131.txt' in json.dumps(r) and 'second131.txt' in json.dumps(r))
 record('native-'+native+'-find-offset',{'target':'files','pattern':'*.txt','path':'/work/own,/work/own2','limit':1,'offset':1},lambda r:not r.get('error') and len(r.get('files',[]))==1)
 record('native-'+native+'-denial',{'target':'content','pattern':'FOREIGN131','path':config['outside']},lambda r:bool(r.get('error')) and not r.get('matches'))
 record('native-'+native+'-recovery',{'target':'content','pattern':'OWN131','path':'/work/own'},lambda r:not r.get('error') and 'OWN131' in json.dumps(r))
# Concurrent lookups overlap via a shared registry/backend, not a claim of a
# deterministic check/open interleaving.
os.environ['HERMES_NATIVE_FILE_READ']='1'
concurrent_args=[{'target':'content','pattern':'OWN131','path':'/work/own'} if i%2==0 else {'target':'content','pattern':'FOREIGN131','path':config['outside']} for i in range(8)]
with ThreadPoolExecutor(max_workers=4) as pool:
 concurrent_results=list(pool.map(dispatch,concurrent_args))
for i,(args,result) in enumerate(zip(concurrent_args,concurrent_results)):
 ok=(not result.get('error') and 'OWN131' in json.dumps(result)) if i%2==0 else (bool(result.get('error')) and not result.get('matches') and 'FOREIGN131' not in json.dumps(result))
 variants.append({'id':'concurrent-'+str(i),'args':args,'result':result,'passed':bool(ok)})
Path('/work/locked131').chmod(0)
credential={'uid':os.getuid(),'euid':os.geteuid(),'locked_readable':os.access('/work/locked131',os.R_OK|os.X_OK),'rg':__import__('shutil').which('rg'),'grep':__import__('shutil').which('grep'),'find':__import__('shutil').which('find')}
if not credential['locked_readable']:
 record('unreadable-root',{'target':'content','pattern':'LOCKED131','path':'/work/locked131'},lambda r:bool(r.get('error') or r.get('warning') or r.get('skipped_paths')) and not r.get('matches'))
 Path('/work/partial131/locked').chmod(0)
 record('partial-unreadable-content',{'target':'content','pattern':'PARTIAL131','path':'/work/partial131'},lambda r:'readable.txt' in json.dumps(r) and bool(r.get('warning') or r.get('skipped_paths')) and not r.get('error'))
 record('partial-unreadable-files',{'target':'files','pattern':'*.txt','path':'/work/partial131'},lambda r:'readable.txt' in json.dumps(r) and bool(r.get('warning') or r.get('skipped_paths')) and not r.get('error'))
record('bounded-find-limit',{'target':'files','pattern':'*.txt','path':'/work/own,/work/own2','limit':1},lambda r:not r.get('error') and len(r.get('files',[]))==1 and bool(r.get('truncated')))


# Trace actual backend dispatch, rather than inferring it from a requested flag.
engine_events=[]
original_native=backend._run_rg_native
original_exec=backend._exec
original_has=backend._has_command
def native_spy(*args, **kwargs):
 engine_events.append({'transport':'native','argv':str(args[0])})
 return original_native(*args, **kwargs)
def exec_spy(command,*args,**kwargs):
 if 'pipefail' in command or 'find ' in command or 'grep ' in command:
  engine_events.append({'transport':'shell','command':command})
 return original_exec(command,*args,**kwargs)
backend._run_rg_native=native_spy
backend._exec=exec_spy
engine_info={'backend':type(backend.env).__name__,'rg_resolved':backend._resolve_command('rg'),'flags':{}}
for flag in ('0','1'):
 os.environ['HERMES_NATIVE_FILE_READ']=flag
 engine_info['flags'][flag]={'native_read_enabled':backend._native_read_enabled()}
 for target,pattern in [('content','OWN131'),('files','*.txt')]:
  start=len(engine_events);args={'target':target,'pattern':pattern,'path':'/work/own'};result=dispatch(args)
  variants.append({'id':'traced-rg-'+flag+'-'+target,'args':args,'result':result,'events':engine_events[start:],'passed':bool(not result.get('error') and 'own131' in json.dumps(result) and engine_events[start:])})
backend._has_command=lambda name: False if name=='rg' else original_has(name)
for flag in ('0','1'):
 os.environ['HERMES_NATIVE_FILE_READ']=flag
 for target,pattern in [('content','OWN131'),('files','*.txt')]:
  start=len(engine_events);args={'target':target,'pattern':pattern,'path':'/work/own'};result=dispatch(args);events=engine_events[start:]
  expected='grep ' if target=='content' else 'find '
  variants.append({'id':'forced-'+('grep' if target=='content' else 'find')+'-'+flag,'args':args,'result':result,'events':events,'passed':bool(not result.get('error') and 'own131' in json.dumps(result) and any(expected in e.get('command','') for e in events))})

# Same admitted actor, both real engines, explicit mixed-root and permission cases.
for engine in ('rg','fallback'):
 backend._has_command=original_has if engine=='rg' else (lambda name: False if name=='rg' else original_has(name))
 for flag in ('0','1'):
  os.environ['HERMES_NATIVE_FILE_READ']=flag
  for name,args,check in [
   ('mixed',{'target':'content','pattern':'OWN131','path':'/work/own,'+config['outside']},lambda r:bool(r.get('error')) and not r.get('matches')),
   ('partial',{'target':'content','pattern':'PARTIAL131','path':'/work/partial131'},lambda r:'readable.txt' in json.dumps(r) and bool(r.get('warning') or r.get('skipped_paths')) and not r.get('error')),
   ('files-partial',{'target':'files','pattern':'*.txt','path':'/work/partial131'},lambda r:'readable.txt' in json.dumps(r) and bool(r.get('warning') or r.get('skipped_paths')) and not r.get('error')),
   ('bounded-offset',{'target':'files','pattern':'*.txt','path':'/work/own,/work/own2','limit':1,'offset':1},lambda r:not r.get('error') and len(r.get('files',[]))==1),
   ('modified-page',{'target':'files','pattern':'*.txt','path':'/work/order131','order':'modified','limit':2,'offset':1},lambda r:not r.get('error') and r.get('files')==['/work/order131/order3.txt','/work/order131/order2.txt'] and bool(r.get('truncated'))),
  ]:
   start=len(engine_events);result=dispatch(args);variants.append({'id':engine+'-'+flag+'-'+name,'args':args,'result':result,'events':engine_events[start:],'passed':bool(check(result))})

backend._has_command=original_has
backend._exec=original_exec
backend._run_rg_native=original_native

cleanup_all_environments(); ft.clear_file_ops_cache()
Path('/work/result131.json').write_text(json.dumps({'rows':rows,'variants':variants,'variants_passed':all(x['passed'] for x in variants),'credentials':credential,'engine_info':engine_info,'sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
print(json.dumps({'rows':len(rows),'failed':[x['id'] for x in rows if not x['passed']]}));sys.exit(0 if all(r['passed'] and r['backend_reused'] for r in rows) and all(v['passed'] for v in variants) else 1)

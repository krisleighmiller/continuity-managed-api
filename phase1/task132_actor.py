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
cleanup_all_environments()
Path('/work/result132.json').write_text(json.dumps({'rows':rows,'actor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
sys.exit(0 if all(r['passed'] for r in rows) else 1)

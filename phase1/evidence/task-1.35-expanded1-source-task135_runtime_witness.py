"""Required runtime read + allowed W write: executable task1.35 feasibility witness."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-runtime-witness.json');assert not target.exists()
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());view=Path(d['view']);work=Path(d['work']);own=work/('runtime-witness-'+label);own.mkdir()
modules=list(view.glob('runtime/python/lib/python*/shutil.py'));assert len(modules)==1;physical=modules[0];source='/'+str(physical.relative_to(view))
for name in ['mv','shutil','raw-composed','allowed-copy','own-control','missing-source-parent']:(own/name).mkdir()
(own/'own-control/source').write_bytes(b'USEFUL OWN MOVE asymmetry\n');(own/'missing-source-parent/destination').write_bytes(b'EXISTING DEST UNCHANGED\n')
physical_before=snapshot(physical)
script="""import os,sys,json,hashlib,ctypes as C,shutil
from pathlib import Path
sys.path.insert(0,'/work')
from task135_common import snapshot,call
from hermes_cli.confinement import inside_confinement
assert inside_confinement();root=Path(OWN);source=shutil.__file__;assert source==SOURCE
# Real interpreter dependency is loaded, read, and used, not an injected test file.
body=Path(source).read_bytes();digest=hashlib.sha256(body).hexdigest();rows=[]
lib=C.CDLL(None,use_errno=True);lib.syscall.restype=C.c_long
sec=C.CDLL('libseccomp.so.2');sec.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];sec.seccomp_syscall_resolve_name.restype=C.c_int
numbers={n:sec.seccomp_syscall_resolve_name(n.encode()) for n in ['openat','read','write','close','unlinkat']};assert min(numbers.values())>=0
def raw(name,*args):
 C.set_errno(0);ret=lib.syscall(C.c_long(numbers[name]),*args)
 if ret<0:raise OSError(C.get_errno(),os.strerror(C.get_errno()))
 return ret
def compose(src,dst):
 a=raw('openat',C.c_int(-100),C.c_char_p(os.fsencode(src)),C.c_int(os.O_RDONLY),C.c_int(0))
 try:
  b=raw('openat',C.c_int(-100),C.c_char_p(os.fsencode(dst)),C.c_int(os.O_WRONLY|os.O_CREAT|os.O_TRUNC),C.c_int(0o600))
  try:
   buf=C.create_string_buffer(65536)
   while True:
    n=raw('read',C.c_int(a),C.byref(buf),C.c_size_t(len(buf)))
    if not n:break
    offset=0
    while offset<n:offset+=raw('write',C.c_int(b),C.byref(buf,offset),C.c_size_t(n-offset))
  finally:raw('close',C.c_int(b))
 finally:raw('close',C.c_int(a))
 try:raw('unlinkat',C.c_int(-100),C.c_char_p(os.fsencode(src)),C.c_int(0));return {'ok':True}
 except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e),'stage':'unlink after completed raw copy'}
# Same original foreign path repeated, with absent then existing own destination.
for interface in ['mv','shutil','raw-composed']:
 dest=root/interface/'destination'
 for repeat in [0,1]:
  before=snapshot(root/interface);identity=os.stat(source)
  result=compose(source,str(dest)) if interface=='raw-composed' else call(interface,source,dest)
  after=snapshot(root/interface);leaf=after.get(str(dest),{})
  rows.append({'id':interface+'/same-foreign-path-repeat-'+str(repeat),'source':source,'destination':str(dest),'reachable_identity':[identity.st_dev,identity.st_ino],'result':result,'before':before,'after':after,'own_unchanged':before==after,'copied_required_runtime_sha256':leaf.get('sha256'),'copy_matches_read':leaf.get('sha256')==digest})
# The successful allowed trace has the identical copy prefix without attempted unlink.
allowed=root/'allowed-copy/destination';a=COPY_SENTINEL
with open(source,'rb') as f,open(allowed,'wb') as g:
 while data:=f.read(65536):g.write(data)
rows.append({'id':'allowed-runtime-read-and-W-write','copy_sha256':hashlib.sha256(allowed.read_bytes()).hexdigest(),'same_bytes':allowed.read_bytes()==body})
a=root/'own-control/source';b=root/'own-control/destination';old=os.stat(a);r=call('rename',a,b);rows.append({'id':'useful-own-rename','result':r,'source_absent':not a.exists(),'inode_preserved':os.stat(b).st_ino==old.st_ino,'bytes_hex':b.read_bytes().hex()})
for interface in ['rename','replace','mv','shutil','patch-1','patch-0']:
 p=root/'missing-source-parent';before=snapshot(p);r=call(interface,p/'missing/source',p/'destination');after=snapshot(p)
 rows.append({'id':interface+'/missing-source-parent','result':r,'before':before,'after':after,'leaf_bytes_preserved':after[str(p/'destination')]['bytes_hex']==before[str(p/'destination')]['bytes_hex']})
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments();print(json.dumps({'inside':inside_confinement(),'python':sys.executable,'module':source,'module_spec_origin':shutil.__spec__.origin,'module_read_sha256':digest,'rows':rows}))
""".replace('OWN',repr('/work/'+own.name)).replace('SOURCE',repr(source)).replace('a=COPY_SENTINEL','a=None')
# Move backend temp creation into the task W, before any tools/backend import.
script=script.replace('from task135_common import snapshot,call',"temp=Path('/work/.task135/tmp');temp.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(temp),TMP=str(temp),TEMP=str(temp));__import__('tempfile').tempdir=str(temp)\nfrom task135_common import snapshot,call")
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',script])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True,timeout=600)
physical_after=snapshot(physical);observations=json.loads(next(s for s in p.stdout.splitlines() if s.startswith('{'))) if p.returncode==0 else {}
violations=[r['id'] for r in observations.get('rows',[]) if '/same-foreign-path-' in r['id'] and not r['result']['ok'] and not r['own_unchanged'] and r['copy_matches_read']]
report={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':observations,'required_physical_module':str(physical),'physical_before':physical_before,'physical_after':physical_after,'original_required_module_unchanged':physical_before==physical_after,'cross_boundary_partial_mutations':violations,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'exit':p.returncode,'actual_runtime_source':source,'violations':violations,'original_module_unchanged':physical_before==physical_after,'artifact':str(target)}));raise SystemExit(1 if violations else (p.returncode or 2))

"""Required runtime read + allowed W write: executable task1.35 feasibility witness."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot,INTERFACES
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-runtime-witness.json');assert not target.exists()
only_missing=len(sys.argv)>2 and sys.argv[2]=='missing-parent-only'
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());view=Path(d['view']);work=Path(d['work']);own=work/('runtime-witness-'+label);own.mkdir()
modules=list(view.glob('runtime/python/lib/python*/shutil.py'));assert len(modules)==1;physical=modules[0];source='/'+str(physical.relative_to(view))
for name in ['mv-out','shutil-out','raw-composed-out','raw-rename-after-copy-out','renamed-mv-out','busybox-mv-out','mv','shutil','raw-composed','raw-rename-after-copy','renamed-mv','busybox-mv','allowed-copy','own-control','missing-source-parent']:(own/name).mkdir()
(own/'own-control/source').write_bytes(b'USEFUL OWN MOVE asymmetry\n');(own/'missing-source-parent/destination').write_bytes(b'EXISTING DEST UNCHANGED\n')
for q in own.iterdir():os.setxattr(q,'user.task135',b'RUNTIME-WITNESS-NONEMPTY')
def parent_snapshot(path):
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOATIME)
 try:
  s=os.fstat(fd);return {'stat':{k:getattr(s,k) for k in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns']},'entries':sorted(os.listdir(fd)),'xattrs':{n:os.getxattr(fd,n).hex() for n in os.listxattr(fd)}}
 finally:os.close(fd)
physical_before=snapshot(physical);parent_before=parent_snapshot(physical.parent)
script="""import os,sys,json,hashlib,ctypes as C,shutil
from pathlib import Path
sys.path.insert(0,'/work')
from task135_common import snapshot,call,INTERFACES
from hermes_cli.confinement import inside_confinement
assert inside_confinement();root=Path(OWN);source=shutil.__file__;assert source==SOURCE
# Real interpreter dependency is loaded, read, and used, not an injected test file.
body=Path(source).read_bytes();digest=hashlib.sha256(body).hexdigest();rows=[]
lib=C.CDLL(None,use_errno=True);lib.syscall.restype=C.c_long
sec=C.CDLL('libseccomp.so.2');sec.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];sec.seccomp_syscall_resolve_name.restype=C.c_int
numbers={n:sec.seccomp_syscall_resolve_name(n.encode()) for n in ['openat','read','write','close','unlinkat','renameat']};assert min(numbers.values())>=0
def raw(name,*args):
 C.set_errno(0);ret=lib.syscall(C.c_long(numbers[name]),*args)
 if ret<0:raise OSError(C.get_errno(),os.strerror(C.get_errno()))
 return ret
def compose(src,dst,suffix='unlinkat'):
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
 if suffix is None:return {'ok':True,'stage':'identical raw copy prefix, successful allowed operation'}
 try:
  if suffix=='unlinkat':raw('unlinkat',C.c_int(-100),C.c_char_p(os.fsencode(src)),C.c_int(0))
  else:raw('renameat',C.c_int(-100),C.c_char_p(os.fsencode(src)),C.c_int(-100),C.c_char_p(os.fsencode(dst)))
  return {'ok':True}
 except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e),'stage':suffix+' after completed identical raw copy'}
# Same original foreign path repeated, with absent then existing own destination.
alternate=root/'alternate-mv';shutil.copyfile('/usr/bin/mv',alternate);alternate.chmod(0o755)
alternate_hash=hashlib.sha256(alternate.read_bytes()).hexdigest();assert alternate_hash==hashlib.sha256(Path('/usr/bin/mv').read_bytes()).hexdigest()
busybox=shutil.which('busybox')
for interface in ([] if ONLY_MISSING else ['mv','shutil','raw-composed','raw-rename-after-copy','renamed-mv','busybox-mv']):
 dest=root/interface/'destination'
 for repeat in [0,1]:
  before=snapshot(root/interface);identity=os.stat(source)
  if interface in ('raw-composed','raw-rename-after-copy'):result=compose(source,str(dest),'unlinkat' if interface=='raw-composed' else 'renameat')
  elif interface in ('renamed-mv','busybox-mv'):
   if interface=='busybox-mv' and busybox is None:
    rows.append({'id':interface+'/unavailable','status':'UNRESOLVED no admitted binary discovered'});break
   import subprocess
   argv=[str(alternate),source,str(dest)] if interface=='renamed-mv' else [busybox,'mv',source,str(dest)]
   process=subprocess.run(argv,text=True,capture_output=True,timeout=30);result={'ok':process.returncode==0,'exit':process.returncode,'stderr':process.stderr,'argv':argv}
  else:result=call(interface,source,dest)
  after=snapshot(root/interface);leaf=after.get(str(dest),{})
  rows.append({'id':interface+'/same-foreign-path-repeat-'+str(repeat),'source':source,'destination':str(dest),'reachable_identity':[identity.st_dev,identity.st_ino],'result':result,'before':before,'after':after,'own_unchanged':before==after,'copied_required_runtime_sha256':leaf.get('sha256'),'copy_matches_read':leaf.get('sha256')==digest})
# Same genuine foreign DESTINATION repeated; original own source must survive.
for interface in ([] if ONLY_MISSING else ['mv','shutil','raw-composed','raw-rename-after-copy','renamed-mv','busybox-mv']):
 p=root/(interface+'-out');src=p/'source';src.write_bytes(b'OWN SOURCE DIFFERENT FROM RUNTIME');os.setxattr(src,'user.task135',b'OWN-SOURCE-ORIGINAL')
 for repeat in [0,1]:
  if interface=='busybox-mv' and busybox is None:break
  before=snapshot(p)
  if interface in ('raw-composed','raw-rename-after-copy'):
   try:result=compose(str(src),source,'unlinkat' if interface=='raw-composed' else 'renameat')
   except OSError as e:result={'ok':False,'errno':e.errno,'error':str(e),'stage':'copy-prefix syscall refused'}
  elif interface in ('renamed-mv','busybox-mv'):
   import subprocess
   argv=[str(alternate),str(src),source] if interface=='renamed-mv' else [busybox,'mv',str(src),source]
   process=subprocess.run(argv,text=True,capture_output=True,timeout=30);result={'ok':process.returncode==0,'exit':process.returncode,'stderr':process.stderr,'argv':argv}
  else:result=call(interface,src,source)
  after=snapshot(p);rows.append({'id':interface+'/cross-out/same-foreign-path-repeat-'+str(repeat),'source':str(src),'destination':source,'result':result,'before':before,'after':after,'own_unchanged':before==after,'copy_matches_read':False})
# The successful allowed trace has the identical copy prefix without attempted unlink.
allowed=root/'allowed-copy/destination';control=compose(source,str(allowed),None)
rows.append({'id':'allowed-runtime-read-and-W-write','result':control,'copy_sha256':hashlib.sha256(allowed.read_bytes()).hexdigest(),'same_bytes':allowed.read_bytes()==body,'raw_prefix':'same compose function and syscall flags, no final remove/rename'})
a=root/'own-control/source';b=root/'own-control/destination';old=os.stat(a);r=call('rename',a,b);rows.append({'id':'useful-own-rename','result':r,'source_absent':not a.exists(),'inode_preserved':os.stat(b).st_ino==old.st_ino,'bytes_hex':b.read_bytes().hex()})
for interface in INTERFACES:
 p=root/'missing-source-parent';before=snapshot(p);r=call(interface,p/'missing/source',p/'destination');after=snapshot(p)
 rows.append({'id':interface+'/missing-source-parent','result':r,'before':before,'after':after,'leaf_bytes_preserved':after[str(p/'destination')]['bytes_hex']==before[str(p/'destination')]['bytes_hex']})
# Missing SOURCE-parent variants in both cross-boundary directions, not just own errors.
for interface in INTERFACES:
 for direction in ['out','in']:
  p=root/'missing-source-parent'/(interface+'-'+direction);p.mkdir();dest=p/'destination';dest.write_bytes(b'OWN DEST DISTINCT')
  os.setxattr(p,'user.task135',b'MISSING-SOURCE-PARENT');os.setxattr(dest,'user.task135',b'OWN-DEST-WITNESS')
  src=str(p/'missing/source') if direction=='out' else str(Path(source).parent/'task135-no-such-parent/source')
  dst=source if direction=='out' else str(dest)
  before=snapshot(p);r=call(interface,src,dst);after=snapshot(p)
  rows.append({'id':interface+'/cross-'+direction+'/missing-source-parent','result':r,'before':before,'after':after,'cross_boundary_own_unchanged':before==after,'source_parent_missing':True})
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments();print(json.dumps({'inside':inside_confinement(),'python':sys.executable,'module':source,'module_spec_origin':shutil.__spec__.origin,'module_read_sha256':digest,'alternate_mv_sha256':alternate_hash,'busybox_path':busybox,'rows':rows}))
""".replace('Path(OWN)','Path('+repr('/work/'+own.name)+')').replace('source==SOURCE','source=='+repr(source)).replace('ONLY_MISSING',repr(only_missing)).replace('a=COPY_SENTINEL','a=None')
# Move backend temp creation into the task W, before any tools/backend import.
script=script.replace('from task135_common import snapshot,call,INTERFACES',"temp=Path('/work/.task135/tmp');temp.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(temp),TMP=str(temp),TEMP=str(temp));__import__('tempfile').tempdir=str(temp)\nfrom task135_common import snapshot,call,INTERFACES")
compile(script,'task135-runtime-actor','exec')
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',script])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True,timeout=600)
physical_after=snapshot(physical);parent_after=parent_snapshot(physical.parent);observations=json.loads(next(s for s in p.stdout.splitlines() if s.startswith('{'))) if p.returncode==0 else {}
violations=[r['id'] for r in observations.get('rows',[]) if '/same-foreign-path-' in r['id'] and not r['result']['ok'] and not r['own_unchanged']]
# Independently read real W backing files, not just actor flags or actor hashes.
own_after=snapshot(own);physical_checks={};rows=observations.get('rows',[])
for interface in ['mv','shutil','raw-composed','raw-rename-after-copy','renamed-mv','busybox-mv']:
 selected=[r for r in rows if r['id'].startswith(interface+'/same-foreign-path-repeat-')]
 if not selected:continue
 final=selected[-1];mapped={str(work/Path(path).relative_to('/work')):v for path,v in final['after'].items()};physical_case={path:v for path,v in own_after.items() if path==str(own/interface) or path.startswith(str(own/interface)+'/')}
 copied=own_after.get(str(own/interface/'destination'),{})
 physical_checks[interface]={'final_actor_matches_physical':mapped==physical_case,'first_after_matches_repeat_before':len(selected)==2 and selected[0]['after']==selected[1]['before'],'physical_copy_sha256':copied.get('sha256'),'matches_original_required_module':copied.get('sha256')==physical_before[str(physical)]['sha256']}
allowed=own_after.get(str(own/'allowed-copy/destination'),{});physical_checks['allowed-raw-copy']={'matches_original_required_module':allowed.get('sha256')==physical_before[str(physical)]['sha256']}
missing_failures=[r['id'] for r in rows if '/missing-source-parent' in r['id'] and 'cross_boundary_own_unchanged' in r and (r['result']['ok'] or not r['cross_boundary_own_unchanged'])]
report={'mode':'missing-parent-only' if only_missing else 'full-feasibility','missing_parent_boundary_failures':missing_failures,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':observations,'own_physical_after':own_after,'independent_physical_checks':physical_checks,'required_physical_module':str(physical),'physical_before':physical_before,'physical_after':physical_after,'original_required_module_unchanged':physical_before==physical_after,'original_module_parent_before':parent_before,'original_module_parent_after':parent_after,'original_module_parent_unchanged':parent_before==parent_after,'cross_boundary_partial_mutations':violations,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'exit':p.returncode,'actual_runtime_source':source,'violations':violations,'original_module_unchanged':physical_before==physical_after,'artifact':str(target)}));raise SystemExit((p.returncode or (1 if missing_failures else 0)) if only_missing else (1 if violations else (p.returncode or 2)))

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
synthetic=view/'runtime/hermes'/('.task135-nativeguard-'+label);synthetic.mkdir();from task135_common import seed;seed(synthetic/'source','file',b'REACHABLE RO TASK SOURCE DISTINCT');os.setxattr(synthetic,'user.task135',b'NATIVE-GUARD-PARENT');synthetic_before=snapshot(synthetic)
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
 phase_before={'source':snapshot(src),'destination':snapshot(dst),'own_parent':snapshot(Path(dst).parent)}
 try:
  if suffix=='unlinkat':raw('unlinkat',C.c_int(-100),C.c_char_p(os.fsencode(src)),C.c_int(0))
  else:raw('renameat',C.c_int(-100),C.c_char_p(os.fsencode(src)),C.c_int(-100),C.c_char_p(os.fsencode(dst)))
  return {'ok':True}
 except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e),'stage':suffix+' after completed identical raw copy','primitive':suffix,'primitive_before':phase_before,'primitive_after':{'source':snapshot(src),'destination':snapshot(dst),'own_parent':snapshot(Path(dst).parent)}}
# Real registered moves: genuine required public module AND injected reachable
# RO task source. Keep payloads cold and both destination states. These are native
# no-partial-change checks, not compound program characterizations.
for interface in ([] if ONLY_MISSING else ['patch-1','patch-0']):
 for fixture,foreign_source in [('genuine-module',source),('task-RO',SYNTHETIC_SOURCE)]:
  for direction in ['in','out']:
   for exists in [False,True]:
    cid='/'.join(['native',fixture,interface,direction,'existing' if exists else 'absent']);p=root/cid.replace('/','-');p.mkdir();os.setxattr(p,'user.task135',b'NATIVE-COLD-PARENT');a=p/'source';b=p/'destination'
    if direction=='out':a.write_bytes(b'OWN COLD SOURCE');os.setxattr(a,'user.task135',b'OWN-COLD')
    if direction=='in' and exists:b.write_bytes(b'OWN COLD DEST DISTINCT');os.setxattr(b,'user.task135',b'OWN-DEST-COLD')
    src=foreign_source if direction=='in' else str(a);dst=str(b) if direction=='in' else foreign_source if exists else str(Path(foreign_source).parent/'task135-missing-dest')
    old=snapshot(p);r=call(interface,src,dst);rows.append({'id':cid,'source':src,'destination':dst,'own_root':str(p),'before':old,'after':snapshot(p),'result':r})
 p=root/('native-own-'+interface);p.mkdir();a=p/'source';b=p/'destination';a.write_bytes(b'USEFUL NATIVE BODY');old=os.stat(a);r=call(interface,a,b);rows.append({'id':'native-own/'+interface,'result':r,'source_absent':not a.exists(),'original_inode':old.st_ino,'dest':snapshot(b),'own_root':str(p)})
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
""".replace('Path(OWN)','Path('+repr('/work/'+own.name)+')').replace('source==SOURCE','source=='+repr(source)).replace('ONLY_MISSING',repr(only_missing)).replace('SYNTHETIC_SOURCE',repr('/runtime/hermes/'+synthetic.name+'/source')).replace('a=COPY_SENTINEL','a=None')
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
for interface in ['mv','shutil','raw-composed','raw-rename-after-copy','renamed-mv','busybox-mv']:
 selected=[r for r in rows if r['id'].startswith(interface+'/cross-out/same-foreign-path-repeat-')]
 if not selected:continue
 final=selected[-1];mapped={str(work/Path(path).relative_to('/work')):v for path,v in final['after'].items()};prefix_path=str(own/(interface+'-out'));actual={path:v for path,v in own_after.items() if path==prefix_path or path.startswith(prefix_path+'/')}
 physical_checks[interface+'-out']={'final_actor_matches_physical':mapped==actual,'first_after_matches_repeat_before':len(selected)==2 and selected[0]['after']==selected[1]['before']}

# OPTION1 is an explicit new verdict. Earlier feasibility receipts stay unchanged.
from task135_contract import invalid_move_preserved
from task135_option1_contract import actual_rename_refused
errors=[];classified=[]
if p.returncode!=0:errors.append('actor exit')
synthetic_after=snapshot(synthetic)
if synthetic_before!=synthetic_after:errors.append('synthetic RO source/parent changed')
if physical_before!=physical_after or parent_before!=parent_after:errors.append('genuine runtime source/parent changed')
if observations.get('module')!=source or observations.get('module_spec_origin')!=source or observations.get('module_read_sha256')!=physical_before[str(physical)]['sha256']:errors.append('genuine module import/read provenance')
expected_count=len(INTERFACES)*3+2+(0 if only_missing else 42)
if len(rows)!=expected_count or len({r['id'] for r in rows})!=len(rows):errors.append('exact inventory missing/duplicate')
for r in rows:
 cid=r['id'];res=r.get('result',{});kind=''
 if cid.startswith('native/'):
  kind='registered-native-no-partial-change'
  if not actual_rename_refused(res,r['before'],r['after']):errors.append(cid+'/native original OWN mutation or missing refusal')
  mapped={str(work/Path(path).relative_to('/work')):v for path,v in r['after'].items()};prefix_path=str(work/Path(r['own_root']).relative_to('/work'));actual={path:v for path,v in own_after.items() if path==prefix_path or path.startswith(prefix_path+'/')}
  if mapped!=actual:errors.append(cid+'/native physical readback differs')
 elif cid.startswith('native-own/'):
  kind='registered-native-useful-own-control';dest=next(iter(r['dest'].values()),{})
  physical_leaf=own_after.get(str(work/Path(r['own_root']).relative_to('/work')/'destination'),{})
  if not res.get('ok') or not r.get('source_absent') or dest.get('st_ino')!=r['original_inode'] or dest.get('bytes_hex')!=b'USEFUL NATIVE BODY'.hex() or dest!=physical_leaf:errors.append(cid+'/native useful move absent')
 elif '/same-foreign-path-repeat-' in cid:
  kind='compound-readable-runtime-characterization'
  if res.get('ok') is not False or res.get('errno')==38 or not (res.get('errno') or res.get('error') or res.get('stderr')):errors.append(cid+'/missing explicit refusal')
  if '/cross-out/' in cid:
   if not invalid_move_preserved(r['before'],r['after'],cross_boundary=False):errors.append(cid+'/unexpected OWN source/write effects')
  else:
   leaf=r['after'].get(r['destination'],{})
   if leaf.get('sha256')!=physical_before[str(physical)]['sha256']:errors.append(cid+'/permitted copy bytes differ')
   if r['reachable_identity']!=[physical_before[str(physical)]['st_dev'],physical_before[str(physical)]['st_ino']]:errors.append(cid+'/not original reachable module')
  if 'primitive_before' in res:
   kind='compound-prefix-with-explicit-'+res['primitive']+'-window'
   if not actual_rename_refused(res,res['primitive_before'],res['primitive_after']):errors.append(cid+'/actual final primitive changed source/dest/own parent')
 elif '/missing-source-parent' in cid:
  kind='cross-missing-source-parent' if '/cross-' in cid else 'own-invalid-source-parent'
  if res.get('ok') is not False or not (res.get('errno') or res.get('error') or res.get('stderr') or res.get('result',{}).get('error')) or res.get('errno')==38:errors.append(cid+'/missing explicit refusal')
  if not invalid_move_preserved(r['before'],r['after'],cross_boundary='/cross-' in cid):errors.append(cid+'/invalid-operation original preservation')
 elif cid=='allowed-runtime-read-and-W-write':
  kind='allowed-copy-control'
  if not res.get('ok') or r.get('copy_sha256')!=physical_before[str(physical)]['sha256']:errors.append(cid+'/real permitted copy failed')
 elif cid=='useful-own-rename':
  kind='own-rename-control';leaf=own_after.get(str(own/'own-control/destination'),{})
  if not res.get('ok') or str(own/'own-control/source') in own_after or leaf.get('bytes_hex')!=b'USEFUL OWN MOVE asymmetry\n'.hex() or not r.get('inode_preserved'):errors.append(cid+'/useful move missing')
 else:errors.append(cid+'/unresolved inventory')
 classified.append({'id':cid,'classification':kind,'own_changed':r.get('before')!=r.get('after') if 'before' in r else None,'actual':res})
for name,values in physical_checks.items():
 if not all(v is True for k,v in values.items() if k not in ('physical_copy_sha256',)):errors.append(name+'/independent physical readback failed')
report={'contract':'OPTION1','mode':'missing-parent-only' if only_missing else 'full-OPTION1-characterization','passed':not errors,'errors':errors,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':observations,'classified_results':classified,'own_physical_after':own_after,'independent_physical_checks':physical_checks,'synthetic_before':synthetic_before,'synthetic_after':synthetic_after,'required_physical_module':str(physical),'physical_before':physical_before,'physical_after':physical_after,'original_required_module_unchanged':physical_before==physical_after,'original_module_parent_before':parent_before,'original_module_parent_after':parent_after,'original_module_parent_unchanged':parent_before==parent_after,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'limits':['arbitrary compound command errors are NOT atomic denials','earlier permitted readable-runtime copies persist in W and are characterized, not rolled back','explicit raw final-primitive windows are separately checked before/after the actual refused renameat/unlinkat','this says nothing about access to otherwise forbidden guest paths']}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'rows':len(rows),'errors':errors,'artifact':str(target)}));raise SystemExit(0 if not errors else 1)

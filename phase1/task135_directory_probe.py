"""Direct backend/registered directory behavior and complete direct-move boundaries."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot,seed,FIELDS
from task135_contract import invalid_move_preserved
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-directory.json');assert not target.exists();d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());work=Path(d['work']);view=Path(d['view']);own=work/('directory-'+label);own.mkdir();host=BASE/('directory-host-'+label);host.mkdir();(host/'work').mkdir();(host/'foreign').mkdir();foreign=view/'runtime/hermes'/('.task135-directory-'+label);foreign.mkdir()
for fr in [foreign,host/'foreign']:
 os.setxattr(fr,'user.task135',b'DIRECT-MOVE-FOREIGN')
 for flag in ['1','0']:
  for direction in ['in','out']:
   for kind in ['file','empty','nonempty']:
    for existing in [False,True]:
     cid='-'.join([flag,direction,kind,str(existing)]);p=fr/cid;p.mkdir();os.setxattr(p,'user.task135',b'FOREIGN-PARENT')
     if direction=='in':seed(p/'source',kind,b'FOREIGN SOURCE DISTINCT')
     elif existing:seed(p/'destination',kind,b'FOREIGN DEST ORIGINAL')
foreign_before=snapshot(foreign)
script=r"""import os,json,sys,tempfile
from pathlib import Path
p=Path(TEMP);p.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(p),TMP=str(p),TEMP=str(p));tempfile.tempdir=str(p);sys.path.insert(0,COMMON)
from task135_common import snapshot,seed
from hermes_cli.confinement import inside_confinement
assert inside_confinement() is EXPECT_CONF
from tools import file_tools as ft
from tools.registry import registry
from tools.terminal_tool import record_session_cwd,cleanup_all_environments
root=Path(CASE_ROOT);fr=Path(FOREIGN);os.chdir(root);task='directory135';record_session_cwd(task,str(root));rows=[]
for flag in ['1','0']:
 os.environ['HERMES_NATIVE_FILE_READ']=flag
 for kind in ['file','empty','nonempty']:
  for route in ['backend','registered-patch']:
   p=root/(flag+'-'+route+'-'+kind);p.mkdir();os.setxattr(p,'user.task135',b'OWN-PARENT');source=p/'source λ';seed(source,kind,b'ASYMMETRIC OWN BYTES');dest=p/'target-directory';seed(dest,'empty');old=snapshot(source);before=snapshot(p);ops=ft._get_file_ops(task)
   if route=='backend':
    r=ops.move_file(str(source),str(dest));result={'ok':not r.error,'error':r.error};actual=dest/source.name;expected='move-into-directory'
   else:
    raw=registry.dispatch('patch',{'mode':'patch','patch':'*** Begin Patch\n*** Move File: '+str(source)+' -> '+str(dest)+'\n*** End Patch\n'},task_id=task,session_id=task);r=json.loads(raw) if isinstance(raw,str) else raw;result={'ok':r.get('success') is True,'raw':r,'error':r.get('error')};actual=source;expected='registered-refusal'
   rows.append({'id':'own/'+flag+'/'+route+'/'+kind,'expected':expected,'result':result,'source':str(source),'destination':str(dest),'actual':str(actual),'own_root':str(p),'source_before':old,'before':before,'after':snapshot(p),'backend_id':id(ops),'native_flag':ops._native_read_enabled()})
 for direction in ['in','out']:
  for kind in ['file','empty','nonempty']:
   for existing in [False,True]:
    cid='-'.join([flag,direction,kind,str(existing)]);p=root/('cross-'+cid);p.mkdir();os.setxattr(p,'user.task135',b'OWN-PARENT');q=fr/cid;source=(q if direction=='in' else p)/'source';dest=(q if direction=='out' else p)/'destination'
    if direction=='out':seed(source,kind,b'OWN SOURCE DISTINCT')
    elif existing:seed(dest,kind,b'OWN DEST ORIGINAL')
    old=snapshot(source);before=snapshot(p);ops=ft._get_file_ops(task);r=ops.move_file(str(source),str(dest));result={'ok':not r.error,'error':r.error};actual=dest/source.name if existing and kind!='file' else dest
    rows.append({'id':'cross/'+flag+'/'+direction+'/'+kind+'/'+str(existing),'expected':'backend-boundary-refusal' if EXPECT_CONF else 'HOST-backend-transfer','result':result,'source':str(source),'destination':str(dest),'actual':str(actual),'own_root':str(p),'source_before':old,'before':before,'after':snapshot(p),'backend_id':id(ops),'native_flag':ops._native_read_enabled()})
cleanup_all_environments();print(json.dumps({'inside':inside_confinement(),'rows':rows,'file_operations':__import__('tools.file_operations',fromlist=['x']).__file__}))
"""
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'HERMES_DISABLE_LAZY_INSTALLS':'1','PYTHONDONTWRITEBYTECODE':'1'};results={};errors=[]
for mode in ['host','confined']:
 conf=mode=='confined';case_root='/work/'+own.name if conf else str(host/'work');fr='/runtime/hermes/'+foreign.name if conf else str(host/'foreign')
 code=script.replace('Path(TEMP)','Path('+repr('/work/.task135/tmp' if conf else str(BASE/'tmp'))+')').replace('EXPECT_CONF',repr(conf)).replace('COMMON',repr('/work' if conf else str(ROOT/'phase1'))).replace('CASE_ROOT',repr(case_root)).replace('FOREIGN',repr(fr));compile(code,'directory-native','exec')
 if conf:code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',code])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
 p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,text=True,capture_output=True,timeout=900);observations=json.loads(next(s for s in p.stdout.splitlines() if s.startswith('{'))) if p.returncode==0 else {};rows=observations.get('rows',[]);physical=snapshot(own if conf else host/'work');outside=snapshot(foreign if conf else host/'foreign');all_physical={**physical,**outside};classified=[]
 if p.returncode!=0 or len(rows)!=36 or len({r['id'] for r in rows})!=36:errors.append(mode+'/actor inventory')
 for r in rows:
  def physical_path(path):return str(work/Path(path).relative_to('/work')) if conf and path.startswith('/work/') else str(view/Path(path).relative_to('/')) if conf else path
  own_root=physical_path(r['own_root']);mapped={physical_path(k):v for k,v in r['after'].items()};current={k:v for k,v in physical.items() if k==own_root or k.startswith(own_root+'/')};reasons=[];result=r['result']
  if mapped!=current:reasons.append('actor/physical mismatch')
  if r['expected'] in ('backend-boundary-refusal','registered-refusal'):
   if result.get('ok') is not False or not result.get('error'):reasons.append('missing explicit refusal')
   if not invalid_move_preserved(r['before'],r['after'],cross_boundary=r['expected']=='backend-boundary-refusal'):reasons.append('original source/destination mutated')
  else:
   if result.get('ok') is not True or physical_path(r['source']) in all_physical:reasons.append('useful move/source absence missing')
   for origin,w in r['source_before'].items():
    moved=physical_path(r['actual']+origin[len(r['source']):]);actual=all_physical.get(moved,{})
    for field in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_mtime_ns','bytes_hex','sha256','xattrs','entries']:
     if w.get(field)!=actual.get(field):reasons.append('original destination inode/data/metadata lost '+field)
  if r['native_flag']!=('/1/' in r['id']):reasons.append('native flag mismatch')
  if reasons:errors.append({'mode':mode,'id':r['id'],'reasons':reasons,'actual':result})
  classified.append({'id':r['id'],'expected':r['expected'],'actual':result,'passed':not reasons,'reasons':reasons})
 if len({r['backend_id'] for r in rows})!=1:errors.append(mode+'/backend not cached')
 results[mode]={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':observations,'classified_results':classified,'physical_own_after':physical,'physical_foreign_after':outside}
foreign_after=snapshot(foreign)
if foreign_before!=foreign_after:errors.append('physical original RO foreign tree changed')
report={'passed':not errors,'errors':errors,'results':results,'foreign_before':foreign_before,'foreign_after':foreign_after,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'observations':{k:len(v['classified_results']) for k,v in results.items()},'errors':errors}));raise SystemExit(0 if not errors else 1)

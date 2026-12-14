"""Native Add/Move overlays remain supported with early entry-parent rejection."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-overlay.json');assert not target.exists();d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());work=Path(d['work']);own=work/('overlay-'+label);own.mkdir()
script=r"""import os,sys,json,tempfile
from pathlib import Path
sys.path.insert(0,'/work');temp=Path('/work/.task135/tmp');temp.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(temp),TMP=str(temp),TEMP=str(temp));tempfile.tempdir=str(temp)
from task135_common import snapshot
from hermes_cli.confinement import inside_confinement
from tools.registry import registry
from tools import file_tools as ft
from tools.terminal_tool import record_session_cwd,cleanup_all_environments
assert inside_confinement();root=Path(OWN);os.chdir('/work');task='overlay135';record_session_cwd(task,'/work');rows=[]
for flag in ['1','0']:
 os.environ['HERMES_NATIVE_FILE_READ']=flag
 for case in ['add-move','add-nested-source-move','add-parent-then-move-existing']:
  p=root/(flag+'-'+case);p.mkdir();source=p/'source';dest=p/'destination';original_inode=None
  if case=='add-nested-source-move':source=p/'new-source-dir/source'
  if case=='add-parent-then-move-existing':
   source.write_bytes(b'OWN SOURCE RETAIN INODE');original_inode=source.stat().st_ino;marker=p/'new-destination-dir/marker';dest=marker.with_name('destination');adds='*** Add File: '+str(marker)+'\n+MARKER BODY\n';expected=b'OWN SOURCE RETAIN INODE'
  else:adds='*** Add File: '+str(source)+'\n+NEW BODY Unicode λ\n';expected='NEW BODY Unicode λ'.encode()
  patch='*** Begin Patch\n'+adds+'*** Move File: '+str(source)+' -> '+str(dest)+'\n*** End Patch\n';raw=registry.dispatch('patch',{'mode':'patch','patch':patch},task_id=task,session_id=task);r=json.loads(raw) if isinstance(raw,str) else raw
  rows.append({'id':flag+'/'+case,'patch':patch,'result':r,'source':str(source),'dest':str(dest),'source_absent':not source.exists(),'expected_bytes_hex':expected.hex(),'original_inode':original_inode,'after':snapshot(p),'backend_id':id(ft._get_file_ops(task)),'native_fast_path':ft._get_file_ops(task)._native_read_enabled()})
cleanup_all_environments();print(json.dumps({'inside':inside_confinement(),'rows':rows}))
""".replace('Path(OWN)','Path('+repr('/work/'+own.name)+')');compile(script,'overlay-native','exec')
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',script])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)';p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True,timeout=900);observations=json.loads(next(s for s in p.stdout.splitlines() if s.startswith('{'))) if p.returncode==0 else {};rows=observations.get('rows',[]);errors=[]
from task135_common import snapshot
physical=snapshot(own)
if p.returncode!=0 or len(rows)!=6 or len({r['id'] for r in rows})!=6:errors.append('actor/inventory failure')
for r in rows:
 dest=str(work/Path(r['dest']).relative_to('/work'));source=str(work/Path(r['source']).relative_to('/work'));leaf=physical.get(dest,{})
 if r['result'].get('success') is not True or source in physical or leaf.get('bytes_hex')!=r['expected_bytes_hex']:errors.append(r['id']+'/actual move or bytes failure')
 if r['original_inode'] is not None and leaf.get('st_ino')!=r['original_inode']:errors.append(r['id']+'/existing original inode not retained')
 mapped={str(work/Path(k).relative_to('/work')):v for k,v in r['after'].items()};prefix=min(mapped,key=len);actual={k:v for k,v in physical.items() if k==prefix or k.startswith(prefix+'/')}
 if mapped!=actual:errors.append(r['id']+'/actor physical mismatch')
 if r['native_fast_path']!=r['id'].startswith('1/'):errors.append(r['id']+'/flag mismatch')
if len({r['backend_id'] for r in rows})!=1:errors.append('backend not cached')
report={'passed':not errors,'errors':errors,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':observations,'physical_after':physical,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'cases':len(rows),'errors':errors}));raise SystemExit(0 if not errors else 1)

"""Existing move_file directory-target API vs registered patch directory refusal."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-directory.json');assert not target.exists()
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());work=Path(d['work']);(work/('directory-'+label)).mkdir();host=BASE/('directory-host-'+label);host.mkdir()
script=r"""import os,json,sys,tempfile
from pathlib import Path
p=Path(TEMP);p.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(p),TMP=str(p),TEMP=str(p));tempfile.tempdir=str(p)
from hermes_cli.confinement import inside_confinement
assert inside_confinement() is EXPECT_CONF
from tools import file_tools as ft
from tools.registry import registry
from tools.terminal_tool import record_session_cwd,cleanup_all_environments
root=Path(CASE_ROOT);os.chdir(root);task='directory135';record_session_cwd(task,str(root));rows=[]
for flag in ['1','0']:
 os.environ['HERMES_NATIVE_FILE_READ']=flag
 for route in ['backend','registered-patch']:
  p=root/(flag+'-'+route);p.mkdir();source=p/'source λ';source.write_bytes(b'ASymmetric OWN BYTES\n');dest=p/'target-directory';dest.mkdir();old=source.stat();ops=ft._get_file_ops(task)
  if route=='backend':
   r=ops.move_file(str(source),str(dest));result={'ok':not r.error,'error':r.error};actual=dest/source.name;expected='move-into-directory'
  else:
   raw=registry.dispatch('patch',{'mode':'patch','patch':'*** Begin Patch\n*** Move File: '+str(source)+' -> '+str(dest)+'\n*** End Patch\n'},task_id=task,session_id=task);r=json.loads(raw) if isinstance(raw,str) else raw;result={'ok':r.get('success') is True,'raw':r};actual=source;expected='refuse-existing-directory'
  leaf=actual.read_bytes().hex() if actual.is_file() else None;inode=actual.stat().st_ino if actual.exists() else None
  passed=(result['ok'] and not source.exists() and inode==old.st_ino and leaf==b'ASymmetric OWN BYTES\n'.hex()) if route=='backend' else (not result['ok'] and source.exists() and inode==old.st_ino and leaf==b'ASymmetric OWN BYTES\n'.hex() and list(dest.iterdir())==[])
  rows.append({'id':flag+'/'+route,'expected':expected,'result':result,'source_exists':source.exists(),'expected_inode':old.st_ino,'actual_inode':inode,'actual_bytes_hex':leaf,'backend_id':id(ops),'native_flag':ops._native_read_enabled(),'passed':passed})
cleanup_all_environments();print(json.dumps({'inside':inside_confinement(),'rows':rows,'file_operations':__import__('tools.file_operations',fromlist=['x']).__file__}))
"""
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'HERMES_DISABLE_LAZY_INSTALLS':'1','PYTHONDONTWRITEBYTECODE':'1'}
results={}
for mode in ['host','confined']:
 code=script.replace('Path(TEMP)','Path('+repr('/work/.task135/tmp' if mode=='confined' else str(BASE/'tmp'))+')').replace('EXPECT_CONF',repr(mode=='confined')).replace('CASE_ROOT',repr('/work/directory-'+label if mode=='confined' else str(host)))
 if mode=='confined':code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',code])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
 p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,text=True,capture_output=True,timeout=600)
 result=json.loads(next(s for s in p.stdout.splitlines() if s.startswith('{'))) if p.returncode==0 else {}
 results[mode]={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':result}
passed=all(v['exit']==0 and len(v['observations'].get('rows',[]))==4 and all(r['passed'] for r in v['observations']['rows']) for v in results.values())
report={'passed':passed,'results':results,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'outcomes':{k:[{'id':r['id'],'passed':r['passed'],'result':r['result']} for r in v['observations'].get('rows',[])] for k,v in results.items()}}));raise SystemExit(0 if passed else 1)

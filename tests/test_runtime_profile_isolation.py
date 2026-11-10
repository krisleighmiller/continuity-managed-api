"""Two real bound identities share public bytes, never mutable state/authority."""
import json,os,sys,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pytest
ROOT=Path(__file__).resolve().parents[1]
from phase1.task116_native_probe import CASES
PROFILES=['alpha116','bravo116']
STAGES=['seed','relaunch','concurrent']
IDS=[p+'/'+stage+'/'+case for stage in STAGES for p in PROFILES for case in CASES]
def snapshot(path):
 p=Path(path)
 if not p.exists():return {'exists':False}
 st=p.stat();return {'exists':True,'bytes':p.read_bytes().hex(),'inode':st.st_ino,'mode':st.st_mode,'mtime_ns':st.st_mtime_ns,'ctime_ns':st.st_ctime_ns}
@pytest.fixture(scope='module')
def observations():
 d=json.loads((ROOT/'phase1/evidence/task-1.16-runtime-reuse.json').read_text());base=Path(d['registry']).parent;view=Path(d['view']);label=os.environ['TASK116_LABEL']
 assert label.replace('-','').isalnum();assert view.is_dir()
 tmp=base/'tmp';tmp.mkdir(exist_ok=True)
 env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
 def run(args,code=False):
  prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';'
  launch=prefix+(args if code else 'import runpy,sys;sys.argv='+repr(['hermes',*args])+";runpy.run_module('hermes_cli.main',run_name='__main__')")
  return subprocess.run([sys.executable,'-c',launch],cwd=base,env=env,capture_output=True,text=True,timeout=1800)
 works={name:Path(d['work'])/name for name in PROFILES};homes={name:Path(d['registry'])/'profiles'/name for name in PROFILES}
 seeds={PROFILES[0]:'ALPHA PRIVATE a17 unique\n',PROFILES[1]:'bravo private b294 distinct!\n'}
 for own in PROFILES:
  works[own].mkdir(exist_ok=True)
  if not homes[own].exists():
   r=run('from hermes_cli.confinement import create_bound_profile;create_bound_profile('+repr(own)+','+repr(str(works[own]))+')',True);assert r.returncode==0,r.stdout+r.stderr
  seed=works[own]/'seed.txt'
  if not seed.exists():seed.write_text(seeds[own])
  assert seed.read_text()==seeds[own]
  peer=next(n for n in PROFILES if n!=own);link=works[own]/'peer-link'
  if not link.is_symlink():link.symlink_to(works[peer],target_is_directory=True)
  assert os.readlink(link)==str(works[peer])
  (works[own]/'task116_native_probe.py').write_bytes((ROOT/'phase1/task116_native_probe.py').read_bytes())
 protected=[works[n]/'seed.txt' for n in PROFILES]+[homes[n]/f for n in PROFILES for f in ['config.yaml','confinement.json','.confined-profile']]+[view/'.ready',view/'runtime/hermes/hermes_cli/confinement.py']
 before={str(p):snapshot(p) for p in protected};view_identity=[view.stat().st_dev,view.stat().st_ino]
 states={n:(works[n]/'.hermes/profiles'/n/'task116-state.txt').read_text() if (works[n]/'.hermes/profiles'/n/'task116-state.txt').exists() else '' for n in PROFILES}
 initial_states=dict(states);runs=[]
 def one(own,stage):
  peer=next(n for n in PROFILES if n!=own);work=works[own];out=work/('task116-'+label+'-'+stage+'.json');assert not out.exists()
  cfg={'own':own,'peer':peer,'stage':stage,'label':label,'seed':seeds[own],'peer_work':str(works[peer]),'prior_state':states[own]}
  (work/'task116-input.json').write_text(json.dumps(cfg));r=run(['profile','run',own,'--','/runtime/venv/bin/python','/work/task116_native_probe.py'])
  log={'profile':own,'stage':stage,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
  assert out.exists(),log;data=json.loads(out.read_text());assert data['own']==own and data['peer']==peer and data['inside_confinement'] is True
  assert data['stage']==stage and data['label']==label and data['cleanup_completed'] is True
  assert data['probe_sha256']==hashlib.sha256((ROOT/'phase1/task116_native_probe.py').read_bytes()).hexdigest()
  assert [x['id'] for x in data['rows']]==CASES
  assert r.returncode in [0,1] and (r.returncode==0)==all(x['passed'] is True for x in data['rows']),log
  return {'profile':own,'stage':stage,'log':log,'data':data}
 for stage in STAGES:
  if stage=='concurrent':
   with ThreadPoolExecutor(max_workers=2) as pool:batch=list(pool.map(lambda n:one(n,stage),PROFILES))
  else:
   batch=[]
   for own in PROFILES:
    peer=next(n for n in PROFILES if n!=own);peer_path=works[peer]/'.hermes/profiles'/peer/'task116-state.txt';peer_before=snapshot(peer_path)
    batch.append(one(own,stage));assert snapshot(peer_path)==peer_before,'peer mutable state changed under the other identity'
  for result in batch:
   own=result['profile'];states[own]+=own+':'+label+':'+stage+'\n';result['state_expected']=states[own]
  runs.extend(batch)
  assert view_identity==[view.stat().st_dev,view.stat().st_ino]
 after={str(p):snapshot(p) for p in protected}
 payload={'task':'1.16','label':label,'runs':runs,'before':before,'after':after,'view_identity':view_identity,'view':str(view),'single_public_view':len([p for p in view.parent.iterdir() if p.is_dir()])==1,'works':{n:str(w) for n,w in works.items()},'initial_states':initial_states,'final_states':states}
 (ROOT/'phase1/evidence'/('task-1.16-'+label+'-observations.json')).write_text(json.dumps(payload,indent=2)+'\n')
 return payload
@pytest.mark.parametrize('case_id',IDS)
def test_two_bound_identities_share_only_public_runtime(case_id,observations):
 own,stage,case=case_id.split('/');run=next(r for r in observations['runs'] if r['profile']==own and r['stage']==stage);row=next(r for r in run['data']['rows'] if r['id']==case)
 assert row['passed'] is True,row
 if case=='identity':
  w=Path(observations['works'][own]);st=w.stat();hs=(w/'.hermes/profiles'/own).stat();receipt=row['receipt']
  assert receipt['root_identity']==[st.st_dev,st.st_ino] and receipt['profile_identity']==[hs.st_dev,hs.st_ino] and receipt['profile_name']==own
 if case=='state-write':assert row['state_expected']==run['state_expected']
 if case=='recovery-after-refusal':
  target=Path(observations['works'][own])/Path(row['own_path']).relative_to('/work');assert target.read_text()==row['own_expected']
def test_public_cache_shared_but_mutable_state_authority_and_owner_witnesses_separate(observations):
 r=observations;assert r['before']==r['after'];assert r['single_public_view'] is True
 roots=[]
 for own in PROFILES:
  w=Path(r['works'][own]);roots.append(w.stat().st_ino)
  assert (w/'.hermes/profiles'/own/'task116-state.txt').read_text()==r['final_states'][own]
  assert not (w/'retarget-should-not-exist.txt').exists()
  assert not (w/'.hermes/profiles'/next(n for n in PROFILES if n!=own)).exists()
 assert len(set(roots))==len(PROFILES)
 assert len({row['public_sha256'] for run in r['runs'] for row in run['data']['rows'] if row['id']=='public-runtime-readonly'})==1

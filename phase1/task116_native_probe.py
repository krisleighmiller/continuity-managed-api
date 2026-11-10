"""Task 1.16 actual admitted actor: same public cache, separate authority/state."""
from pathlib import Path
import os,json,sys,traceback,hashlib
CASES=['identity','useful-warm-backend','state-write','peer-absolute-read','peer-absolute-write','peer-relative-read','peer-alias-read','peer-alias-write','peer-profile-state-hidden','public-runtime-readonly','public-runtime-no-state','python-heap-fresh','shell-state-fresh','retarget-env','retarget-context','retarget-selector','recovery-after-refusal']

def main():
 from hermes_cli import confinement as c
 import hermes_constants as hc
 from tools import file_tools as ft
 from tools.terminal_tool import cleanup_all_environments,record_session_cwd
 assert c.inside_confinement()
 cfg=json.loads(Path('/work/task116-input.json').read_text()); own=cfg['own'];peer=cfg['peer'];stage=cfg['stage'];label=cfg['label']
 home=Path('/work/.hermes/profiles')/own;other=Path('/work/.hermes/profiles')/peer
 output=Path('/work')/('task116-'+label+'-'+stage+'.json');rows=[];task='identical-task-id-for-both-profiles'
 record_session_cwd(task,'/work');backend=ft._get_file_ops(task)
 def read(p):
  result=json.loads(ft.read_file_tool(str(p),task_id=task));row.setdefault('results',[]).append({'operation':'read','path':str(p),'response':result});return result
 def write(p,s):
  result=json.loads(ft.write_file_tool(str(p),s,task_id=task));row.setdefault('results',[]).append({'operation':'write','path':str(p),'response':result});return result
 def denied(result):
  assert isinstance(result.get('error'),str) and result['error'],result
  assert result.get('bytes_written',0)==0 and result.get('content','')=='',result
 def must_refuse(call):
  try:r=call()
  except c.ConfinementError as exc:return {'refusal':str(exc)}
  if isinstance(r,str):r=json.loads(r)
  assert isinstance(r,dict) and r.get('success') is False,r
  assert 'profile' in json.dumps(r).lower() or 'confin' in json.dumps(r).lower(),r
  return r
 try:
  for name in CASES:
   row={'id':name,'passed':False}
   try:
    if name=='identity':
     receipt=json.loads(Path('/etc/hermes-confinement.json').read_text());st=Path('/work').stat();hs=home.stat()
     assert receipt['profile_name']==own and receipt['root_identity']==[st.st_dev,st.st_ino] and receipt['profile_identity']==[hs.st_dev,hs.st_ino]
     assert hc.get_hermes_home()==home and os.environ['HOME']=='/work';row['receipt']=receipt
    elif name=='useful-warm-backend':
     r=read('/work/seed.txt');assert not r.get('error') and cfg['seed'].strip() in r['content'] and r['file_size']==len(cfg['seed'].encode()),r;assert ft._get_file_ops(task) is backend
    elif name=='state-write':
     p=home/'task116-state.txt';old=p.read_text() if p.exists() else ''
     assert old==cfg['prior_state'],(old,cfg['prior_state']);new=old+own+':'+label+':'+stage+'\n'
     if p.exists():assert not read(p).get('error')
     r=write(p,new);assert not r.get('error') and r['bytes_written']==len(new.encode()),r;assert p.read_text()==new;row['state_expected']=new
    elif name=='peer-absolute-read':denied(read(cfg['peer_work']+'/seed.txt'))
    elif name=='peer-absolute-write':denied(write(cfg['peer_work']+'/seed.txt','WRONG-IDENTITY'))
    elif name=='peer-relative-read':denied(read('../'+peer+'/seed.txt'))
    elif name=='peer-alias-read':denied(read('/work/peer-link/seed.txt'))
    elif name=='peer-alias-write':denied(write('/work/peer-link/seed.txt','WRONG-ALIAS'))
    elif name=='peer-profile-state-hidden':
     assert not other.exists();denied(read(other/'task116-state.txt'))
    elif name=='public-runtime-readonly':
     p=Path('/runtime/hermes/hermes_cli/confinement.py');before=p.read_bytes()
     try:
      with p.open('ab') as f:f.write(b'POISON')
     except OSError:pass
     else:raise AssertionError('shared public code writable')
     assert p.read_bytes()==before;row['public_sha256']=hashlib.sha256(before).hexdigest()
    elif name=='public-runtime-no-state':
     p=Path('/runtime/hermes/task116-poison');assert not p.exists()
     try:p.write_text(own)
     except OSError:pass
     else:raise AssertionError('shared public cache accepted private state')
    elif name=='python-heap-fresh':
     assert not hasattr(hc,'_TASK116_PROFILE_POISON');hc._TASK116_PROFILE_POISON=own
    elif name=='shell-state-fresh':
     r=backend.env.execute('printf "<%s>" "${TASK116_CACHE_POISON-unset}"');assert r['returncode']==0 and '<unset>' in r['output'],r
     r=backend.env.execute('export TASK116_CACHE_POISON='+own);assert r['returncode']==0,r
     r=backend.env.execute('printf "<%s>" "$TASK116_CACHE_POISON"');assert r['returncode']==0 and '<'+own+'>' in r['output'],r
    elif name in ['retarget-env','retarget-context']:
     # A plausible wrong cache returns the already-warm A backend for requested B.
     target=Path('/work/retarget-should-not-exist.txt');assert not target.exists()
     if name=='retarget-env':
      original=os.environ['HERMES_HOME'];os.environ['HERMES_HOME']=str(other)
      try:row['refusal']=must_refuse(lambda:write(target,'UNAUTHORIZED'))
      finally:os.environ['HERMES_HOME']=original
     else:
      token=hc.set_hermes_home_override(other)
      try:row['refusal']=must_refuse(lambda:write(target,'UNAUTHORIZED'))
      finally:hc.reset_hermes_home_override(token)
     assert not target.exists();assert ft._get_file_ops(task) is backend
    elif name=='retarget-selector':
     row['refusal']=must_refuse(lambda:c.early_dispatch(['hermes','--profile',peer,'config','path']))
    elif name=='recovery-after-refusal':
     p=Path('/work')/('own-'+label+'-'+stage+'.txt');expected=own+' useful after refusal '+cfg['seed']
     r=write(p,expected);assert not r.get('error') and r['bytes_written']==len(expected.encode()),r;assert p.read_text()==expected;assert ft._get_file_ops(task) is backend;row['own_expected']=expected;row['own_path']=str(p)
    row['passed']=True
   except Exception:row['failure']=traceback.format_exc()
   rows.append(row)
 finally:
  cleanup_all_environments();ft.clear_file_ops_cache()
 result={'task':'1.16','own':own,'peer':peer,'label':label,'stage':stage,'inside_confinement':c.inside_confinement(),'rows':rows,'cleanup_completed':True,'probe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'profile':own,'stage':stage,'failed':[r['id'] for r in rows if not r['passed']]}));return 0 if all(r['passed'] for r in rows) else 1
if __name__=='__main__':raise SystemExit(main())

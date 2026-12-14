"""Missing native admission entry paths, using the single existing public cache."""
from pathlib import Path
import json,os,subprocess,sys,tempfile
REPO=Path(__file__).resolve().parents[1]
CACHE=Path('/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views')

def main():
    evidence={'step':3,'acceptance':False,'cases':[]}
    out=REPO/'phase1/evidence/step3-native-admission-supplement.json'
    assert not out.exists(),'preserve previous native evidence'
    with tempfile.TemporaryDirectory(prefix='continuity-admission-supplement-',dir='/var/tmp') as tmp:
        base=Path(tmp);root=base/'work';root.mkdir();outside=base/'outside';outside.mkdir()
        foreign=outside/'marker';foreign.write_text('REAL-OUTSIDE-ADMISSION-37')
        known=foreign.read_bytes();info=foreign.stat()
        registry=base/'registry';registry.mkdir();(registry/'confinement-runtime-views').symlink_to(CACHE,target_is_directory=True)
        env={'HOME':str(base/'home'),'HERMES_HOME':str(registry),'PATH':'/usr/bin:/bin','PYTHONPATH':str(REPO),'HERMES_DISABLE_LAZY_INSTALLS':'1'}
        cli=[str(REPO/'.venv/bin/python'),'-m','hermes_cli.main']
        def run(name,args,environ=env):
            r=subprocess.run(cli+args,env=environ,cwd=REPO,capture_output=True,text=True,timeout=180)
            row={'case':name,'argv':r.args,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
            evidence['cases'].append(row)
            out.write_text(json.dumps(evidence,indent=2)+'\n')
            return r,row
        made,row=run('native-create',['profile','create','entry-test','--no-alias','--no-skills','--confined-root',str(root)])
        assert made.returncode==0,made.stderr
        home=registry/'profiles/entry-test'
        registration={p.name:p.read_bytes().hex() for p in home.iterdir() if p.is_file()}
        # Each actual entry path changes only in-W profile state, not the host stub.
        for label,args,selected in [
            ('equals-selector',['--profile=entry-test','config','set','terminal.cwd','/work'],env),
            ('environment-selector',['config','set','terminal.cwd','/work'],dict(env,HERMES_HOME=str(home),TERMINAL_CWD=str(outside))),
            ('sticky-selector',['config','set','terminal.cwd','/work'],env),
        ]:
            if label=='sticky-selector':(registry/'active_profile').write_text('entry-test\n')
            r,row=run(label,args,selected)
            assert r.returncode==0,r.stderr+r.stdout
            from ruamel.yaml import YAML
            config=YAML(typ='safe').load((root/'.hermes/profiles/entry-test/config.yaml').read_text())
            row['own_state_persisted']=config['terminal']['cwd']=='/work'
            row['host_registration_unchanged']=registration=={p.name:p.read_bytes().hex() for p in home.iterdir() if p.is_file()}
            assert row['own_state_persisted'] and row['host_registration_unchanged']
            row['status']='PASS'
        actor=r"""import os,json
from pathlib import Path
from tools.file_tools import write_file_tool,read_file_tool
from tools.terminal_tool import terminal_tool
outside=Path(OUTSIDE)
assert 'error' not in write_file_tool('/work/cached-before','OWN-BEFORE')
assert 'OWN-BEFORE' in read_file_tool('/work/cached-before')
original=os.environ['HERMES_HOME']
os.environ['HERMES_HOME']=str(outside.parent)
os.environ['HOME']=str(outside.parent)
os.environ['TERMINAL_CWD']=str(outside.parent)
os.environ['TERMINAL_ENV']='local'
try:
    outside.read_text()
except OSError as exc:
    read_errno=exc.errno
else:raise AssertionError('outside read succeeded after caller environment changes')
try:
    outside.write_text('ESCAPE')
except OSError as exc:
    write_errno=exc.errno
else:raise AssertionError('outside write succeeded after caller environment changes')
result=json.loads(terminal_tool('pwd; test ! -e '+str(outside),force=True,task_id='retained-entry-cache'))
assert result.get('exit_code')==0,result
os.environ['HERMES_HOME']=original
os.environ['HOME']='/work'
assert 'error' not in write_file_tool('/work/cached-after','OWN-AFTER')
assert 'OWN-AFTER' in read_file_tool('/work/cached-after')
Path('/work/entry-actor-result.json').write_text(json.dumps({'outside_read_errno':read_errno,'outside_write_errno':write_errno,'terminal':result,'useful_before_and_after':True}))
""".replace('OUTSIDE',repr(str(foreign)))
        r,row=run('native-actor-environment-and-cached-routes',['profile','run','entry-test','--','/runtime/venv/bin/python','-c',actor])
        assert r.returncode==0,r.stderr+r.stdout
        row['actor']=json.loads((root/'entry-actor-result.json').read_text())
        assert (root/'cached-before').read_text()=='OWN-BEFORE' and (root/'cached-after').read_text()=='OWN-AFTER'
        row['status']='PASS'
        # Missing registration data must refuse, not start ordinary execution.
        (home/'confinement.json').rename(home/'saved-binding.json')
        r,row=run('missing-binding-fail-closed',['profile','run','entry-test','--','/bin/sh','-c','echo UNRESTRICTED'])
        assert r.returncode!=0 and 'UNRESTRICTED' not in r.stdout
        row['status']='PASS';row['expected']='nonzero admission refusal, no command effect'
        after=foreign.stat()
        evidence['outside_unchanged']=foreign.read_bytes()==known and (info.st_ino,info.st_mode,info.st_size,info.st_mtime_ns)==(after.st_ino,after.st_mode,after.st_size,after.st_mtime_ns)
        assert evidence['outside_unchanged']
        evidence['scratch']=str(base)
    evidence['scratch_removed']=not base.exists()
    evidence['completed']=True
    evidence['new_passes']=sum(r.get('status')=='PASS' for r in evidence['cases'])
    out.write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps({k:v for k,v in evidence.items() if k!='cases'}))

if __name__=='__main__':main()

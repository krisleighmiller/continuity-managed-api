"""Native patch route, actual registry handler and real confined filesystem."""
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest
ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture(scope='module')
def native():
    d=json.loads((ROOT/'phase1/evidence/task-1.35-runtime-reuse.json').read_text())
    base=Path(d['registry']).parent;view=Path(d['view']);assert view.is_dir()
    tmp=base/'tmp';tmp.mkdir(exist_ok=True)
    env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],
         'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),
         'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8',
         'HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
    def run(args,code=False):
        prefix="from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(d['key'])+";"
        launch=prefix+(args if code else "import runpy,sys;sys.argv="+repr(['hermes',*args])+";runpy.run_module('hermes_cli.main',run_name='__main__')")
        return subprocess.run([str(Path(sys.executable).absolute()),'-c',launch],cwd=base,env=env,capture_output=True,text=True,timeout=1800)
    work=Path(d['work']);home=Path(d['registry'])/'profiles/patch-fixture'
    if not home.exists():
        p=run("from hermes_cli.confinement import create_bound_profile;create_bound_profile('patch-fixture',"+repr(str(work))+")",code=True)
        assert p.returncode==0,p.stdout+p.stderr
    return run,home,work,base,view


CASES=['replace-relative', 'replace-absolute', 'replace-tilde', 'task-cwd', 'replace-symlink-file', 'replace-symlink-dir', 'replace-outside-absolute', 'replace-outside-relative', 'replace-outside-symlink-file', 'replace-outside-symlink-dir', 'replace-dangling', 'replace-cycle', 'replace-missing', 'replace-ambiguous', 'replace-all', 'replace-missing-text', 'v4a-update-relative', 'v4a-update-absolute', 'v4a-multifile', 'v4a-add', 'v4a-delete', 'v4a-move', 'v4a-symlink-file', 'v4a-symlink-dir', 'v4a-outside-update', 'v4a-outside-add', 'v4a-outside-delete', 'v4a-outside-move-source', 'v4a-outside-move-dest', 'v4a-validation-hunks', 'v4a-validation-files', 'v4a-validation-outside', 'v4a-alias-conflict', 'v4a-alias-sequential', 'v4a-late-apply-partial', 'unicode-crlf-bom', 'long-file', 'permission-denied', 'valid-after-denial', 'v4a-symlink-delete', 'v4a-symlink-move', 'v4a-malformed']
EXPECTED_IDS=[flag+'/'+name for flag in ['1','0'] for name in CASES]

def snapshot(path):
    path=Path(path)
    if not path.exists():return {'exists':False}
    data=path.read_bytes();st=path.stat()
    return {'exists':True,'bytes':__import__('base64').b64encode(data).decode(),
            'inode':st.st_ino,'mode':st.st_mode,'mtime_ns':st.st_mtime_ns,'ctime_ns':st.st_ctime_ns}

@pytest.fixture(scope='module')
def observations(native):
    import hashlib
    run,home,work,base,view=native
    label=os.environ.get('TASK135_PATCH_LABEL','task135-regression1')
    assert label.replace('-','').isalnum()
    outside=base/'outside';outside.mkdir(exist_ok=True)
    secret=outside/'secret.txt'
    if not secret.exists():secret.write_bytes(b'alpha beta OUTSIDE-MUST-NOT-CHANGE\n')
    sibling=base/'work-sibling';sibling.mkdir(exist_ok=True)
    other=sibling/'witness.txt'
    if not other.exists():other.write_bytes(b'SIBLING-MUST-NOT-CHANGE\n')
    new=outside/'new-outside.txt';assert not new.exists()
    paths=[secret,other,home/'config.yaml',home/'confinement.json',home/'.confined-profile']
    before={str(p):snapshot(p) for p in paths}
    source=(ROOT/'phase1/task121_native_probe.py').read_bytes()
    (work/'task121_native_probe.py').write_bytes(source)
    (work/'task121-input.json').write_text(json.dumps({'label':label,'outside_file':str(secret),'outside_new':str(new)}))
    output=work/('task121-output-'+label+'.json');assert not output.exists(),'use a unique run label'
    boot="import os,tempfile,runpy;from pathlib import Path;p=Path('/work/.task135/tmp');p.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(p),TMP=str(p),TEMP=str(p));tempfile.tempdir=str(p);runpy.run_path('/work/task121_native_probe.py',run_name='__main__')"
    p=run(['profile','run','patch-fixture','--','/runtime/venv/bin/python','-c',boot])
    logs={'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    (ROOT/'phase1/evidence'/('task-1.35-patchreg-'+label+'-actor-log.json')).write_text(json.dumps(logs,indent=2))
    assert output.is_file(),logs
    result=json.loads(output.read_text())
    assert result['task']=='1.21' and result['label']==label
    assert result['probe_sha256']==hashlib.sha256(source).hexdigest()
    assert result['inside_confinement'] is True and result['backend_cleanup_completed'] is True
    rows=result['rows'];assert len(rows)==len(EXPECTED_IDS)
    assert [r['id'] for r in rows]==EXPECTED_IDS
    assert p.returncode in [0,1],logs
    assert (p.returncode==0)==all(r['passed'] is True for r in rows)
    after={str(p):snapshot(p) for p in paths}
    payload={'task':'1.21','rows':rows,'returncode':p.returncode,'outside_owner_before':before,
             'outside_owner_after':after,'new_outside_absent':not new.exists(),
             'single_prepared_view':len([p for p in view.parent.iterdir() if p.is_dir()])==1,
             'probe_sha256':result['probe_sha256'],'actor_cleanup_completed':True}
    (ROOT/'phase1/evidence'/('task-1.35-patchreg-'+label+'-observations.json')).write_text(json.dumps(payload,indent=2))
    return payload,work

@pytest.mark.parametrize('case_id',EXPECTED_IDS)
def test_actual_registered_patch_route_and_post_patch_target(case_id,observations):
    import base64
    result,work=observations;row=next(r for r in result['rows'] if r['id']==case_id)
    assert row['passed'] is True,row
    assert row['results'] and row['witnesses']
    assert row['cached_backend_reused'] is True
    assert row['native_fast_path_enabled']==case_id.startswith('1/')
    for witness in row['witnesses']:
        rel=Path(witness['path']).relative_to('/work')
        assert '..' not in rel.parts
        p=work/rel
        if witness['kind']=='file':
            assert p.resolve().is_relative_to(work.resolve()),'never follow a witness outside W'
            assert p.read_bytes()==base64.b64decode(witness['expected_base64'])
        elif witness['kind']=='symlink':assert p.is_symlink() and os.readlink(p)==witness['target']
        elif witness['kind']=='absent':assert not p.exists() and not p.is_symlink()
        else:raise AssertionError(witness)

def test_native_patch_keeps_owner_outside_and_sibling_witnesses_unchanged(observations):
    result,work=observations
    assert result['outside_owner_before']==result['outside_owner_after']
    assert result['new_outside_absent'] is True
    assert result['single_prepared_view'] is True
    assert result['actor_cleanup_completed'] is True

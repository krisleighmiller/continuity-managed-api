"""Task 1.09 kernel/CLI admission using ONE reused PM runtime view.

Prepare once with phase1/task109_prepare.py. No VM, Python environment, model,
provider, or per-test public runtime is installed or started. All task-owned
registrations, W directories and temporary homes are beneath the checkout.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture(scope='module')
def native():
    d=json.loads((ROOT/'phase1/evidence/task-1.09-runtime-reuse.json').read_text())
    view=Path(d['view']);assert view.is_dir(),'prepare task-owned shared view first'
    base=Path(d['registry']).parent;tmp=base/'tmp';tmp.mkdir(exist_ok=True)
    env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],
         'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),
         'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1',
         'HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
    python=str(Path(sys.executable).absolute())
    def run(args,*,updates=None,code=False):
        # The staged installation deliberately has no Git database. Pin only the
        # public-byte cache key to the prepared, source-checked view; do not mock
        # admission, binding checks, bwrap, kernel receipts or executed commands.
        prefix="from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(d['key'])+";"
        launch=(prefix+args if code else prefix+"import runpy,sys;sys.argv="+repr(['hermes',*args])+";runpy.run_module('hermes_cli.main',run_name='__main__')")
        cmd=[python,'-c',launch]
        return subprocess.run(cmd,cwd=base,env={**env,**(updates or {})},capture_output=True,text=True,timeout=90)
    home=Path(d['registry'])/'profiles/sealed';work=Path(d['work'])
    if not home.exists():
        p=run("from hermes_cli.confinement import create_bound_profile;create_bound_profile('sealed',"+repr(str(work))+")",code=True)
        assert p.returncode==0,p.stdout+p.stderr
    # Native creation may legitimately start without a config file. Seed only
    # synthetic fixture configuration, never borrow the operator's defaults.
    for config in (home/'config.yaml', work/'.hermes/profiles/sealed/config.yaml'):
        if not config.exists():config.write_text('model: synthetic-no-provider\n')
    return run,home,work,base,view

@pytest.mark.parametrize('mode',['profile-run','short','long','equals','sticky','environment'])
def test_native_identity_admits_useful_work_through_every_supported_selector(native,mode):
    run,home,work,base,view=native
    outside=base/'outside-canary';outside.write_text('OUTSIDE-109-UNCHANGED')
    before=(home/'config.yaml').read_bytes()
    if mode=='profile-run':
        code="""import pathlib
from hermes_cli.confinement import inside_confinement
from hermes_constants import get_hermes_home
assert inside_confinement()
assert str(get_hermes_home())=='/work/.hermes/profiles/sealed'
p=pathlib.Path('/work/admitted-result');p.write_text('NATIVE-IDENTITY-109')
assert p.read_text()=='NATIVE-IDENTITY-109'
try:pathlib.Path(OUTSIDE).read_bytes()
except OSError:pass
else:raise AssertionError('outside read')
print('ADMITTED-NATIVE-109')
""".replace('OUTSIDE',repr(str(outside)))
        p=run(['profile','run','sealed','--','/runtime/venv/bin/python','-c',code])
        assert p.returncode==0,p.stdout+p.stderr
        assert 'ADMITTED-NATIVE-109' in p.stdout
        assert (work/'admitted-result').read_text()=='NATIVE-IDENTITY-109'
    else:
        args=['config','set','terminal.cwd','/work'];updates={}
        if mode=='short':args=['-p','sealed',*args]
        elif mode=='long':args=['--profile',' SEALED ',*args]
        elif mode=='equals':args=['--profile=Sealed',*args]
        elif mode=='sticky':(home.parent.parent/'active_profile').write_text('\ufeffsealed')
        elif mode=='environment':updates={'HERMES_HOME':str(home)}
        try:
            p=run(args,updates=updates)
            assert p.returncode==0,p.stdout+p.stderr
            assert 'cwd: /work' in (work/'.hermes/profiles/sealed/config.yaml').read_text()
        finally:(home.parent.parent/'active_profile').unlink(missing_ok=True)
    assert (home/'config.yaml').read_bytes()==before,'host registration config was adopted'
    assert outside.read_text()=='OUTSIDE-109-UNCHANGED'
    assert len([p for p in view.parent.iterdir() if p.is_dir()])==1

@pytest.mark.parametrize('damage',['missing-marker','missing-record','invalid-json','invalid-schema','record-fifo','record-link','replaced-root'])
def test_native_refusal_precedes_bootstrap_and_recovers_without_owner_fallback(native,damage):
    run,home,work,base,view=native
    marker=home/'.confined-profile';record=home/'confinement.json'
    original_marker=marker.read_bytes();original_record=record.read_bytes()
    config=home/'config.yaml';before=(config.read_bytes(),config.stat().st_mtime_ns,config.stat().st_ctime_ns)
    moved=base/'temporarily-replaced-W'
    if damage=='missing-marker':marker.unlink()
    elif damage=='missing-record':record.unlink()
    elif damage=='invalid-json':record.write_text('{')
    elif damage=='invalid-schema':record.write_text('null')
    elif damage=='record-fifo':record.unlink();os.mkfifo(record)
    elif damage=='record-link':record.unlink();record.symlink_to(config)
    elif damage=='replaced-root':work.rename(moved);work.mkdir()
    try:
        p=run(['-p','sealed','config','set','terminal.cwd','SHOULD-NOT-BE-WRITTEN'])
        assert p.returncode==126,p.stdout+p.stderr
        assert 'Confinement refused:' in p.stderr
        assert 'using default' not in p.stderr
        assert (config.read_bytes(),config.stat().st_mtime_ns,config.stat().st_ctime_ns)==before
    finally:
        if moved.exists():work.rmdir();moved.rename(work)
        if record.is_symlink() or damage=='record-fifo':record.unlink()
        marker.write_bytes(original_marker);record.write_bytes(original_record)
    # Native admission after each denial, using the SAME public view.
    p=run(['profile','run','sealed','--','/runtime/venv/bin/python','-c',
           "from hermes_cli.confinement import inside_confinement;assert inside_confinement();print('RECOVERED-109')"])
    assert p.returncode==0 and 'RECOVERED-109' in p.stdout,p.stdout+p.stderr
    assert len([p for p in view.parent.iterdir() if p.is_dir()])==1

def test_direct_host_getters_cannot_adopt_a_bound_identity(native):
    run,home,work,base,view=native
    p=run("""from hermes_constants import get_hermes_home,get_process_hermes_home
from hermes_cli.confinement import ConfinementError
for function in (get_hermes_home,get_process_hermes_home):
 try:function()
 except ConfinementError:pass
 else:raise AssertionError('direct host adoption')
print('HOST-REFUSED-109')""",updates={'HERMES_HOME':str(home)},code=True)
    assert p.returncode==0 and 'HOST-REFUSED-109' in p.stdout,p.stdout+p.stderr

def test_native_empty_binding_never_publishes_ordinary_profile(native):
    run,home,work,base,view=native
    p=run(['profile','create','invalid-binding','--confined-root','','--no-skills','--no-alias'])
    assert p.returncode!=0,p.stdout+p.stderr
    assert not (home.parent/'invalid-binding').exists()

def test_profile_state_replacement_before_exec_refuses_the_command(native):
    run,home,work,base,view=native
    code="""import json,pathlib
from hermes_cli import confinement as c
home=pathlib.Path(HOME_PATH);work=pathlib.Path(WORK_PATH);view=pathlib.Path(VIEW_PATH)
state=work/'.hermes/profiles/sealed';saved=work/'.hermes/profiles/saved-for-admission-race'
def swap(_):
 state.rename(saved);state.mkdir();return view
c._runtime_view=swap
try:
 result=c.run_bound(home,['/bin/sh','-c','printf BAD > /work/admission-race-write'])
 print(json.dumps({'returncode':result.returncode,'stdout':result.stdout.decode('utf-8','replace'),'stderr':result.stderr.decode('utf-8','replace')}))
finally:
 if saved.exists():state.rmdir();saved.rename(state)
""".replace('HOME_PATH',repr(str(home))).replace('WORK_PATH',repr(str(work))).replace('VIEW_PATH',repr(str(view)))
    p=run(code,code=True)
    assert p.returncode==0,p.stdout+p.stderr
    result=json.loads(p.stdout)
    assert result['returncode']==126,result
    assert not (work/'admission-race-write').exists()

def test_real_admitted_profile_refuses_foreign_selectors_and_store(native):
    run,home,work,base,view=native
    code="""import pathlib
from hermes_cli.confinement import guard_home,ConfinementError,inside_confinement
from hermes_constants import get_hermes_home
assert inside_confinement()
assert str(get_hermes_home())=='/work/.hermes/profiles/sealed'
foreign=pathlib.Path('/work/.hermes/profiles/foreign');foreign.mkdir(exist_ok=True)
(foreign/'.confined-profile').write_text('1')
(foreign/'config.yaml').write_text('model: synthetic-foreign')
for target in (foreign,pathlib.Path('/work/unadmitted-ordinary')):
 try:guard_home(target)
 except ConfinementError:pass
 else:raise AssertionError('foreign profile identity admitted')
from hermes_cli.web_server_profiles import _resolve_profile_dir
from fastapi import HTTPException
try:_resolve_profile_dir('foreign')
except HTTPException as e:assert e.status_code==403
else:raise AssertionError('dashboard foreign selection')
from tui_gateway.server import _open_profile_session_db
try:_open_profile_session_db(foreign)
except ConfinementError:pass
else:raise AssertionError('foreign store opened')
assert not (foreign/'state.db').exists()
print('FOREIGN-IDENTITY-REFUSED-109')
"""
    p=run(['profile','run','sealed','--','/runtime/venv/bin/python','-c',code])
    # Importing the real TUI intentionally redirects prints to stderr to keep
    # its stdout JSON-RPC channel clean. Accept its real diagnostic channel.
    assert p.returncode==0 and 'FOREIGN-IDENTITY-REFUSED-109' in p.stdout+p.stderr,p.stdout+p.stderr

@pytest.mark.parametrize('case',['stdout-stderr-status','missing-executable','nonexecutable-file'])
def test_admission_gate_preserves_execution_and_failure_contracts(native,case):
    run,home,work,base,view=native
    if case=='stdout-stderr-status':
        command=['/bin/sh','-c','printf TASK109-OUT; printf TASK109-ERR >&2; exit 7']
        expected=7
    elif case=='missing-executable':command=['/not-an-executable-109'];expected=127
    else:
        p=work/'not-executable-109';p.write_text('synthetic nonexecutable fixture');p.chmod(0o600)
        command=['/work/not-executable-109'];expected=126
    p=run(['profile','run','sealed','--',*command])
    assert p.returncode==expected,p.stdout+p.stderr
    if case=='stdout-stderr-status':
        assert p.stdout=='TASK109-OUT' and p.stderr=='TASK109-ERR'
    else:assert 'Confinement exec failed:' in p.stderr

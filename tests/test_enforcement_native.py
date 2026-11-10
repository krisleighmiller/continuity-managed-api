"""Task 1.14 actual CLI/Bubblewrap refusal and recovery, one reused runtime.

Only exact dependency failure results are injected into the trusted launcher.
No system binary/library is removed. BPF load/bind failures execute real bwrap.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest
ROOT=Path(__file__).resolve().parents[1]

INJECT=r"""
import ctypes,errno,os
if fault in ('missing-library','missing-symbol','init','export','rule','unshare-rule','resolve'):
    load=c.ctypes.CDLL
    def faulted_library(*a,**kw):
        if fault=='missing-library':raise OSError(errno.ENOENT,'libseccomp.so.2 absent (injected)')
        lib=load(*a,**kw)
        if fault=='missing-symbol':
            class Missing:
                def __getattr__(self,name):
                    if name=='seccomp_export_bpf':raise AttributeError('seccomp export symbol absent')
                    return getattr(lib,name)
            return Missing()
        if fault=='init':lib.seccomp_init=lambda action:None
        if fault=='export':lib.seccomp_export_bpf=lambda *a:-errno.EIO
        if fault=='rule':lib.seccomp_rule_add=lambda *a:-errno.EINVAL
        if fault=='unshare-rule':lib.seccomp_rule_add_array=lambda *a:-errno.EINVAL
        if fault=='resolve':
            resolve=lib.seccomp_syscall_resolve_name;resolve.argtypes=[ctypes.c_char_p]
            lib.seccomp_syscall_resolve_name=lambda name:-1 if name==b'mount' else resolve(name)
        return lib
    c.ctypes.CDLL=faulted_library
if fault in ('memfd','rewind'):
    make=c.os.memfd_create;seek=c.os.lseek;policy_fds=set()
    def selected_memfd(name,*a,**kw):
        if fault=='memfd' and name=='hermes-confinement-seccomp':raise OSError(errno.EMFILE,'policy fd exhaustion')
        fd=make(name,*a,**kw)
        if name=='hermes-confinement-seccomp':policy_fds.add(fd)
        return fd
    def selected_seek(fd,*a,**kw):
        if fd in policy_fds:raise OSError(errno.ESPIPE,'policy rewind unavailable')
        return seek(fd,*a,**kw)
    c.os.memfd_create=selected_memfd
    if fault=='rewind':c.os.lseek=selected_seek
if fault in ('missing-bwrap','bwrap-permission','bind-failure'):
    execute=c.subprocess.run
    def faulted_exec(argv,**kw):
        if argv[0]=='/usr/bin/bwrap':
            if fault=='missing-bwrap':raise FileNotFoundError(errno.ENOENT,'exact /usr/bin/bwrap absent','/usr/bin/bwrap')
            if fault=='bwrap-permission':raise PermissionError(errno.EACCES,'cannot execute required bwrap','/usr/bin/bwrap')
            argv=[argv[0],'--ro-bind',str(base/'nonexistent-required-bind'),'/required-bind',*argv[1:]]
        return execute(argv,**kw)
    c.subprocess.run=faulted_exec
if fault in ('invalid-bpf','unaligned-bpf'):
    build=c._seccomp_fd
    def invalid_policy():
        fd=build();os.ftruncate(fd,0);os.write(fd,b'\x00'*(8 if fault=='invalid-bpf' else 1));os.lseek(fd,0,0);return fd
    c._seccomp_fd=invalid_policy
"""

@pytest.fixture(scope='module')
def native():
    d=json.loads((ROOT/'phase1/evidence/task-1.14-runtime-reuse.json').read_text())
    base=Path(d['registry']).parent;view=Path(d['view']);assert view.is_dir(),'run task114_checks.py prepare once'
    tmp=base/'tmp';tmp.mkdir(exist_ok=True)
    env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],
         'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),
         'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1',
         'HERMES_GATEWAY_LOCK_DIR':str(base/'locks'),'LANG':'C.UTF-8'}
    def run(args,*,fault=None,updates=None,code=False):
        prefix="from pathlib import Path;from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(d['key'])+";base=Path("+repr(str(base))+");fault="+repr(fault)+"\n"
        guard="""import sys
# Refusal must happen before host bootstrap/provider startup, not as a result
# of a later bootstrap exception. No hook survives exec into the valid child.
def no_bootstrap(event,args):
    if event=='import' and (args[0]=='hermes_bootstrap' or args[0]=='run_agent' or args[0].startswith('litellm')):
        (base/'host-bootstrap-ran').write_text(str(args[0]));raise AssertionError('host bootstrap reached after failed admission')
sys.addaudithook(no_bootstrap)
""" if fault else ''
        launch=prefix+INJECT+'\n'+guard+(args if code else "import runpy,sys;sys.argv="+repr(['hermes',*args])+";runpy.run_module('hermes_cli.main',run_name='__main__')")
        return subprocess.run([str(Path(sys.executable).absolute()),'-c',launch],cwd=base,
            env={**env,**(updates or {})},capture_output=True,text=True,timeout=60)
    work=Path(d['work']);home=Path(d['registry'])/'profiles/sealed'
    if not home.exists():
        result=run("from hermes_cli.confinement import create_bound_profile;create_bound_profile('sealed',"+repr(str(work))+")",code=True)
        assert result.returncode==0,result.stdout+result.stderr
    for config in (home/'config.yaml',work/'.hermes/profiles/sealed/config.yaml'):
        if not config.exists():config.write_text('model: synthetic-no-provider\n')
    return run,home,work,base,view


def protected(paths):
    return {str(p):(p.read_bytes(),p.stat().st_ino,p.stat().st_mtime_ns,p.stat().st_ctime_ns) for p in paths}


def recover(native):
    run,home,work,base,view=native
    program="""import pathlib,socket,errno,ctypes
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
a,b=socket.socketpair()
try:
    try:a.recvmsg(1,0,socket.MSG_DONTWAIT)
    except OSError as e:assert e.errno==errno.EPERM,e
    else:raise AssertionError('required recvmsg rule missing')
finally:a.close();b.close()
libc=ctypes.CDLL(None,use_errno=True)
assert libc.unshare(0)==0,'legitimate zero-flag unshare must remain useful'
pathlib.Path('/work/recovery').write_text('USEFUL-AFTER-REFUSAL')
print('ENFORCED-RECOVERY')
"""
    p=run(['profile','run','sealed','--','/runtime/venv/bin/python','-c',program])
    assert p.returncode==0,p.stdout+p.stderr
    assert p.stdout=='ENFORCED-RECOVERY\n'
    assert (work/'recovery').read_text()=='USEFUL-AFTER-REFUSAL'
    assert len([p for p in view.parent.iterdir() if p.is_dir()])==1,'per-test runtime creation forbidden'


REQUIRED=[(f,s) for f in ['missing-library','missing-bwrap','init','export'] for s in ['profile-run','long','short','equals','environment','sticky']]
EDGES=[(f,'profile-run') for f in ['missing-symbol','rule','unshare-rule','resolve','memfd','rewind','bwrap-permission']]
@pytest.mark.parametrize('fault,selector',REQUIRED+EDGES)
def test_required_enforcement_failure_refuses_before_workload_and_recovers(native,fault,selector):
    run,home,work,base,view=native
    files=[home/'config.yaml',home/'confinement.json',home/'.confined-profile',work/'.hermes/profiles/sealed/config.yaml']
    before=protected(files)
    host=base/'unrestricted-workload-ran';bootstrap=base/'host-bootstrap-ran';inside=work/'failed-workload-ran'
    assert not host.exists() and not bootstrap.exists() and not inside.exists()
    updates={}
    if selector=='profile-run':
        # This plain shell has no Hermes-aware guard that could hide unsafe exec.
        payload='printf MUST-NOT-RUN; printf BAD > /work/failed-workload-ran; printf BAD > '+str(host)
        args=['profile','run','sealed','--','/bin/sh','-c',payload]
    else:
        args=['config','set','terminal.cwd','/work/MUST-NOT-RUN']
        if selector=='long':args=['--profile','sealed',*args]
        elif selector=='short':args=['-p','sealed',*args]
        elif selector=='equals':args=['--profile=sealed',*args]
        elif selector=='environment':updates['HERMES_HOME']=str(home)
        elif selector=='sticky':(home.parent.parent/'active_profile').write_text('sealed')
    try:
        p=run(args,fault=fault,updates=updates)
        assert p.returncode==126,(fault,selector,p.returncode,p.stdout,p.stderr)
        assert 'Confinement refused:' in p.stderr
        assert 'Traceback' not in p.stderr
        assert 'MUST-NOT-RUN' not in p.stdout
        assert not host.exists() and not bootstrap.exists() and not inside.exists()
        assert protected(files)==before,'failure mutated selected/owner config or binding'
    finally:(home.parent.parent/'active_profile').unlink(missing_ok=True)
    recover(native)
    assert protected(files)==before,'recovery adopted owner configuration'


@pytest.mark.parametrize('fault,diagnostic',[('invalid-bpf','prctl(PR_SET_SECCOMP)'),('unaligned-bpf','Invalid seccomp data'),('bind-failure','bwrap:')])
def test_actual_bwrap_setup_or_filter_install_failure_never_runs_unrestricted(native,fault,diagnostic):
    run,home,work,base,view=native
    host=base/'unrestricted-workload-ran';inside=work/'failed-workload-ran'
    payload='printf MUST-NOT-RUN; printf BAD > /work/failed-workload-ran; printf BAD > '+str(host)
    p=run(['profile','run','sealed','--','/bin/sh','-c',payload],fault=fault)
    assert p.returncode!=0,(p.stdout,p.stderr)
    assert diagnostic in p.stderr,(fault,p.stderr)
    assert 'MUST-NOT-RUN' not in p.stdout
    assert not host.exists() and not inside.exists() and not (base/'host-bootstrap-ran').exists()
    recover(native)


@pytest.mark.parametrize('status',[0,7,126])
def test_successful_confined_work_preserves_stdio_and_nonzero_workload_status(native,status):
    run,home,work,base,view=native
    p=run(['profile','run','sealed','--','/bin/sh','-c',f'printf OUT; printf ERR >&2; exit {status}'])
    assert (p.returncode,p.stdout,p.stderr)==(status,'OUT','ERR')

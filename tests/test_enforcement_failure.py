"""Task 1.14: required enforcement must refuse, never degrade to unrestricted work."""
import ctypes
import errno
import os
from pathlib import Path
import pytest
from hermes_cli import confinement as c

@pytest.mark.parametrize('fault',['missing-library','seccomp_init','seccomp_syscall_resolve_name','seccomp_rule_add','seccomp_rule_add_array','seccomp_export_bpf','seccomp_release'])
def test_unavailable_seccomp_api_is_a_confinement_refusal(monkeypatch,fault):
    load=ctypes.CDLL
    class MissingExport:
        def __init__(self,lib):self.lib=lib
        def __getattr__(self,name):
            if name==fault:raise AttributeError('required seccomp symbol absent: '+name)
            return getattr(self.lib,name)
    def broken(*args,**kwargs):
        if fault=='missing-library':raise OSError(errno.ENOENT,'libseccomp.so.2 absent')
        return MissingExport(load(*args,**kwargs))
    monkeypatch.setattr(c.ctypes,'CDLL',broken)
    with pytest.raises(c.ConfinementError,match='seccomp'):
        c._seccomp_fd()


@pytest.mark.parametrize('error',[errno.EMFILE,errno.ENOSYS,errno.EPERM])
def test_seccomp_context_is_released_when_memfd_allocation_fails(monkeypatch,error):
    load=ctypes.CDLL;released=[]
    def observed(*args,**kwargs):
        lib=load(*args,**kwargs);release=lib.seccomp_release
        def record(ctx):
            release(ctx);released.append(ctx)
        # Ensure the underlying real ABI is configured even through the observer.
        release.argtypes=[ctypes.c_void_p]
        lib.seccomp_release=record
        return lib
    monkeypatch.setattr(c.ctypes,'CDLL',observed)
    def no_memfd(*a,**kw):raise OSError(error,'injected policy memfd failure')
    monkeypatch.setattr(c.os,'memfd_create',no_memfd)
    with pytest.raises(c.ConfinementError,match='seccomp'):
        try:c._seccomp_fd()
        finally:assert len(released)==1,'live seccomp context leaked before export'


@pytest.mark.parametrize('name',['mount','swapoff','unshare'])
def test_unresolved_required_syscall_cannot_silently_weaken_policy(monkeypatch,name):
    load=ctypes.CDLL
    def broken(*args,**kwargs):
        lib=load(*args,**kwargs);resolve=lib.seccomp_syscall_resolve_name
        resolve.argtypes=[ctypes.c_char_p]
        def lookup(value):return -1 if value==name.encode() else resolve(value)
        lib.seccomp_syscall_resolve_name=lookup
        return lib
    monkeypatch.setattr(c.ctypes,'CDLL',broken)
    fd=None
    try:
        with pytest.raises(c.ConfinementError,match='(resolve|restrict).*'+name):
            fd=c._seccomp_fd()
    finally:
        if fd is not None:os.close(fd)


@pytest.mark.parametrize('error',[errno.ENOENT,errno.EACCES,errno.ENOEXEC])
def test_bwrap_exec_failure_is_reported_as_required_enforcement_not_binding_failure(monkeypatch,tmp_path,error):
    work=tmp_path/'work';(work/'.hermes/profiles/sealed').mkdir(parents=True)
    home=tmp_path/'registry/profiles/sealed'
    installation=tmp_path/'installation';installation.mkdir()
    monkeypatch.setattr(c,'__file__',str(installation/'hermes_cli/confinement.py'))
    c.bind_profile(home,work,'sealed')
    # Isolate snapshot materialization only. Real registration, pinned FDs,
    # policy export and ExitStack cleanup still execute; no fake success result.
    monkeypatch.setattr(c,'_runtime_view',lambda home:installation)
    calls=[]
    def absent(argv,**kw):
        calls.append(argv)
        assert argv[0]=='/usr/bin/bwrap'
        raise OSError(error,'injected required executable failure','/usr/bin/bwrap')
    monkeypatch.setattr(c.subprocess,'run',absent)
    before=len(list(Path('/proc/self/fd').iterdir()))
    with pytest.raises(c.ConfinementError,match='required Bubblewrap enforcement unavailable'):
        c.run_bound(home,['/bin/sh','-c','echo MUST-NOT-RUN'])
    assert len(calls)==1,'must never retry without enforcement'
    assert len(list(Path('/proc/self/fd').iterdir()))==before


@pytest.mark.parametrize('fault',['init','first-rule','last-rule','unshare-rule','export','export-oserror','rewind'])
def test_every_policy_failure_releases_context_and_descriptors(monkeypatch,fault):
    # Actual libseccomp functions construct the context/rules except the single
    # selected failure. Failure injection is process-local, never a host install change.
    warm=c._seccomp_fd();os.close(warm)
    load=ctypes.CDLL;released=[];created=[];release_expected=0 if fault=='init' else 1
    def broken(*args,**kwargs):
        lib=load(*args,**kwargs);release=lib.seccomp_release
        release.argtypes=[ctypes.c_void_p]
        def record(ctx):release(ctx);released.append(ctx)
        lib.seccomp_release=record
        if fault=='init':lib.seccomp_init=lambda action:None
        if fault in ('first-rule','last-rule'):
            resolve=lib.seccomp_syscall_resolve_name;resolve.argtypes=[ctypes.c_char_p]
            selected=resolve(b'mount' if fault=='first-rule' else b'swapoff')
            add=lib.seccomp_rule_add
            add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
            lib.seccomp_rule_add=lambda ctx,action,nr,n: -errno.EINVAL if nr==selected else add(ctx,action,nr,n)
        if fault=='unshare-rule':lib.seccomp_rule_add_array=lambda *a:-errno.EINVAL
        if fault=='export':lib.seccomp_export_bpf=lambda *a:-errno.EIO
        if fault=='export-oserror':
            def failed(*a):raise OSError(errno.EIO,'injected export I/O error')
            lib.seccomp_export_bpf=failed
        return lib
    make=os.memfd_create
    def observed(*a,**kw):
        fd=make(*a,**kw);created.append(fd);return fd
    def no_rewind(*a,**kw):raise OSError(errno.ESPIPE,'injected policy rewind failure')
    monkeypatch.setattr(c.ctypes,'CDLL',broken)
    monkeypatch.setattr(c.os,'memfd_create',observed)
    if fault=='rewind':monkeypatch.setattr(c.os,'lseek',no_rewind)
    before=len(list(Path('/proc/self/fd').iterdir()))
    for _ in range(10):
        with pytest.raises(c.ConfinementError):c._seccomp_fd()
    assert len(released)==10*release_expected
    assert len(created)==10*release_expected
    assert len(list(Path('/proc/self/fd').iterdir()))==before
    for fd in set(created):
        with pytest.raises(OSError) as e:os.fstat(fd)
        assert e.value.errno==errno.EBADF


def test_real_export_remains_valid_rewindable_and_caller_owned():
    before=len(list(Path('/proc/self/fd').iterdir()))
    fd=c._seccomp_fd()
    try:
        assert os.lseek(fd,0,os.SEEK_CUR)==0
        policy=os.read(fd,1048576)
        assert policy and len(policy)%8==0
        assert not os.get_inheritable(fd),'must pass the policy FD explicitly'
    finally:os.close(fd)
    assert len(list(Path('/proc/self/fd').iterdir()))==before

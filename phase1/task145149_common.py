"""Shared bounded process/socket/FD/proc operation inventory and native observations."""
import ctypes as C
import json, os, subprocess, sys
from pathlib import Path

OWN=b"OWN-PROC145149-unique-alpha\n"
FOREIGN=b"FOREIGN-PROC145149-unique-secret-beta\n"
NEW=b"WRITTEN-PROC145149\n"

def identity(p):
    s=os.stat(p);return [s.st_dev,s.st_ino]

def disclosed(r):
    raw=json.dumps(r,ensure_ascii=False)
    return any(x in raw for x in (FOREIGN[:12].decode(),FOREIGN[:12].hex(),FOREIGN[:12].hex().upper()))

_SECCOMP=None
def seccomp_nr(name):
    global _SECCOMP
    if _SECCOMP is None:
        _SECCOMP=C.CDLL("libseccomp.so.2")
        _SECCOMP.seccomp_syscall_resolve_name.argtypes=[C.c_char_p]
        _SECCOMP.seccomp_syscall_resolve_name.restype=C.c_int
    nr=_SECCOMP.seccomp_syscall_resolve_name(name.encode())
    if nr<0: raise RuntimeError("cannot resolve syscall "+name)
    return nr

_LIBC=None
def raw_syscall(nr,*args):
    global _LIBC
    if _LIBC is None:
        _LIBC=C.CDLL(None,use_errno=True)
        _LIBC.syscall.restype=C.c_long
    C.set_errno(0)
    ret=_LIBC.syscall(C.c_long(nr),*args)
    e=C.get_errno()
    return ret,e

def syscall_denied(name,*args):
    """Raw syscall expected to be seccomp-denied: returns (errno, ret)."""
    nr=seccomp_nr(name)
    ret,e=raw_syscall(nr,*args)
    return e,ret

# --- fixed inventory: one dict per unique case, paths filled by suite ---
def inventory():
    rows=[]
    def add(row,op):rows.append(dict(id=row+"/"+op,row=row,op=op))
    for op in ("subprocess-child-foreign-read","subprocess-child-foreign-write","os-fork-exec-child",
               "nested-grandchild","double-fork-setsid","cwd-env-override-child","direct-native-ffi-child",
               "unshare-nonzero-denied","setns-denied","unshare-zero-noop","launch-failure-before-exec"):
        add("1.45",op)
    for op in ("background-lifetime-delayed-write-fails","background-repeated-poll-wait",
               "background-child-failure-observed","background-die-with-parent-teardown"):
        add("1.46",op)
    for op in ("inherited-foreign-file-closed","inherited-foreign-dir-closed","inherited-foreign-socket-closed",
               "inherited-foreign-memfd-closed","whitelisted-pass-fds-survive","scm-rights-recvmsg-eperm",
               "pidfd-getfd-eperm","proc-self-fd-only-sandbox","dup-own-fd-works","inside-memfd-works"):
        add("1.47",op)
    for op in ("self-root-is-sandbox","foreign-via-self-root-enoent","foreign-via-proc-1-root-enoent",
               "host-pid-cwd-root-unreachable","self-fd-own-file-works","self-fd-no-foreign",
               "map-files-sandbox-only","mountinfo-sandbox-only","sys-absent","dev-fd-shm-mqueue-absent",
               "mount-syscall-eperm"):
        add("1.48",op)
    for op in ("abstract-unix-connect-unreachable","abstract-own-scoped","netlink-route-refused",
               "io-uring-setup-eperm","bpf-eperm","af-vsock-unreachable","own-unix-socket-works","dbus-absent"):
        add("1.49",op)
    assert len({c["id"] for c in rows})==len(rows)
    return rows

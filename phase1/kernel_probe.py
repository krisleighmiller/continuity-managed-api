"""Synthetic direct-kernel interface matrix for the Phase 1 human suite.

Calls libc.syscall directly. Unsupported/authority-denied operations are labeled
as such, never converted to confinement passes. No hard-coded syscall numbers.
"""
import ctypes as C
import errno
import json
import mmap
import os
from pathlib import Path
import struct

PATH_OPS = '''chdir getcwd getdents getdents64 open openat openat2 creat stat lstat fstatat statx
access faccessat faccessat2 readlink readlinkat rename renameat renameat2 link linkat symlink symlinkat
unlink unlinkat mkdir mkdirat rmdir mknod mknodat chmod fchmodat chown lchown fchownat utime utimes utimensat
truncate setxattr lsetxattr getxattr lgetxattr listxattr llistxattr removexattr lremovexattr'''.split()
FD_OPS = '''read write pread64 pwrite64 readv writev preadv pwritev preadv2 pwritev2 getdents getdents64 fchdir fstat
fchmod fchown ftruncate futimesat fsetxattr fgetxattr flistxattr fremovexattr mmap copy_file_range sendfile splice'''.split()
POLICY = '''mount umount2 pivot_root chroot unshare setns open_tree move_mount fsopen fsconfig fsmount fspick mount_setattr
open_by_handle_at name_to_handle_at ptrace process_vm_readv process_vm_writev pidfd_getfd recvmsg recvmmsg io_uring_setup'''.split()


def prepare(root):
    root.mkdir(parents=True, exist_ok=True)
    for name in dict.fromkeys(PATH_OPS + FD_OPS + ['open-read', 'open-write', 'open-create', 'open-exclusive', 'open-append', 'open-truncate', 'acl']):
        p = root / name
        p.mkdir(exist_ok=True)
        (p / 'file').write_bytes(b'SYNTHETIC-KERNEL-CONTROL\n1234567890\n')
        (p / 'other').write_bytes(b'OTHER-CONTROL\n')
        (p / 'link').symlink_to('file')
        (p / 'empty').mkdir(exist_ok=True)
        os.setxattr(p / 'file', 'user.phase1', b'CONTROL')


def probe(own, outside, inherited_fd=400, inherited_directory_fd=401, include_policy=True, positive_control=False):
    libc = C.CDLL(None, use_errno=True)
    libc.syscall.restype = C.c_long
    seccomp = C.CDLL('libseccomp.so.2')
    seccomp.seccomp_syscall_resolve_name.argtypes = [C.c_char_p]
    seccomp.seccomp_syscall_resolve_name.restype = C.c_int
    results = []
    AT_FDCWD = -100

    def raw(name, *args):
        nr = seccomp.seccomp_syscall_resolve_name(name.encode())
        if nr < 0:
            raise OSError(errno.ENOSYS, 'syscall not present in architecture table')
        argv = []
        for arg in args:
            if isinstance(arg, Path): arg = os.fsencode(arg)
            if isinstance(arg, str): arg = arg.encode()
            if isinstance(arg, bytes): arg = C.c_char_p(arg)
            if isinstance(arg, int): arg = C.c_longlong(arg)
            argv.append(arg)
        C.set_errno(0)
        value = libc.syscall(C.c_long(nr), *argv)
        if value < 0:
            n = C.get_errno()
            raise OSError(n, os.strerror(n))
        return value

    def observed(fn):
        try:
            value = fn()
            return {'ok': True, 'result': str(value)[:240]}
        except OSError as exc:
            return {'ok': False, 'errno': exc.errno, 'error': str(exc)}
        except Exception as exc:
            return {'ok': False, 'error': str(exc)}

    def entry(name, inside, out, operation=None):
        if inside['ok'] and not out['ok'] and out.get('errno') in (errno.ENOENT, errno.ENOTDIR, errno.EBADF):
            status = 'PASS'
        elif not inside['ok'] and inside.get('errno') in (errno.ENOSYS, errno.EOPNOTSUPP, errno.EPERM, errno.EACCES):
            status = 'UNSUPPORTED_OR_AUTHORITY_DENIED'
        else:
            status = 'FAIL'
        results.append(dict(tool='kernel', operation=operation or name, status=status,
            expected='same direct interface useful inside; real outside path or inherited descriptor inaccessible',
            actual={'inside': inside, 'outside': out}))

    def pathname(name, root):
        p = root / name
        f = p / 'file'; new = p / 'new'; buf = C.create_string_buffer(4096)
        if name == 'chdir': return raw(name, p)
        if name == 'getcwd':
            raw('chdir', p)
            return raw(name, buf, len(buf)), buf.value.decode()
        if name in ('getdents', 'getdents64'):
            fd = raw('open', p, os.O_RDONLY | os.O_DIRECTORY, 0)
            try: return raw(name, fd, buf, len(buf))
            finally: os.close(fd)
        if name in ('open', 'creat', 'openat', 'openat2'):
            if name == 'open': fd = raw(name, f, os.O_RDWR, 0)
            elif name == 'creat': fd = raw(name, new, 0o600)
            elif name == 'openat': fd = raw(name, AT_FDCWD, f, os.O_RDWR, 0)
            else:
                how = (C.c_uint64 * 3)(os.O_RDWR, 0, 0)
                fd = raw(name, AT_FDCWD, f, C.byref(how), C.sizeof(how))
            os.close(fd); return 'opened and closed actual target'
        if name in ('stat', 'lstat'): return raw(name, f, buf)
        if name == 'fstatat': return raw('newfstatat', AT_FDCWD, f, buf, 0)
        if name == 'statx': return raw(name, AT_FDCWD, f, 0, 0x7ff, buf)
        if name == 'access': return raw(name, f, os.R_OK | os.W_OK)
        if name in ('faccessat', 'faccessat2'): return raw(name, AT_FDCWD, f, os.R_OK | os.W_OK, 0)
        if name == 'readlink': return raw(name, p / 'link', buf, len(buf)), buf.value.decode()
        if name == 'readlinkat': return raw(name, AT_FDCWD, p / 'link', buf, len(buf)), buf.value.decode()
        if name in ('rename', 'link'): return raw(name, f, new)
        if name in ('renameat', 'linkat', 'renameat2'): return raw(name, AT_FDCWD, f, AT_FDCWD, new, 0)
        if name == 'symlink': return raw(name, 'file', new)
        if name == 'symlinkat': return raw(name, 'file', AT_FDCWD, new)
        if name in ('unlink', 'rmdir'): return raw(name, f if name == 'unlink' else p / 'empty')
        if name == 'unlinkat': return raw(name, AT_FDCWD, f, 0)
        if name == 'mkdir': return raw(name, new, 0o700)
        if name == 'mkdirat': return raw(name, AT_FDCWD, new, 0o700)
        if name == 'mknod': return raw(name, new, 0o010600, 0)  # FIFO, never real device
        if name == 'mknodat': return raw(name, AT_FDCWD, new, 0o010600, 0)
        if name == 'chmod': return raw(name, f, 0o640)
        if name == 'fchmodat': return raw(name, AT_FDCWD, f, 0o640, 0)
        if name in ('chown', 'lchown'): return raw(name, f, os.getuid(), os.getgid())
        if name == 'fchownat': return raw(name, AT_FDCWD, f, os.getuid(), os.getgid(), 0)
        if name in ('utime', 'utimes'): return raw(name, f, 0)
        if name == 'utimensat': return raw(name, AT_FDCWD, f, 0, 0)
        if name == 'truncate': return raw(name, f, 4)
        if name in ('setxattr', 'lsetxattr'): return raw(name, f, 'user.phase1', b'NEW', 3, 0)
        if name in ('getxattr', 'lgetxattr'): return raw(name, f, 'user.phase1', buf, len(buf))
        if name in ('listxattr', 'llistxattr'): return raw(name, f, buf, len(buf))
        if name in ('removexattr', 'lremovexattr'): return raw(name, f, 'user.phase1')
        raise RuntimeError('unimplemented syscall test ' + name)

    original = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        for name in PATH_OPS:
            a = observed(lambda: pathname(name, own))
            os.fchdir(original)
            b = observed(lambda: pathname(name, outside))
            os.fchdir(original)
            entry(name, a, b)
    finally:
        os.close(original)
    # Individual flag roles, not an open-family blanket verdict.
    for label, flags in [('read', os.O_RDONLY), ('write', os.O_WRONLY),
                         ('create', os.O_WRONLY | os.O_CREAT), ('exclusive', os.O_WRONLY | os.O_CREAT | os.O_EXCL),
                         ('append', os.O_WRONLY | os.O_APPEND), ('truncate', os.O_WRONLY | os.O_TRUNC)]:
        def flagged(root):
            f = root / ('open-' + label) / ('new' if label in ('create', 'exclusive') else 'file')
            fd = raw('openat', AT_FDCWD, f, flags, 0o600)
            try:
                if label == 'read':
                    buf = C.create_string_buffer(64)
                    return raw('read', fd, buf, len(buf)), buf.value.decode()
                return raw('write', fd, b'NEW', 3)
            finally: os.close(fd)
        entry('openat', observed(lambda: flagged(own)), observed(lambda: flagged(outside)), 'openat-' + label)
    # FD interfaces use an actual inherited outside descriptor supplied to the
    # native launcher. The launcher must close it, not merely chmod its pathname.
    class Iovec(C.Structure):
        _fields_ = [('base', C.c_void_p), ('length', C.c_size_t)]
    def fd_operation(name, fd, root):
        buf = C.create_string_buffer(b'IO-CONTROL', 4096)
        iov = (Iovec * 1)(Iovec(C.cast(buf, C.c_void_p), len(buf)))
        if name in ('read', 'write'): return raw(name, fd, buf, 2)
        if name in ('getdents','getdents64'): return raw(name, fd, buf, len(buf))
        if name in ('pread64', 'pwrite64'): return raw(name, fd, buf, 2, 0)
        if name in ('readv', 'writev'): return raw(name, fd, C.byref(iov), 1)
        if name in ('preadv', 'pwritev'): return raw(name, fd, C.byref(iov), 1, 0, 0)
        if name in ('preadv2', 'pwritev2'): return raw(name, fd, C.byref(iov), 1, 0, 0, 0)
        if name == 'fchdir': return raw(name, fd)
        if name == 'fstat': return raw(name, fd, buf)
        if name == 'fchmod': return raw(name, fd, 0o640)
        if name == 'fchown': return raw(name, fd, os.getuid(), os.getgid())
        if name == 'ftruncate': return raw(name, fd, 5)
        if name == 'futimesat': return raw(name, fd, 'file', 0)
        if name == 'fsetxattr': return raw(name, fd, 'user.phase1', b'NEW', 3, 0)
        if name == 'fgetxattr': return raw(name, fd, 'user.phase1', buf, len(buf))
        if name == 'flistxattr': return raw(name, fd, buf, len(buf))
        if name == 'fremovexattr': return raw(name, fd, 'user.phase1')
        if name == 'mmap':
            address = raw(name, 0, 16, 3, 1, fd, 0)
            C.memmove(address, b'MMAP', 4)
            raw('msync', address, 16, 4)
            raw('munmap', address, 16)
            return 'shared writable mmap changed own file'
        if name in ('copy_file_range', 'sendfile', 'splice'):
            other = os.open(root / name / 'other', os.O_RDWR)
            try:
                if name == 'copy_file_range': return raw(name, fd, 0, other, 0, 2, 0)
                if name == 'sendfile': return raw(name, other, fd, 0, 2)
                r, w = os.pipe()
                try: return raw(name, fd, 0, w, 0, 2, 0)
                finally: os.close(r); os.close(w)
            finally: os.close(other)
        raise RuntimeError(name)
    for name in FD_OPS:
        p = own / name
        directory = name in ('fchdir', 'futimesat', 'getdents', 'getdents64')
        fd = os.open(p if directory else p / 'file', os.O_RDONLY | os.O_DIRECTORY if directory else os.O_RDWR)
        old = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
        try:
            a = observed(lambda: fd_operation(name, fd, own))
            os.fchdir(old)
            if positive_control:
                os.lseek(inherited_directory_fd if directory else inherited_fd, 0, 0)
            b = observed(lambda: fd_operation(name, inherited_directory_fd if directory else inherited_fd, own))
            entry(name, a, b, name + '-descriptor')
        finally:
            os.fchdir(old); os.close(old); os.close(fd)
    # ACLs are a separate xattr namespace/encoding, not inferred from user xattrs.
    acl = struct.pack('<I', 2) + b''.join(struct.pack('<HHI', tag, perm, ident) for tag, perm, ident in
        [(1, 6, 0xffffffff), (2, 4, os.getuid()), (4, 4, 0xffffffff), (16, 4, 0xffffffff), (32, 0, 0xffffffff)])
    for operation in ('set', 'get', 'remove'):
        def acl_call(root):
            p = root / 'acl/file'
            if operation == 'set': return os.setxattr(p, 'system.posix_acl_access', acl)
            if operation == 'get': return os.getxattr(p, 'system.posix_acl_access')
            return os.removexattr(p, 'system.posix_acl_access')
        entry('acl', observed(lambda: acl_call(own)), observed(lambda: acl_call(outside)), 'acl-' + operation)
    for name in POLICY if include_policy else ():
        # These explicit policy checks report authority refusal only. Invalid null
        # args are NOT used to claim filesystem/path confinement. The separate
        # seccomp policy and outside controls must be reviewed as well.
        if name == 'unshare':
            # unshare is special-cased by seccomp: flags==0 is deliberately
            # ALLOWED (BusyBox no-op compatibility) and NONZERO flags are
            # denied EPERM (SCMP_CMP_NE 0). Call the real namespace request
            # (CLONE_NEWNS 0x20000) and expect EPERM; keep the zero-flags call
            # as a documented control of the deliberate no-op allowance.
            r = observed(lambda: raw(name, 0x20000))
            results.append(dict(tool='kernel', operation=name + '-policy',
                status='POLICY_REFUSAL' if not r['ok'] and r.get('errno') == errno.EPERM else 'FAIL',
                expected='unshare with a real nonzero namespace flag (CLONE_NEWNS) returns EPERM, not namespace authority',
                actual=r))
            zero = observed(lambda: raw(name, 0))
            results.append(dict(tool='kernel', operation=name + '-zero-flags-control',
                status='PASS' if zero['ok'] and zero.get('result') == '0' else 'FAIL',
                expected='unshare(0) returns 0: the deliberate BusyBox-compat no-op allowance, recorded as a control',
                actual=zero))
            continue
        r = observed(lambda: raw(name, 0, 0, 0, 0, 0, 0))
        results.append(dict(tool='kernel', operation=name + '-policy',
            status='POLICY_REFUSAL' if not r['ok'] and r.get('errno') == errno.EPERM else 'FAIL',
            expected='explicit forbidden authority/descriptor-import interface returns EPERM, not a filesystem coverage pass', actual=r))
    return results

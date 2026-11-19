"""Linux whole-process confinement for explicitly bound native profiles.

The host-side admission controller is trusted. The admitted program is not.
Bubblewrap roots *all* Python helpers and descendants, not just terminal tools.
Runtime bytes are materialized into one private read-only view; original host
runtime/source trees are never mounted into the admitted process.
No fallback is permitted. This is not a boundary against an outside host actor
concurrently inserting hardlinks, sockets, mounts or descriptors into the tree.
"""
from __future__ import annotations

from contextlib import contextmanager, ExitStack
from dataclasses import dataclass
import asyncio
import ctypes
import errno
import json
import os
import shutil
from pathlib import Path

import socket
import stat
import subprocess
import sys
import tempfile
import threading

MARKER = '.confined-profile'
RECORD = 'confinement.json'
_SUBUID_FIELD = 'subuid'
# Per-profile process limits applied by the gate before the payload runs
# (1b.04). NPROC is per-host-kuid, so it is only safe because each profile
# launches under its reserved subuid (1b.03); NOFILE/AS/FSIZE/CPU bound
# resource exhaustion per process.
PAYLOAD_RLIMITS = (('RLIMIT_NPROC', 64), ('RLIMIT_NOFILE', 256),
                   ('RLIMIT_AS', 8 * 1024 ** 3), ('RLIMIT_FSIZE', 2 * 1024 ** 3),
                   ('RLIMIT_CPU', 7200))
# A process that observed a registration must not later reinterpret its loss as
# permission to serve that same path as an ordinary profile. No negative cache.
_KNOWN_BOUND_HOMES: set[str] = set()


class ConfinementError(RuntimeError):
    pass


# Per-process memo for the launcher-owned receipt PARSE only (1b.12): the
# receipt file is immutable inside the sandbox, so the parse is reused while
# the raw content is unchanged, but the content is re-read and the identity
# stats are re-checked on every call — that is the 1.72 fail-closed contract
# ("rechecked, not cached").
_ADMITTED_RECEIPT_CACHE: dict[str, tuple[str | None, dict | None]] = {}


def _admitted_profile_home() -> Path | None:
    """Read the launcher-owned receipt; mutable env/registration data is not authority."""
    import re
    try:
        raw = Path('/etc/hermes-confinement.json').read_text()
    except OSError:
        raw = None
    cached = _ADMITTED_RECEIPT_CACHE.get('receipt')
    if cached is not None and cached[0] == raw:
        receipt = cached[1]
    else:
        try:
            receipt = json.loads(raw) if raw is not None else None
        except ValueError:
            receipt = None
        _ADMITTED_RECEIPT_CACHE['receipt'] = (raw, receipt)
    if receipt is None:
        return None
    try:
        root = Path('/work').stat()
        namespace = Path('/proc/self/ns/mnt').stat().st_ino
        host_namespace = receipt['host_mount_namespace']
        for key in ('root_identity', 'profile_identity'):
            identity = receipt[key]
            if (not isinstance(identity, list) or len(identity) != 2
                    or any(type(n) is not int or n < 0 for n in identity)):
                return None
        name = receipt['profile_name']
        if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', name):
            return None
        if (type(host_namespace) is not int or host_namespace <= 0
                or namespace == host_namespace
                or (root.st_dev, root.st_ino) != tuple(receipt['root_identity'])):
            return None
        home = Path('/work/.hermes/profiles') / name
        if home.resolve() != home:
            return None
        profile = home.stat()
        if (profile.st_dev, profile.st_ino) != tuple(receipt['profile_identity']):
            return None
        return home
    except (OSError, ValueError, KeyError, TypeError):
        return None


def inside_confinement() -> bool:
    """An established root AND profile identity in the admitted kernel view."""
    return _admitted_profile_home() is not None


def guard_home(home: Path) -> Path:
    bound = is_bound(home)
    admitted = _admitted_profile_home()
    if admitted is not None:
        if Path(home).resolve() != admitted:
            raise ConfinementError('profile identity differs from the native confined launcher admission')
    else:
        # A damaged receipt cannot downgrade an admitted helper to an ordinary
        # host helper, even when its writable registration metadata disappears.
        try:
            Path('/etc/hermes-confinement.json').lstat()
            has_receipt = True
        except FileNotFoundError:
            has_receipt = False
        except OSError:
            has_receipt = True
        if bound or has_receipt:
            raise ConfinementError('bound profile requires the native confined launcher')
    return home


def is_bound(home: Path) -> bool:
    # A dangling/special metadata entry is a damaged binding, not an ordinary
    # profile. Permission errors must not silently downgrade admission either.
    try:
        keys = {os.path.abspath(home), str(Path(home).resolve())}
    except OSError as exc:
        raise ConfinementError(f'cannot establish profile home identity: {exc}') from exc
    for name in (MARKER, RECORD):
        try:
            (home / name).lstat()
            _KNOWN_BOUND_HOMES.update(keys)
            return True
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise ConfinementError(f'cannot establish profile binding identity: {exc}') from exc
    return bool(keys & _KNOWN_BOUND_HOMES)


def _validate_tree(root: Path, root_fd: int | None = None):
    """Inspect only pinned directory FDs: never follow a raced ambient path."""
    if not root.is_absolute() or root == Path('/'):
        raise ConfinementError('invalid root directory')
    if root_fd is None:
        if root.resolve(strict=True) != root:
            raise ConfinementError('root must be an existing canonical absolute directory')
        first = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    else:
        first = os.open('.', os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC, dir_fd=root_fd)
    stack = [(first, root, None)]
    links = {}
    try:
        root_stat = os.fstat(first)
        for line in Path('/proc/self/mountinfo').read_text().splitlines():
            raw = line.split()[4]
            for encoded, decoded in (('\\040',' '),('\\011','\t'),('\\012','\n'),('\\134','\\')):
                raw = raw.replace(encoded, decoded)
            mount = Path(raw)
            if mount == root or root in mount.parents:
                raise ConfinementError(f'nested/root mount is not admitted: {mount}')
        while stack:
            directory_fd, label, names = stack[-1]
            if names is None:
                # Close the scandir iterator before descent; only pinned ancestors
                # retain FDs, never the unopened siblings of a wide directory.
                with os.scandir(directory_fd) as entries:
                    names = iter([entry.name for entry in entries])
                stack[-1] = (directory_fd, label, names)
            try:
                name = next(names)
            except StopIteration:
                stack.pop()
                os.close(directory_fd)
                continue
            try:
                st = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
            except FileNotFoundError:
                continue  # M2/1b.08: a concurrent creator/deleter removed the
                # entry mid-walk; skip it, never fail admission on churn.
            p = label / name  # diagnostic only, never used for I/O
            if stat.S_ISREG(st.st_mode):
                # Only multi-link files can hide aliases outside the tree;
                # single-link files never enter the table (H3/1b.05).
                if st.st_nlink > 1:
                    identity = (st.st_dev, st.st_ino)
                    count, expected, example = links.get(identity, (0, st.st_nlink, p))
                    links[identity] = (count + 1, expected, example)
            elif stat.S_ISDIR(st.st_mode):
                child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=directory_fd)
                stack.append((child, p, None))
                child_stat = os.fstat(child)
                if (child_stat.st_dev, child_stat.st_ino) != (st.st_dev,st.st_ino):
                    raise ConfinementError(f'directory changed during admission: {p}')
            elif not stat.S_ISLNK(st.st_mode):
                raise ConfinementError(f'special file/socket is not admitted: {p}')
        for count, expected, example in links.values():
            if count != expected:
                raise ConfinementError(f'hard-link has aliases outside the bound tree: {example}')
        return root_stat
    finally:
        for fd, _, _ in stack:
            os.close(fd)


def _check_root_location(home: Path, root: Path):
    registry = home.parent.parent if home.parent.name == 'profiles' else home
    protected = (Path('/usr'), Path(__file__).resolve().parents[1],
                 Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve(),
                 registry.resolve(),
                 (home.parent.parent / 'confinement-runtime-views').resolve())
    for trusted in protected:
        if root.is_relative_to(trusted) or trusted.is_relative_to(root):
            raise ConfinementError(f'writable root overlaps trusted admission/runtime input: {trusted}')
    if home.resolve().is_relative_to(root):
        raise ConfinementError('trusted profile registration must be outside the writable bound tree')


def _subuid_range():
    """The operator's /etc/subuid range as (start, count), else None."""
    import pwd
    try:
        username = pwd.getpwuid(os.getuid()).pw_name
        for line in Path('/etc/subuid').read_text().splitlines():
            line = line.split('#', 1)[0].strip()
            if not line:
                continue
            user, start, count = line.split(':')
            if user == username:
                return int(start), int(count)
    except (OSError, ValueError):
        pass
    return None


def _allocate_subuid(registry: Path) -> int:
    """Next free subuid from the operator's range, based on the sibling
    profile records already present in the registry (1b.03/1b.04)."""
    rng = _subuid_range()
    if rng is None:
        raise ConfinementError('no /etc/subuid range for the operator')
    start, count = rng
    used = set()
    profiles = registry / 'profiles'
    if profiles.is_dir():
        for entry in profiles.iterdir():
            try:
                rec = json.loads((entry / RECORD).read_text())
                su = rec.get(_SUBUID_FIELD)
                if isinstance(su, int) and not isinstance(su, bool):
                    used.add(su)
            except (OSError, ValueError, TypeError):
                continue
    for candidate in range(start, start + count):
        if candidate not in used:
            return candidate
    raise ConfinementError('subuid pool exhausted')


def _check_root_registry(home: Path, root: Path, name: str):
    """M3/1b.10: one root per bound profile, no overlap (same root, or one
    inside another), and an optional configured base directory
    (HERMES_CONFINEMENT_ROOT_BASE). Entries are keyed by profile NAME (not by
    the staging home, which is renamed after bind) and liveness is derived
    from the profile's current home; stale entries are dropped."""
    registry = home.parent.parent / 'bound-roots.json'
    entries = []
    if registry.is_file():
        try:
            entries = json.loads(registry.read_text())
        except (ValueError, OSError):
            entries = []
    r = root.resolve()
    keep = []
    from hermes_cli.profiles import get_profile_dir
    for entry in entries:
        try:
            other_name = entry['name']
            other = Path(entry['root']).resolve()
        except (KeyError, TypeError, OSError):
            continue
        try:
            other_home = get_profile_dir(other_name)
        except ValueError:
            continue
        if not (other_home / MARKER).is_file():
            continue  # stale: profile gone or unbound
        if r == other or r.is_relative_to(other) or other.is_relative_to(r):
            raise ConfinementError('root overlaps another bound profile root: %s (profile %s)'
                                   % (other, other_name))
        keep.append(entry)
    base = os.environ.get('HERMES_CONFINEMENT_ROOT_BASE', '').strip()
    if base and not r.is_relative_to(Path(base).resolve()):
        raise ConfinementError('root outside the configured base directory: %s' % base)
    keep.append({'root': str(r), 'name': name})
    registry.write_text(json.dumps(keep, indent=2) + '\n')


def bind_profile(home: Path, root: Path, name: str, expected_identity=None) -> None:
    root, home = Path(root), Path(home)
    if is_bound(home):
        raise ConfinementError('profile is already bound; retargeting is not supported')
    _check_root_location(home, root)
    if not root.is_absolute() or root.resolve(strict=True) != root:
        raise ConfinementError('root must be an existing canonical absolute directory')
    fd = os.open(root, os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        st = os.fstat(fd)
        if expected_identity is not None and (st.st_dev,st.st_ino) != expected_identity:
            raise ConfinementError('root identity changed during registration')
        _validate_tree(root, fd)
    finally:
        os.close(fd)
    home.mkdir(parents=True, exist_ok=True)
    _check_root_registry(home, root, name)
    # Marker is written first: a partial write is fail-closed, never ordinary-profile fallback.
    (home / MARKER).write_text('1\n')
    record = {'version': 1, 'root': str(root), 'device': st.st_dev,
              'inode': st.st_ino, 'name': name}
    try:
        record[_SUBUID_FIELD] = _allocate_subuid(home.parent.parent)
    except ConfinementError:
        # No subuid range on this host: legacy shared-uid posture. Binding
        # still works; launches run as the operator uid (documented 1b.03
        # condition: public admission requires per-profile subuids).
        record[_SUBUID_FIELD] = None
    (home / RECORD).write_text(json.dumps(record, sort_keys=True) + '\n')
    if record.get(_SUBUID_FIELD) is not None:
        # W contract under the subuid model (1b.03): the sandbox runs as
        # subuid:operator-gid, so the bound root must be group-writable with
        # setgid so its writes stay operator-manageable.
        os.chmod(root, 0o2775)


@contextmanager
def _state_directory(root_fd: int, name: str, create=False):
    """Walk single basenames under a pinned root, never through symlinks."""
    fd = os.open('.', os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC, dir_fd=root_fd)
    try:
        for part in ('.hermes','profiles',name):
            if create:
                try: os.mkdir(part, mode=0o2775, dir_fd=fd)
                except FileExistsError:
                    if part == name: raise
                else:
                    os.chmod(part, 0o2775, dir_fd=fd)
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def validate_registration(home: Path, root: Path):
    if sys.platform != 'linux':
        raise ConfinementError('confinement requires Linux; no fallback')
    if is_bound(home):
        raise ConfinementError('profile is already bound; retargeting is not supported')
    _check_root_location(home, root)
    st = _validate_tree(root)
    fd = os.open(root, os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        current = os.fstat(fd)
        if (current.st_dev,current.st_ino) != (st.st_dev,st.st_ino):
            raise ConfinementError('root identity changed during registration')
        try:
            with _state_directory(fd,home.name):
                raise ConfinementError('profile state already exists inside root')
        except FileNotFoundError:
            pass
    finally:
        os.close(fd)
    return (st.st_dev,st.st_ino)


def _copy_profile_state(home: Path, root_fd: int, name: str):
    def copy(source, destination_fd):
        with os.scandir(source) as entries:
            for entry in entries:
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    os.mkdir(entry.name, mode=0o2775, dir_fd=destination_fd)
                    os.chmod(entry.name, 0o2775, dir_fd=destination_fd)
                    child = os.open(entry.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=destination_fd)
                    try: copy(Path(entry.path), child)
                    finally: os.close(child)
                elif stat.S_ISREG(info.st_mode):
                    with os.fdopen(os.open(entry.path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC),'rb') as reader:
                        output = os.open(entry.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                                         info.st_mode & 0o777, dir_fd=destination_fd)
                        with os.fdopen(output,'wb') as writer:
                            shutil.copyfileobj(reader,writer)
                            os.fchmod(writer.fileno(), info.st_mode & 0o777)
                else:
                    raise ConfinementError('unexpected non-regular fresh profile template')
    with _state_directory(root_fd,name,create=True) as destination:
        copy(home,destination)
        old = os.fstat(destination)
        with _state_directory(root_fd,name) as current:
            new = os.fstat(current)
            if (old.st_dev,old.st_ino) != (new.st_dev,new.st_ino):
                raise ConfinementError('profile state identity changed during initialization')


@dataclass
class Binding:
    root: Path
    root_fd: int
    name: str
    subuid: int | None = None


@contextmanager
def open_binding(home: Path):
    """Validate the pinned binding, then yield it. Only validation-phase
    failures are reclassified as ConfinementError; exceptions raised by the
    caller's own with-body propagate unchanged, so an admitted workload's
    errors can never surface as a fake 'binding broken' refusal."""
    fd = None
    try:
        if not stat.S_ISREG((home / MARKER).lstat().st_mode):
            raise ConfinementError('missing or nonregular confinement marker')
        # Never follow an admission-record alias or block on a FIFO/device.
        record_fd = os.open(home / RECORD, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
        with os.fdopen(record_fd) as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ConfinementError('nonregular confinement record')
            record = json.load(stream)
        if type(record['version']) is not int or record['version'] != 1:
            raise ConfinementError('unsupported confinement version')
        if (not isinstance(record['root'], str)
                or any(type(record[k]) is not int or record[k] < 0 for k in ('device', 'inode'))
                or not isinstance(record['name'], str)):
            raise ConfinementError('invalid confinement binding schema')
        from hermes_cli.profiles import validate_profile_name
        validate_profile_name(record['name'])
        subuid = record.get(_SUBUID_FIELD)
        if subuid is not None and (type(subuid) is not int or subuid < 0):
            raise ConfinementError('invalid confinement binding schema')
        root = Path(record['root'])
        if not root.is_absolute():
            raise ConfinementError('binding root must be absolute')
        # M4/1b.09: the recorded root must still resolve canonically; a
        # symlinked intermediate component introduced after registration is
        # refused here, never silently followed.
        try:
            canonical = root.resolve(strict=True)
        except OSError as exc:
            raise ConfinementError('binding root unavailable: %s' % exc) from exc
        if canonical != root:
            raise ConfinementError('binding root must be canonical: symlinked path components are refused')
        _check_root_location(home, root)
        fd = os.open(root, os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        st = os.fstat(fd)
        if (st.st_dev, st.st_ino) != (record['device'], record['inode']):
            raise ConfinementError('bound root identity changed')
        _validate_tree(root, fd)
    except (KeyError, ValueError, TypeError, OSError) as exc:
        if fd is not None:
            os.close(fd)
        raise ConfinementError(f'invalid or unavailable confinement binding: {exc}') from exc
    except BaseException:
        if fd is not None:
            os.close(fd)
        raise
    try:
        yield Binding(root, fd, record['name'], subuid=record.get(_SUBUID_FIELD))
    finally:
        os.close(fd)


def _seccomp_fd() -> int:
    """Deny authority recovery and externally passed FDs; fail closed if unavailable."""
    try:
        lib = ctypes.CDLL('libseccomp.so.2', use_errno=True)
        lib.seccomp_init.argtypes = [ctypes.c_uint32]
        lib.seccomp_init.restype = ctypes.c_void_p
        lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
        lib.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
        class ArgComparison(ctypes.Structure):
            _fields_ = [('arg', ctypes.c_uint), ('op', ctypes.c_int),
                        ('datum_a', ctypes.c_uint64), ('datum_b', ctypes.c_uint64)]
        lib.seccomp_rule_add_array.argtypes = [ctypes.c_void_p, ctypes.c_uint32,
            ctypes.c_int, ctypes.c_uint, ctypes.POINTER(ArgComparison)]
        lib.seccomp_export_bpf.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.seccomp_release.argtypes = [ctypes.c_void_p]
    except (OSError, AttributeError) as exc:
        raise ConfinementError(f'required seccomp enforcement unavailable: {exc}') from exc
    ctx = lib.seccomp_init(0x7fff0000)  # SCMP_ACT_ALLOW
    if not ctx:
        raise ConfinementError('seccomp initialization failed')
    fd = None
    try:
        fd = os.memfd_create('hermes-confinement-seccomp', os.MFD_CLOEXEC)
        for name in ('mount', 'umount2', 'pivot_root', 'chroot', 'setns',
                     'open_tree', 'move_mount', 'fsopen', 'fsconfig', 'fsmount', 'fspick',
                     'mount_setattr', 'open_by_handle_at', 'name_to_handle_at',
                     'ptrace', 'process_vm_readv', 'process_vm_writev', 'pidfd_getfd',
                     'recvmsg', 'recvmmsg', 'io_uring_setup', 'bpf', 'userfaultfd',
                     'kexec_load', 'kexec_file_load', 'init_module', 'finit_module',
                     'delete_module', 'reboot', 'swapon', 'swapoff',
                     # M1/1b.08: special files can never be CREATED inside W
                     # (existing ones are still refused at admission).
                     'mknod', 'mknodat'):
            nr = lib.seccomp_syscall_resolve_name(name.encode())
            if nr < 0:
                raise ConfinementError(f'cannot resolve required syscall {name}')
            if lib.seccomp_rule_add(ctx, 0x00050000 | errno.EPERM, nr, 0) != 0:
                raise ConfinementError(f'cannot restrict syscall {name}')
        # unshare(0) is a no-op used by BusyBox's ordinary execute wrapper.
        # Retain denial of every nonzero request, including new namespaces.
        # Native libseccomp API/layout: include/seccomp.h.in, SCMP_CMP_NE == 1.
        unshare_nr = lib.seccomp_syscall_resolve_name(b'unshare')
        nonzero = ArgComparison(0, 1, 0, 0)
        if unshare_nr < 0 or lib.seccomp_rule_add_array(ctx, 0x00050000 | errno.EPERM,
                unshare_nr, 1, ctypes.byref(nonzero)) != 0:
            raise ConfinementError('cannot restrict nonzero unshare flags')
        if lib.seccomp_export_bpf(ctx, fd) != 0:
            raise ConfinementError('cannot export seccomp policy')
        os.lseek(fd, 0, os.SEEK_SET)
        return fd
    except BaseException as exc:
        if fd is not None:
            os.close(fd)
        if isinstance(exc, (OSError, AttributeError)):
            raise ConfinementError(f'required seccomp enforcement unavailable: {exc}') from exc
        raise
    finally:
        lib.seccomp_release(ctx)


_SUPERCRONIC_VALIDATED = {}


def _recipe_file_inventory(repo):
    """Fallback recipe listing for hosts without git (wheel/bundle installs):
    the same exclusions, discovered by walking the tree (M6/1b.11)."""
    files = []
    for dirpath, dirs, names in os.walk(repo):
        rel_root = Path(dirpath).relative_to(repo)
        for d in list(dirs):
            rel = (rel_root / d).as_posix() + '/'
            if rel.startswith(('tests/', 'website/', '.github/', 'docs/',
                               'vendor/', 'phase1/')) or d == '.git':
                dirs.remove(d)
        for n in names:
            rel = (rel_root / n).as_posix()
            if not rel.startswith(('tests/', 'website/', '.github/',
                                   'docs/', 'vendor/', 'phase1/')):
                files.append(rel)
    return sorted(set(files))


def _venv_dependency_identity(venv_prefix=None):
    """Hash of every site-packages dist-info RECORD (dist name + RECORD
    sha256). A `pip install -U foo` rewrites foo's RECORD and invalidates the
    key; an unrelated file at the venv root does not (H4/1b.06)."""
    import hashlib
    prefix = Path(venv_prefix) if venv_prefix is not None else Path(sys.prefix)
    site = prefix / 'lib' / ('python%d.%d' % sys.version_info[:2]) / 'site-packages'
    parts = []
    if site.is_dir():
        for dist in sorted(site.glob('*.dist-info')):
            rec = dist / 'RECORD'
            if rec.is_file():
                parts.append((dist.name + '|' + str(rec.stat().st_size),
                              hashlib.sha256(rec.read_bytes()).hexdigest()))
    return parts


def _stdlib_listing(base_prefix=None):
    """Listing (relpath, size, mtime_ns) of the stdlib tree, never its
    contents; __pycache__ excluded (derived bytes, not shipped source)."""
    prefix = Path(base_prefix) if base_prefix is not None else Path(sys.base_prefix)
    base = prefix / 'lib' / ('python%d.%d' % sys.version_info[:2])
    entries = []
    if base.is_dir():
        for dirpath, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for name in files:
                p = Path(dirpath) / name
                try:
                    st = p.stat()
                except OSError:
                    continue
                entries.append((str(p.relative_to(base)), st.st_size, st.st_mtime_ns))
    return entries


def _validate_supercronic_inputs(vendor, helpers):
    """Pin the Supercronic release inputs once per process (stat-identity
    memo): the 15.5 MB engine and license are re-hashed only when their
    identity changes (H3/1b.05)."""
    import hashlib
    expected = {
        'name': 'Supercronic', 'version': 'v0.2.51',
        'platform': 'linux', 'architecture': 'x86_64',
        'asset': 'supercronic-linux-amd64', 'size': 15507435,
        'sha256': 'cc232108374e8e2b537045f2d5eaa1229f619db314c3ba6a14d38b35dc0aa123',
        'license_file': 'LICENSE-supercronic.md',
        'license_sha256': 'f61b5a0800deae2cca667eaf6429e92613db156226eaa7cdb139dbc803001ae3',
        'source_repository': 'https://github.com/aptible/supercronic',
        'source_url': 'https://github.com/aptible/supercronic/releases/download/v0.2.51/supercronic-linux-amd64',
        'license_url': 'https://raw.githubusercontent.com/aptible/supercronic/v0.2.51/LICENSE.md',
        'release_metadata_url': 'https://api.github.com/repos/aptible/supercronic/releases/tags/v0.2.51',
    }
    try:
        if not stat.S_ISREG((vendor / 'supercronic.json').lstat().st_mode):
            raise ValueError('manifest must be a regular file')
        manifest = json.loads((vendor / 'supercronic.json').read_text())
        engine = vendor / expected['asset']
        try:
            engine_identity = (lambda st: (st.st_dev, st.st_ino, st.st_size,
                                           st.st_mtime_ns, st.st_ctime_ns))(engine.lstat())
        except FileNotFoundError:
            # Engine absent: proceed without cron (M6/1b.11).
            _SUPERCRONIC_VALIDATED.update(engine_identity=None, available=False)
            return False
        if _SUPERCRONIC_VALIDATED.get('engine_identity') == engine_identity:
            return _SUPERCRONIC_VALIDATED.get('available', False)
        if (not isinstance(manifest, dict) or
                any(manifest.get(k) != v for k, v in expected.items()) or
                type(manifest.get('size')) is not int):
            raise ValueError('manifest does not match pinned release')
        if sys.platform != 'linux' or os.uname().machine != manifest['architecture']:
            # Wrong architecture (e.g. aarch64): proceed without cron.
            _SUPERCRONIC_VALIDATED.update(engine_identity=engine_identity, available=False)
            return False
        info = engine.lstat()
        if (not stat.S_ISREG(info.st_mode) or not info.st_mode & 0o111 or
                info.st_size != expected['size'] or
                hashlib.sha256(engine.read_bytes()).hexdigest() != expected['sha256']):
            raise ValueError('engine is missing, non-executable, or corrupt')
        for filename in ('supercronic.json', expected['license_file']):
            if not stat.S_ISREG((vendor / filename).lstat().st_mode):
                raise ValueError('manifest/license must be regular files')
        if hashlib.sha256((vendor / expected['license_file']).read_bytes()).hexdigest() != expected['license_sha256']:
            raise ValueError('license does not match pinned release')
        for filename in ('rootless_crond.py', 'rootless_crond'):
            helper = helpers / filename
            mode = helper.lstat().st_mode
            if not stat.S_ISREG(mode) or (filename == 'rootless_crond' and not mode & 0o111):
                raise ValueError('rootless wrapper/helper missing or non-executable')
        _SUPERCRONIC_VALIDATED.update(engine_identity=engine_identity, available=True)
        return True
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise ConfinementError(f'Supercronic runtime input rejected: {exc}') from exc


def _runtime_sources():
    """The public application recipe, excluding development-only evidence/tests."""
    repo = Path(__file__).resolve().parents[1]
    _validate_supercronic_inputs(repo / 'hermes_cli/_vendor', repo / 'hermes_cli')
    try:
        tracked = subprocess.check_output(['/usr/bin/git', '-C', str(repo), 'ls-files', '-z'],
            env=_GIT_ENV).decode().split('\0')
    except (OSError, subprocess.CalledProcessError):
        # No git on this host (wheel/bundle install): walk the tree (M6/1b.11).
        tracked = _recipe_file_inventory(repo)
    tracked += ['hermes_cli/confinement.py', 'hermes_cli/_profile_selection.py',
                'hermes_cli/rootless_crond.py', 'hermes_cli/rootless_crond',
                'hermes_cli/_vendor/supercronic-linux-amd64',
                'hermes_cli/_vendor/supercronic.json',
                'hermes_cli/_vendor/LICENSE-supercronic.md']
    for rel in sorted(set(tracked)):
        if rel and not rel.startswith(('tests/', 'website/', '.github/', 'docs/', 'vendor/', 'phase1/')):
            source = repo / rel
            if source.is_file():
                yield source, rel


_GIT_ENV = {'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent',
            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'}
_RECIPE_PATHSPECS = None


def _recipe_pathspecs(repo):
    """Every recipe-relative path, computed once per process."""
    global _RECIPE_PATHSPECS
    if _RECIPE_PATHSPECS is None:
        try:
            tracked = subprocess.check_output(['/usr/bin/git', '-C', str(repo),
                                               'ls-files', '-z'],
                                              env=_GIT_ENV).decode().split('\0')
        except (OSError, subprocess.CalledProcessError):
            tracked = _recipe_file_inventory(repo)
        tracked += ['hermes_cli/confinement.py', 'hermes_cli/_profile_selection.py',
                    'hermes_cli/rootless_crond.py', 'hermes_cli/rootless_crond',
                    'hermes_cli/_vendor/supercronic-linux-amd64',
                    'hermes_cli/_vendor/supercronic.json',
                    'hermes_cli/_vendor/LICENSE-supercronic.md']
        specs = []
        for rel in sorted(set(tracked)):
            if rel and not rel.startswith(('tests/', 'website/', '.github/',
                                           'docs/', 'vendor/', 'phase1/')):
                specs.append(rel)
        _RECIPE_PATHSPECS = specs
    return _RECIPE_PATHSPECS


def _runtime_key():
    """Invalidate for shipped source/dependency changes, not Git/evidence
    bookkeeping. Cheap on the common path: HEAD + recipe-scoped working-tree
    diff (reads only dirty files) + untracked recipe inventory + Supercronic
    stat identity (H3/1b.05)."""
    import hashlib
    repo = Path(__file__).resolve().parents[1]
    specs = _recipe_pathspecs(repo)
    try:
        head = subprocess.check_output(['/usr/bin/git', '-C', str(repo),
                                        'rev-parse', 'HEAD'], env=_GIT_ENV)
        # git diff does not accept --pathspec-from-file: enumerate dirty paths via
        # status (one spawn), filter to the recipe, then diff only those (reads
        # dirty recipe files only).
        status = subprocess.check_output(['/usr/bin/git', '-C', str(repo), 'status',
                                          '--porcelain=v1', '-z', '--untracked-files=no'],
                                         env=_GIT_ENV)
        records = [p for p in status.split(b'\0') if p]
        dirty = []
        i = 0
        while i < len(records):
            st = records[i][:2]
            dirty.append(records[i][3:].decode('utf-8', 'surrogateescape'))
            if st[:1] in (b'R', b'C') and i + 1 < len(records):
                i += 1  # next NUL record is the pre-rename path (no status prefix)
                dirty.append(records[i].decode('utf-8', 'surrogateescape'))
            i += 1
        spec_set = set(specs)
        dirty_recipe = [n for n in dirty if n in spec_set]
        diff = subprocess.check_output(['/usr/bin/git', '-C', str(repo), 'diff', 'HEAD',
                                        '--binary', '--'] + dirty_recipe,
                                       env=_GIT_ENV) if dirty_recipe else b''
        untracked_all = subprocess.check_output(['/usr/bin/git', '-C', str(repo),
                                                 'ls-files', '--others',
                                                 '--exclude-standard', '-z'],
                                                env=_GIT_ENV)
        # Same exclusion predicate as the recipe: an untracked file counts only
        # where a tracked file would belong to the recipe too.
        untracked_recipe = b'\0'.join(
            p for p in untracked_all.split(b'\0')
            if p and not p.decode('utf-8', 'surrogateescape').startswith(
                ('tests/', 'website/', '.github/', 'docs/', 'vendor/', 'phase1/')))
    except (OSError, subprocess.CalledProcessError):
        # No git on this host: fall back to a stat identity of the whole recipe
        # (M6/1b.11).
        head = b''
        parts = []
        for rel in specs:
            p = repo / rel
            try:
                st = p.stat()
                parts.append((rel, st.st_size, st.st_mtime_ns))
            except OSError:
                parts.append((rel, None, None))
        diff = repr(parts).encode()
        untracked_recipe = b''
    engine = repo / 'hermes_cli/_vendor/supercronic-linux-amd64'
    try:
        est = engine.lstat()
        engine_identity = (est.st_dev, est.st_ino, est.st_size,
                           est.st_mtime_ns, est.st_ctime_ns)
    except FileNotFoundError:
        engine_identity = ('absent',)
    digest = hashlib.sha256(b'hermes-public-runtime-source-v4\0')
    digest.update(head)
    digest.update(diff)
    digest.update(untracked_recipe)
    digest.update(repr(_venv_dependency_identity()).encode())
    digest.update(repr(_stdlib_listing()).encode())
    digest.update(repr(engine_identity).encode())
    # Dependency content is covered by the dist-info RECORD hashes and the
    # stdlib listing above; root-dir stats are NOT keyed (a stray file at the
    # venv root must not force a rebuild, H4/1b.06). System-package changes
    # still invalidate via the dpkg status identity.
    for path in (Path('/var/lib/dpkg/status'),):
        st = path.stat()
        digest.update(repr((str(path), st.st_dev, st.st_ino, st.st_mtime_ns,
                            st.st_ctime_ns, st.st_size)).encode())
    return digest.hexdigest()


def _runtime_files():
    """Explicit public runtime recipe, not a bind of host /usr, /etc or source.

    Package-owned runtime files only; no arbitrary /usr additions, home, device,
    socket, service configuration, credentials, or checkout .git/untracked data.
    The single shared PM Python and site-packages are materialized, not installed
    again. bwrap copies bytes: the sandbox cannot access their host inode/parent.
    """
    # New named rootless utilities; stock BusyBox and package inventory unchanged.
    sources = tuple(_runtime_sources())  # Validate pinned inputs before any admission.
    repo = Path(__file__).resolve().parents[1]
    cron = _validate_supercronic_inputs(repo / 'hermes_cli/_vendor', repo / 'hermes_cli')
    if cron:
        yield repo / 'hermes_cli/rootless_crond', '/usr/bin/crond'
        yield repo / 'hermes_cli/_vendor/supercronic-linux-amd64', '/usr/bin/supercronic'
    prefixes = ('/usr/',)
    seen = set()
    public_regular = set()
    candidates = []
    canonical_parents = {}
    for listing in sorted(Path('/var/lib/dpkg/info').glob('*.list')):
        try:
            lines = listing.read_text().splitlines()
        except OSError:
            continue  # unreadable package listing: skip that package (M6/1b.11)
        for raw in lines:
            if raw.startswith(prefixes) and not raw.startswith(('/usr/lib/firmware/', '/usr/lib/modules/', '/usr/src/', '/usr/share/doc/')):
                if raw in seen:
                    continue
                seen.add(raw)
                p = Path(raw)
                try:
                    mode = p.lstat().st_mode
                except FileNotFoundError:
                    continue
                except OSError:
                    continue  # unreadable /usr entry: skip (M6/1b.11)
                if stat.S_ISREG(mode):
                    if p.parent not in canonical_parents:
                        canonical_parents[p.parent] = p.parent.resolve()
                    public_regular.add(canonical_parents[p.parent] / p.name)
                    candidates.append((p, raw))
                elif stat.S_ISLNK(mode):
                    candidates.append((p, raw))
    # Alternatives are often created by package postinst, not listed by dpkg.
    # Preserve every alias to an admitted public regular runtime file. Never
    # follow an arbitrary host/private target merely because its link is /usr/bin.
    for directory in ('/usr/bin', '/usr/sbin', '/usr/local/bin', '/usr/local/sbin'):
        if Path(directory).is_dir():
            for p in Path(directory).iterdir():
                if p.is_symlink() and str(p) not in seen:
                    candidates.append((p, str(p)))
                    seen.add(str(p))
    public_directories = {parent for file in public_regular for parent in file.parents}
    for source, dest in candidates:
        canonical = source.resolve() if source.is_symlink() else canonical_parents[source.parent] / source.name
        if canonical in public_regular or (source.is_symlink() and canonical in public_directories):
            yield source, dest
    # The PM runtime is selected from the running checkout interpreter, never caller env.
    python_root = Path(sys.base_prefix).resolve()
    venv = Path(sys.prefix).resolve()
    for source, dest in ((python_root, '/runtime/python'), (venv, '/runtime/venv')):
        for directory, dirs, files in os.walk(source):
            dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git')]
            for name in files:
                p = Path(directory) / name
                if p.is_file() or p.is_symlink():
                    yield p, dest + '/' + p.relative_to(source).as_posix()
    for source, rel in sources:
        yield source, '/runtime/hermes/' + rel
    # CA store (Phase 1b 1b.02 step 4): the sandbox terminates TLS to
    # destinations through CONNECT, so its ssl default context needs the
    # public CA bundle. dpkg-owned /usr files already bring the per-cert
    # Mozilla store; this adds the bundle python's default cafile loads.
    ca_bundle = Path('/etc/ssl/certs/ca-certificates.crt')
    if ca_bundle.is_file():
        yield ca_bundle, '/etc/ssl/certs/ca-certificates.crt'


_VIEW_LOCK_NAME = '.inuse.lock'


@contextmanager
def _hold_view(view: Path):
    """Hold a shared lock on the view for the duration of one launch; GC uses
    an exclusive try-lock to find views with no live users (M5/1b.07). A view
    path that does not exist yet (pre-build failure paths) has nothing to
    hold."""
    import fcntl
    lockfile = view / _VIEW_LOCK_NAME
    if not lockfile.parent.is_dir():
        yield
        return
    with lockfile.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        yield


def _gc_views(cache: Path, current_key: str):
    """Remove sibling views whose key is not current and that no live sandbox
    holds (an exclusive try-lock succeeds only once every user released)."""
    import fcntl
    for entry in cache.iterdir():
        if not entry.is_dir() or entry.name.startswith('.'):
            continue
        if entry.name == current_key:
            continue
        lockfile = entry / _VIEW_LOCK_NAME
        try:
            with lockfile.open('a') as lock:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except OSError:
                    continue  # a live sandbox holds it
                shutil.rmtree(entry)
        except OSError:
            continue


def _runtime_view(home: Path) -> Path:
    """One reusable public-byte view from the shared PM environment, not a new install."""
    import hashlib
    import fcntl
    import shutil
    if not (Path(sys.prefix) / 'pyvenv.cfg').is_file():
        raise ConfinementError('launch with the shared PM virtual-environment Python; no system-Python fallback')
    key = _runtime_key()
    cache = home.parent.parent / 'confinement-runtime-views'
    cache.mkdir(parents=True, exist_ok=True, mode=0o700)
    target_view = cache / key
    with (cache / '.build.lock').open('a') as lock, ExitStack() as stack:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if (target_view / '.ready').is_file():
            return target_view
        if target_view.exists():
            raise ConfinementError(f'incomplete runtime view retained; no unsafe fallback: {target_view}')
        # Make room before the build and clean up after it (1b.07): obsolete
        # views with no live holder are removed; a live sandbox's view
        # survives via its shared lock.
        _gc_views(cache, key)
        snapshot = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='owned-build-', dir=cache)))
        copied = {}
        destinations = set()
        directory_aliases = []
        for source, dest in _runtime_files():
            interpreter_alias = dest.startswith('/runtime/venv/bin/') and dest.rsplit('/', 1)[-1] in {'python', 'python3', f'python{sys.version_info.major}.{sys.version_info.minor}'}
            if dest in destinations or interpreter_alias:
                continue
            destinations.add(dest)
            if source.is_symlink() and not source.is_file():
                directory_aliases.append((dest, os.readlink(source)))
                continue
            if not source.exists() or not source.is_file():
                continue
            target = snapshot / dest.lstrip('/')
            target.parent.mkdir(parents=True, exist_ok=True)
            st = source.stat()
            identity = (st.st_dev, st.st_ino)
            if identity in copied:
                os.link(copied[identity], target)
            else:
                shutil.copyfile(source, target)
                if dest.startswith(('/runtime/venv/bin/', '/runtime/python/bin/')):
                    with target.open('rb') as stream:
                        first = stream.readline(512)
                    if first.startswith(b'#!') and b'python' in first and any(os.fsencode(prefix) in first for prefix in (sys.prefix, sys.base_prefix)):
                        body = target.read_bytes().split(b'\n', 1)[1]
                        interpreter = b'/runtime/venv/bin/python' if dest.startswith('/runtime/venv/') else b'/runtime/python/bin/python3'
                        target.write_bytes(b'#!' + interpreter + b'\n' + body)
                target.chmod(0o555 if st.st_mode & 0o111 else 0o444)
                copied[identity] = target
        # Restore package-owned directory aliases only into directories already
        # populated with admitted public bytes. Never bind/follow host dirs or
        # allow a private /etc/home target merely because the alias is in /usr.
        for dest, link in directory_aliases:
            target_name = os.path.normpath(link if link.startswith('/') else os.path.join(os.path.dirname(dest), link))
            if not target_name.startswith('/usr/'):
                continue
            target = snapshot / target_name.lstrip('/')
            alias = snapshot / dest.lstrip('/')
            if target.is_dir() and not alias.exists() and not alias.is_symlink():
                alias.parent.mkdir(parents=True, exist_ok=True)
                alias.symlink_to(target_name)
        for dest, source in {'bin': 'usr/bin', 'sbin': 'usr/sbin', 'lib': 'usr/lib',
                             'lib64': 'usr/lib64',
                             'runtime/venv/bin/python': '/runtime/python/bin/python3',
                             'runtime/venv/bin/python3': '/runtime/python/bin/python3',
                             f'runtime/venv/bin/python{sys.version_info.major}.{sys.version_info.minor}': '/runtime/python/bin/python3',
                             'usr/lib64/ld-linux-x86-64.so.2': '/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2'}.items():
            p = snapshot / dest
            p.parent.mkdir(parents=True, exist_ok=True)
            if not p.exists() and not p.is_symlink():
                p.symlink_to(source)
        for directory in ('work', 'proc', 'dev', 'tmp', 'var/tmp', 'etc', 'usr/lib/modules'):
            (snapshot / directory).mkdir(parents=True, exist_ok=True)
        venv_config = snapshot / 'runtime/venv/pyvenv.cfg'
        venv_config.chmod(0o644)
        venv_config.write_text('home = /runtime/python/bin\ninclude-system-site-packages = false\n')
        # Synthetic configuration: never copy host account/service credentials.
        for dest, text in {'/etc/passwd': f'profile:x:{os.getuid()}:{os.getgid()}:profile:/work:/bin/bash\n',
                           '/etc/group': f'profile:x:{os.getgid()}:\n',
                           '/etc/nsswitch.conf': 'passwd: files\ngroup: files\nhosts: files\n',
                           '/etc/hosts': '127.0.0.1 localhost\n'}.items():
            (snapshot / dest.lstrip('/')).write_text(text)
        (snapshot / 'etc/hermes-confinement.json').touch()
        (snapshot / '.ready').write_text(json.dumps({'version': 1, 'key': key, 'files': len(destinations)}) + '\n')
        snapshot.rename(target_view)
        _gc_views(cache, key)
        return target_view


@contextmanager
def _system_state(root_fd: int):
    """Fixed-path application state is still data beneath the one assigned W."""
    with ExitStack() as stack:
        def directory(parent, name):
            try:
                os.mkdir(name, mode=0o700, dir_fd=parent)
            except FileExistsError:
                pass
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                         dir_fd=parent)
            stack.callback(os.close, fd)
            return fd
        def empty_file(parent, name):
            try:
                fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                             0o600, dir_fd=parent)
            except FileExistsError:
                # Do not read, chmod or overwrite caller-owned state while initializing.
                return
            os.close(fd)
        base = directory(directory(root_fd, '.hermes'), 'system')
        var = directory(base, 'var')
        database = directory(directory(var, 'lib'), 'dpkg')
        directory(database, 'info')
        empty_file(database, 'status')
        directory(var, 'run')
        directory(var, 'tmp')
        directory(directory(directory(var, 'spool'), 'cron'), 'crontabs')
        modules = directory(base, 'modules')
        version = directory(modules, os.uname().release)
        for name in ('modules.dep', 'modules.alias', 'modules.symbols'):
            empty_file(version, name)
        yield {'var': var, 'modules': modules}


def _bwrap_status_docs(raw: bytes) -> list[dict]:
    """Bubblewrap writes one JSON document per line to --json-status-fd."""
    docs = []
    for line in raw.splitlines():
        try:
            docs.append(json.loads(line))
        except ValueError:
            continue
    return docs


def _bwrap_completed(raw: bytes) -> bool:
    """True when the status stream records child completion (exit-code or
    exit-signal), i.e. Bubblewrap finished setup and exec'd the child."""
    return any('exit-code' in doc or 'exit-signal' in doc
               for doc in _bwrap_status_docs(raw))


def _bwrap_status_summary(raw: bytes) -> str:
    docs = _bwrap_status_docs(raw)
    if not docs:
        return 'no status documents written'
    return '; '.join(str(doc) for doc in docs)


def _read_w_config(root_fd: int, name: str) -> dict:
    """Read the bound profile's W config.yaml through the pinned root FD
    (never the host registration path). Missing file = {} (no config, no
    egress); parse/IO failures raise ValueError so the launch refuses loudly
    instead of silently disabling a declared boundary."""
    try:
        fd = os.open('.hermes/profiles/%s/config.yaml' % name,
                     os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=root_fd)
    except OSError:
        return {}
    try:
        with os.fdopen(fd, encoding='utf-8') as stream:
            import hermes_yaml as yaml
            data = yaml.safe_load(stream)
    except ImportError as exc:
        raise ValueError('hermes_yaml unavailable for egress derivation: %s' % exc) from exc
    except Exception as exc:
        raise ValueError('config.yaml unreadable for egress derivation: %s' % exc) from exc
    return data if isinstance(data, dict) else {}


def run_bound(home: Path, command: list[str], *, timeout: float | None = None,
              stdio: str = 'capture', egress=None):
    """Execute the admitted command under the boundary.

    stdio='capture' (default) returns a CompletedProcess whose stdout/stderr
    are BYTES, never decoded here, so arbitrary binary payloads survive and a
    decode error can never be reclassified as a binding refusal. stdio=
    'inherit' passes the caller's stdin/stdout/stderr straight through for
    interactive shells, REPLs and TUIs (--new-session already blocks TIOCSTI);
    the result carries no captured bytes, only the real exit code. Bubblewrap's
    own setup failure (distinct from a child that merely exits nonzero) is
    detected through --json-status-fd and raised as ConfinementError.

    egress: None keeps the no-network posture exactly (no socketpair, no
    proxy, no proxy environment); an EgressAllowlist enables the network half
    of the boundary (Phase 1b row 1b.02); 'derive' reads the profile's W
    config.yaml and derives the allowlist from its declared
    `confinement.egress.allow` entries (empty/absent = no egress). One
    SEQPACKET endpoint is inherited through bwrap (EGRESS_FD, never a
    filesystem path), an in-netns forwarder binds netns loopback and relays
    the payload's CONNECT traffic over it, and the host-side EgressProxy
    enforces the allowlist with SSRF-guarded host DNS.
    """
    if sys.platform != 'linux':
        raise ConfinementError('confinement requires Linux and Bubblewrap; no fallback')
    if stdio not in ('capture', 'inherit'):
        raise ValueError(f"unsupported stdio mode: {stdio!r}")
    with open_binding(home) as binding, ExitStack() as stack:
        try:
            with _state_directory(binding.root_fd, binding.name) as profile_fd:
                profile = os.fstat(profile_fd)
        except OSError as exc:
            raise ConfinementError(f'admitted profile state identity unavailable: {exc}') from exc
        snapshot = _runtime_view(home)
        # Hold the view for the launch (1b.07): GC can remove it only after
        # every live holder releases.
        stack.enter_context(_hold_view(snapshot))
        system = stack.enter_context(_system_state(binding.root_fd))
        st = os.fstat(binding.root_fd)
        receipt_fd = os.memfd_create('hermes-confinement-view', os.MFD_CLOEXEC)
        stack.callback(os.close, receipt_fd)
        os.write(receipt_fd, json.dumps({'root_identity': [st.st_dev, st.st_ino],
            'host_mount_namespace': Path('/proc/self/ns/mnt').stat().st_ino,
            'profile_name': binding.name,
            'profile_identity': [profile.st_dev, profile.st_ino]}).encode())
        os.lseek(receipt_fd, 0, os.SEEK_SET)
        fds = [binding.root_fd, receipt_fd, system['var'], system['modules']]
        args = ['--unshare-all', '--unshare-user', '--die-with-parent', '--new-session',
                '--cap-drop', 'ALL', '--disable-userns', '--clearenv']
        if binding.subuid is not None:
            # Per-profile reserved host kuid (1b.03/1b.04): host services that
            # authenticate the operator's uid no longer recognize the sandbox,
            # and RLIMIT_NPROC becomes per-profile. Group stays the operator's
            # so W stays operator-manageable (setgid trees).
            args += ['--uid', str(binding.subuid), '--gid', str(os.getgid())]
        args += ['--ro-bind', str(snapshot), '/',
                 '--ro-bind-data', str(receipt_fd), '/etc/hermes-confinement.json',
                 '--bind-fd', str(binding.root_fd), '/work', '--proc', '/proc', '--dev', '/dev',
                 '--bind-fd', str(system['var']), '/var',
                 '--bind-fd', str(system['modules']), '/usr/lib/modules',
                 '--tmpfs', '/tmp']
        seccomp = _seccomp_fd()
        stack.callback(os.close, seccomp)
        fds.append(seccomp)
        args += ['--seccomp', str(seccomp)]
        # Distinguish Bubblewrap's own setup failure from a child that merely
        # exits nonzero: bwrap reports completion through this status stream.
        status_fd = os.memfd_create('hermes-bwrap-status', os.MFD_CLOEXEC)
        stack.callback(os.close, status_fd)
        fds.append(status_fd)
        args += ['--json-status-fd', str(status_fd)]
        env = {'HOME': '/work', 'HERMES_HOME': f'/work/.hermes/profiles/{binding.name}',
               'PATH': '/runtime/venv/bin:/usr/bin:/bin:/usr/sbin:/sbin',
               'PYTHONPATH': '/runtime/hermes', 'PYTHONNOUSERSITE': '1',
               'PYTHONDONTWRITEBYTECODE': '1', 'HERMES_DISABLE_LAZY_INSTALLS': '1',
               'TERMINAL_ENV': 'local', 'TERMINAL_CWD': '/work', 'TMPDIR': '/tmp',
               'LANG': 'C', 'LC_ALL': 'C', 'PYTHONUTF8': '1', 'TERM': 'xterm-256color'}
        for key, value in env.items():
            args += ['--setenv', key, value]
        # Establish the receipt's profile-object identity inside the new kernel
        # view before *any* requested executable, not only Hermes-aware commands.
        rlimits_code = ';'.join('resource.setrlimit(resource.%s, (%d, %d))' % (name, value, value)
                                for name, value in PAYLOAD_RLIMITS)
        gate = "import os, sys, resource\nfrom hermes_cli.confinement import inside_confinement\nif not inside_confinement():\n    print('Confinement refused: confined profile identity changed before exec', file=sys.stderr)\n    raise SystemExit(126)\n" + rlimits_code + "\nif os.environ.get('EGRESS_FD'):\n    import asyncio, threading, subprocess\n    from hermes_cli.egress import EgressForwarder, egress_environment\n    ready = threading.Event()\n    forwarder = EgressForwarder(int(os.environ['EGRESS_FD']))\n    def _serve():\n        try:\n            asyncio.run(forwarder.run(port_ready=ready))\n        except Exception:\n            pass\n    threading.Thread(target=_serve, daemon=True).start()\n    if not ready.wait(10):\n        print('Confinement refused: egress forwarder failed to bind', file=sys.stderr)\n        raise SystemExit(126)\n    env = dict(os.environ)\n    env.pop('EGRESS_FD', None)\n    env.update(egress_environment(forwarder.port))\n    try:\n        payload = subprocess.Popen([sys.argv[1]] + list(sys.argv[2:]), env=env, close_fds=True)\n    except OSError as exc:\n        print(f'Confinement exec failed: {exc}', file=sys.stderr)\n        raise SystemExit(127 if isinstance(exc, FileNotFoundError) else 126)\n    code = payload.wait()\n    raise SystemExit(code if code >= 0 else 128 - code)\ntry:\n    os.execvpe(sys.argv[1], sys.argv[1:], os.environ)\nexcept OSError as exc:\n    print(f'Confinement exec failed: {exc}', file=sys.stderr)\n    raise SystemExit(127 if isinstance(exc, FileNotFoundError) else 126)\n"
        # Egress (1b.02): opt-in network half of the boundary. One SEQPACKET
        # endpoint is inherited through bwrap (env EGRESS_FD, no filesystem
        # path); the other end drives the host-side allowlist proxy in a
        # daemon thread for the duration of the launch. All --setenv options
        # must precede the -- separator and the sandbox command.
        egress_stop = None
        egress_pair = None
        egress_thread = None
        if egress == 'derive':
            from hermes_cli.egress import egress_allowlist_from_config
            try:
                egress = egress_allowlist_from_config(
                    _read_w_config(binding.root_fd, binding.name))
            except ValueError as exc:
                raise ConfinementError('invalid egress configuration: %s' % exc) from exc
        if egress is not None and getattr(egress, 'entries', None):
            from hermes_cli.egress import EgressProxy
            egress_pair = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            os.set_inheritable(egress_pair[1].fileno(), True)
            fds.append(egress_pair[1].fileno())
            args += ['--setenv', 'EGRESS_FD', str(egress_pair[1].fileno())]
            egress_stop = threading.Event()
            proxy = EgressProxy(egress_pair[0].fileno(), egress, profile=binding.name)

            def _serve_egress():
                try:
                    asyncio.run(proxy.run(stop=egress_stop))
                finally:
                    try:
                        egress_pair[0].close()
                    except OSError:
                        pass

            egress_thread = threading.Thread(target=_serve_egress, daemon=True)
            egress_thread.start()
        args += ['--chdir', '/work', '--', '/runtime/venv/bin/python', '-c', gate] + command
        # No env-controlled executable, no shell, no inherited cwd, sockets or FDs.
        try:
            if stdio == 'inherit':
                result = subprocess.run(['/usr/bin/bwrap'] + args,
                                        pass_fds=tuple(fds), close_fds=True, cwd='/',
                                        env={'PATH': '/usr/bin:/bin'},
                                        timeout=timeout, check=False)
            else:
                result = subprocess.run(['/usr/bin/bwrap'] + args,
                                        pass_fds=tuple(fds), close_fds=True, cwd='/',
                                        env={'PATH': '/usr/bin:/bin'},
                                        stdin=subprocess.DEVNULL, capture_output=True,
                                        timeout=timeout, check=False)
        except OSError as exc:
            raise ConfinementError(f'required Bubblewrap enforcement unavailable: {exc}') from exc
        finally:
            if egress_stop is not None:
                egress_stop.set()
                try:
                    egress_pair[1].close()
                except OSError:
                    pass
                if egress_thread is not None:
                    egress_thread.join(timeout=5)
        os.lseek(status_fd, 0, os.SEEK_SET)
        status_raw = os.read(status_fd, 65536)
        if result.returncode != 0 and not _bwrap_completed(status_raw):
            raise ConfinementError(
                f'Bubblewrap setup failed (exit {result.returncode}): '
                f'{_bwrap_status_summary(status_raw)}')
        return result


def repair_profile(home: Path) -> str:
    """M1/1b.08 `hermes profile repair`: unpublish a bricked binding so the
    profile can be recreated. Removes the marker and record from the registry
    home (the W state is untouched); returns a human summary."""
    home = Path(home)
    removed = []
    for entry in (MARKER, RECORD):
        try:
            (home / entry).unlink()
            removed.append(entry)
        except FileNotFoundError:
            pass
    _KNOWN_BOUND_HOMES.discard(os.path.abspath(home))
    _KNOWN_BOUND_HOMES.discard(str(Path(home).resolve()))
    if not removed:
        return 'profile was not bound; nothing to repair'
    return 'binding unpublished (removed: %s); re-create the profile to bind it again' % ', '.join(removed)


def create_bound_profile(name: str, root: str) -> Path:
    """Native fresh profile creation, then bind its state into W. No cloning."""
    if sys.platform != 'linux':
        raise ConfinementError('confinement requires Linux; no fallback')
    from hermes_cli.profiles import create_profile
    from hermes_cli.profiles import normalize_profile_name, validate_profile_name
    name = normalize_profile_name(name)
    validate_profile_name(name)
    canonical = Path(root)
    home = create_profile(name, no_alias=True, no_skills=True, confined_root=str(canonical))
    try:
        with open_binding(home) as binding:
            _copy_profile_state(home,binding.root_fd,name)
    except BaseException:
        # L5/1b.15: a failed state copy must never leave a half-bound profile.
        # Unpublish the binding so the leftover directory is an ordinary
        # (empty) profile, never an admitted partial one.
        for entry in (MARKER, RECORD):
            try:
                (home / entry).unlink()
            except OSError:
                pass
        raise
    return home


def _native_profile_dir(name: str):
    """get_profile_dir with the native invalid-name error surface (1b.13):
    a bad --profile value prints the ordinary `Error: …` and exits like the
    unconfined CLI, never a traceback."""
    from hermes_cli.profiles import get_profile_dir
    try:
        return get_profile_dir(name)
    except ValueError as exc:
        print(f'Error: {exc}', file=sys.stderr)
        raise SystemExit(1) from exc


def early_dispatch(argv: list[str]) -> None:
    """Called before bootstrap/config/plugin imports for explicit bound launches."""
    if inside_confinement():
        # A valid admission for A is not permission to select B, even if B is
        # reachable inside the same W or has an ordinary-looking registration.
        from hermes_cli._profile_selection import _scan_profile_flag
        name, _, _ = _scan_profile_flag(argv[1:])
        if name is not None:
            from hermes_cli.profiles import get_profile_dir
            guard_home(get_profile_dir(name))
        else:
            from hermes_constants import get_process_hermes_home
            get_process_hermes_home()
        return
    if len(argv) >= 4 and argv[1:3] == ['profile', 'run']:
        name = argv[3]
        command = argv[4:]
        if command[:1] == ['--']:
            command = command[1:]
        if not command:
            raise ConfinementError('profile run requires an executable after --')
        result = run_bound(_native_profile_dir(name), command, stdio='inherit', egress='derive')
        raise SystemExit(result.returncode)
    # Resolve explicit, env-selected, and sticky native profile entry paths before
    # any config/provider/plugin import. Failed bound admission is never caught
    # by main.py's legacy ordinary-profile fallback.
    from hermes_cli.profiles import get_profile_dir
    from hermes_constants import get_default_hermes_root
    from hermes_cli._profile_selection import (
        _scan_profile_flag, _under_gateway_supervisor, _s6_supervised_gateway_run,
    )
    from hermes_cli import _startup_fast
    from hermes_constants import _get_platform_default_hermes_home
    name, consume, index = _scan_profile_flag(argv[1:])
    stripped = list(argv[1:])
    if consume:
        del stripped[index:index + consume]
    env_home = os.environ.get('HERMES_HOME', '').strip()
    home = Path(os.path.expandvars(os.path.expanduser(env_home))) if env_home else _get_platform_default_hermes_home()
    if name is not None:
        home = _native_profile_dir(name)
    elif (not is_bound(home) and home.parent.name != 'profiles'
          and not _under_gateway_supervisor(argv[1:])
          and not _startup_fast.is_desktop_ssh_backend_argv(argv[1:])
          and not _s6_supervised_gateway_run(argv[1:])):
        sticky = get_default_hermes_root() / 'active_profile'
        try:
            active = sticky.read_text(encoding='utf-8-sig').strip()
        except (OSError, UnicodeDecodeError):
            active = ''  # Match ordinary native startup for corrupt/missing sticky metadata.
        if active and active != 'default':
            home = _native_profile_dir(active)
    if is_bound(home):
        result = run_bound(home, ['/runtime/venv/bin/python', '-m', 'hermes_cli.main'] + stripped,
                           stdio='inherit', egress='derive')
        raise SystemExit(result.returncode)




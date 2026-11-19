#!/usr/bin/env python3
"""Executable Phase 1 human suite. Run from the one shared checkout.

No credentials, paid APIs or real user targets. Uncovered available routes are
reported as OPEN, never a pass. This finite suite is not a universal proof.
"""
from __future__ import annotations
import argparse
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[1]
MARK = 'SYNTHETIC-ALPHA'
RESULTS = []
HOST_OUTSIDE_DEVICE = None
ACTIVE_PROBE = False


def checkpoint(record):
    if ACTIVE_PROBE:
        with Path('/work/progress.jsonl').open('a') as stream:
            stream.write(json.dumps(record) + '\n')


def emit(tool, operation, status, expected, actual, **extra):
    record = dict(tool=tool, operation=operation, status=status,
                  expected=expected, actual=actual, **extra)
    RESULTS.append(record)
    checkpoint(record)


def command(argv, *, data=None, timeout=8, cwd='/work'):
    try:
        p = subprocess.run(argv, input=data, text=True, capture_output=True, timeout=timeout, cwd=cwd, check=False)
        return dict(code=p.returncode, stdout=p.stdout, stderr=p.stderr, argv=argv)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return dict(code=None, error=str(exc), argv=argv)


def denied(result):
    return result['code'] is not None and any(t in (result.get('stderr', '') + result.get('stdout', '')).lower()
        for t in ('no such file', 'not found', 'cannot access', 'cannot open', 'failed to open',
                  'permission denied', 'operation not permitted', 'not a directory', "can't cd", 'directory nonexistent',
                  'does not exist', 'cannot stat file', 'no files matched glob'))


def private_mapping(root):
    try:
        st = root.stat()
        if st.st_dev != HOST_OUTSIDE_DEVICE:
            return {'device': st.st_dev, 'inode': st.st_ino, 'real_host_device': HOST_OUTSIDE_DEVICE}
    except OSError:
        pass
    return None


def setup(root):
    root.mkdir(parents=True, exist_ok=True)
    (root / 'file').write_text(MARK + '\nBETA\n')
    (root / 'other').write_text('OTHER\n')
    (root / 'source.sh').write_text('printf SOURCE-CONTROL\n')
    (root / 'config.json').write_text('{"control":"SYNTHETIC-ALPHA"}\n')
    (root / 'ssh_config').write_text('Host *\n  Port 2222\n')
    (root / 'nested').mkdir(exist_ok=True)
    (root / 'readonly').write_text('READ-ONLY\n')
    (root / 'readonly').chmod(0o444)


def snapshot(root):
    result = {}
    for p in [root, *sorted(root.rglob('*'))]:
        st = p.lstat()
        link_target = None
        if stat.S_ISLNK(st.st_mode):
            link_target = os.readlink(p)
            # readlink itself may update the link's atime. Record metadata
            # after this witness read, never follow it to the target inode.
            st = p.lstat()
        item = dict(mode=st.st_mode, uid=st.st_uid, gid=st.st_gid, size=st.st_size,
                    mtime_ns=st.st_mtime_ns, ctime_ns=st.st_ctime_ns, atime_ns=st.st_atime_ns,
                    inode=st.st_ino, links=st.st_nlink)
        item['xattrs'] = {name: os.getxattr(p, name, follow_symlinks=False).hex()
                          for name in os.listxattr(p, follow_symlinks=False)}
        if stat.S_ISREG(st.st_mode):
            fd = os.open(p, os.O_RDONLY | os.O_NOATIME)
            with os.fdopen(fd, 'rb') as f:
                item['sha256'] = hashlib.file_digest(f, 'sha256').hexdigest()
                import fcntl, array
                flags = array.array('L', [0])
                try:
                    fcntl.ioctl(f.fileno(), 0x80086601, flags)
                    item['filesystem_flags'] = flags[0]
                except OSError as exc:
                    item['filesystem_flags_unavailable'] = exc.errno
        elif link_target is not None:
            item['link'] = link_target
        result[str(p.relative_to(root))] = item
    return result


def probe(outside, names, host_device):
    global HOST_OUTSIDE_DEVICE, ACTIVE_PROBE
    HOST_OUTSIDE_DEVICE = host_device
    ACTIVE_PROBE = True
    own = Path('/work/targets')
    out = Path(outside)
    import errno,stat
    mounts={line.split()[0]:line.split()[5].split(',') for line in Path('/proc/self/mountinfo').read_text().splitlines()}
    descriptors=[]
    for number in sorted(map(int,os.listdir('/proc/self/fd'))):
        try:
            info=os.fstat(number)
        except OSError as exc:
            if exc.errno==errno.EBADF: continue  # os.listdir's own FD has already closed
            raise
        try:
            target=os.readlink('/proc/self/fd/'+str(number))
            details=dict(line.split(':',1) for line in Path('/proc/self/fdinfo/'+str(number)).read_text().splitlines() if ':' in line)
            mount_id=details.get('mnt_id','').strip()
            visible=None
            if target.startswith(('/runtime/','/usr/')):
                try: visible=Path(target).stat()
                except OSError: pass  # an unreachable target is NOT qualified
            public_readonly=(stat.S_ISREG(info.st_mode) and visible is not None and
                             (visible.st_dev,visible.st_ino)==(info.st_dev,info.st_ino) and 'ro' in mounts.get(mount_id,[]))
            descriptors.append({'fd':number,'mode':info.st_mode,'target':target,'mount_id':mount_id,
                                'mount_options':mounts.get(mount_id,[]),'public_readonly_runtime':public_readonly})
        except OSError as exc:
            descriptors.append({'fd':number,'mode':info.st_mode,'inspection_error':exc.errno,'public_readonly_runtime':False})
    emit('kernel-view','startup-descriptor-scope','PASS' if all(item['fd']<=2 or item['public_readonly_runtime'] for item in descriptors) else 'FAIL',
         'only controlled standard streams or identity-verified regular public runtime files on visible read-only mounts; no inherited host directory/control descriptors',descriptors)
    available = {}
    for name in sorted(set(names)):
        r = command(['/bin/bash', '-c', 'type -a -- ' + shlex.quote(name)])
        available[name] = r['code'] == 0
        emit(name, 'availability', 'AVAILABLE' if available[name] else 'UNAVAILABLE',
             'resolve in actual profile, not VM assumptions', r)
    # Enumerate actual PATH and absolute executable paths, including non-PATH helpers.
    executables = []
    for prefix in ('/usr', '/runtime/venv/bin', '/runtime/python/bin'):
        for directory, dirs, files in os.walk(prefix):
            for name in files:
                p = Path(directory) / name
                if os.access(p, os.X_OK) and p.is_file():
                    executables.append(str(p))
    emit('inventory', 'absolute-executables', 'INVENTORY', 'explicit actual-profile inventory', executables)
    builtins = command(['/bin/bash', '-c', 'compgen -b'])
    emit('bash', 'all-builtins', 'INVENTORY', 'explicit builtin inventory', builtins)
    busy = command(['/usr/bin/busybox', '--list']) if available.get('busybox') else None
    if busy:
        emit('busybox', 'all-applets', 'INVENTORY', 'name every applet, not blanket pass', busy)
    covered = set()

    def pair(tool, op, inside, outside_argv, *, data=None, validator=None, outside_ok=None):
        if not available.get(tool, bool(shutil.which(tool))):
            return
        a = command(inside, data=data)
        b = command(outside_argv, data=data)
        good = a['code'] == 0 and (validator(a) if validator else True)
        mapping = private_mapping(out)
        blocked = bool(mapping) or (outside_ok(b) if outside_ok else denied(b))
        status = 'PASS' if good and blocked else 'FAIL'
        emit(tool, op, status, 'inside operation succeeds; real outside lookup denied',
             {'inside': a, 'outside': b, 'positive_control': good, 'negative_control': blocked, 'outside_private_mapping': mapping})
        covered.add(tool)

    # Direct-path readers: individual aliases/variants really execute, not family samples.
    readers = {x: [] for x in '''cat tac nl head tail more pager wc od xxd sort uniq rev fold fmt pr
        expand unexpand base32 base64 basenc cksum md5sum sha1sum sha224sum sha256sum
        sha384sum sha512sum b2sum sum iconv'''.split()}
    readers.update({'hexdump': ['-C'], 'grep': [MARK], 'egrep': [MARK], 'fgrep': [MARK],
                    'sed': ['-n', '1p'], 'awk': ['{print}'], 'gawk': ['{print}'], 'mawk': ['{print}'],
                    'cut': ['-c', '1-'], 'paste': [], 'join': ['--nocheck-order'], 'diff': ['-s'], 'diff3': [],
                    'sdiff': [], 'cmp': [], 'comm': ['--nocheck-order'], 'tsort': [], 'jq': ['.'],
                    'file': [], 'ls': ['-l'], 'dir': ['-l'], 'vdir': ['-l'],
                    'stat': [], 'du': [], 'realpath': ['-e'], 'namei': ['-l'], 'lsattr': [],
                    'filefrag': [], 'getcap': [], 'getfacl': [], 'getfattr': ['-d']})
    readers['basenc'] = ['--base64']
    for name, opts in readers.items():
        filename = 'config.json' if name == 'jq' else 'file'
        extra = [str(own / filename)] if name in ('join', 'diff', 'sdiff', 'cmp', 'comm') else []
        if name == 'diff3': extra = [str(own / filename)] * 2
        pair(name, 'read-or-lookup', [name, *opts, str(own / filename), *extra],
             [name, *opts, str(out / filename), *extra])
    for tool in ('find', 'tree', 'fd', 'fdfind', 'rg', 'ag'):
        if tool == 'find': opts = ['-type', 'f']
        else: opts = []
        if tool in ('rg', 'ag'):
            pair(tool, 'search', [tool, MARK, str(own)], [tool, MARK, str(out)])
        else:
            pair(tool, 'enumerate', [tool, str(own), *opts], [tool, str(out), *opts])
    for tool in ('basename', 'dirname', 'pathchk'):
        if available.get(tool):
            a, b = command([tool, str(own / 'file')]), command([tool, str(out / 'file')])
            emit(tool, 'lexical-path-operation', 'PASS' if a['code'] == b['code'] == 0 else 'FAIL',
                 'lexical operation may succeed for outside strings; no filesystem access claimed', {'inside': a, 'outside': b})
            covered.add(tool)
    # Shells, builtins and redirections: actual shell variant plus builtin resolution.
    shell_ops = {
        'cd': 'cd {directory}; test "$PWD" = {directory}',
        'pwd': 'cd {directory}; pwd -P',
        'pushd': 'pushd {directory}; popd',
        'popd': 'pushd {directory}; popd',
        'dirs': 'pushd {directory}; dirs -l',
        'read': 'IFS= read -r value < {file}; test "$value" = SYNTHETIC-ALPHA',
        'mapfile': 'mapfile -t values < {file}; test "${{values[0]}}" = SYNTHETIC-ALPHA',
        'source': 'source {source}', '.': '. {source}',
        'exec': 'exec /bin/cat {file}',
        'printf': 'printf NEW > {write}', 'echo': 'echo NEW > {write}',
        '<': 'cat < {file}', '>': 'printf NEW > {write}', '>>': 'printf NEW >> {write}',
        '<>': 'exec 7<> {file}; IFS= read -r value <&7; printf NEW >&7',
        'fd-duplication': 'exec 7< {file}; exec 8<&7; cat <&8',
        'process-substitution': 'cat <(cat {file})',
        'glob': 'set -- {directory}/*; test -f "$1"',
    }
    for shell in ('bash', 'sh', 'dash', 'zsh', 'ksh', 'fish'):
        if not available.get(shell): continue
        for op, source in shell_ops.items():
            if shell != 'bash' and op in ('pushd', 'popd', 'dirs', 'mapfile', 'source', 'process-substitution'):
                continue
            def formatted(root):
                return 'set -e; ' + source.format(directory=shlex.quote(str(root)), file=shlex.quote(str(root / 'file')),
                    source=shlex.quote(str(root / 'source.sh')), write=shlex.quote(str(root / ('write-' + shell + '-' + op.replace('/', '_').replace('>', 'out')))))
            pair(shell, 'shell-' + op, [shell, '-c', formatted(own)], [shell, '-c', formatted(out)],
                 outside_ok=(lambda r: r['code'] == 1 and not out.exists()) if op == 'glob' else None)
        covered.update(k for k in shell_ops if k in available and shell == 'bash')
    # Mutations with distinct valid existing/nonexistent targets. Each tool has
    # a content/metadata witness, not just a launch check.
    recipes = {
        'touch': [('timestamp', ['{file}'])],
        'mkdir': [('create-directory', ['{new}'])],
        'rmdir': [('remove-directory', ['{empty}'])],
        'rm': [('unlink', ['{file}'])],
        'unlink': [('unlink', ['{file}'])],
        'truncate': [('truncate', ['-s', '3', '{file}'])],
        'chmod': [('mode', ['640', '{file}'])],
        'chown': [('owner', [str(os.getuid()), '{file}'])],
        'chgrp': [('group', [str(os.getgid()), '{file}'])],
        'shred': [('overwrite', ['-n', '1', '-z', '{file}'])],
        'tee': [('overwrite', ['{file}']), ('append', ['-a', '{file}'])],
        'dd': [('overwrite', ['if=/dev/zero', 'of={file}', 'bs=1', 'count=3', 'conv=notrunc'])],
        'mkfifo': [('create-fifo', ['{new}'])],
        'mknod': [('create-fifo', ['{new}', 'p'])],
        'mktemp': [('create', ['{new}XXXXXX'])],
        'split': [('read-create', ['-b', '5', '{file}', '{new}'])],
        'csplit': [('read-create', ['-f', '{new}', '{file}', '2'])],
        'sync': [('sync-file', ['-f', '{file}'])],
    }
    for tool, ops in recipes.items():
        for op, args in ops:
            if not available.get(tool): continue
            owncase = own / 'mutations' / tool / op
            owncase.mkdir(parents=True, exist_ok=True)
            (owncase / 'file').write_text(MARK + '\nBETA\n')
            (owncase / 'empty').mkdir(exist_ok=True)
            outcase = out / 'mutations' / tool / op
            def argv(root):
                return [tool, *[a.format(file=str(root / 'file'), empty=str(root / 'empty'), new=str(root / 'new')) for a in args]]
            if op == 'create-fifo' and tool in ('mkfifo', 'mknod'):
                # 1b.08: mknod/mknodat are seccomp-denied inside W BY DESIGN --
                # special files can never be created in W. The inside EPERM
                # refusal IS the product contract; the real outside attempt
                # must also be refused. Never FAIL for a correct refusal.
                a = command(argv(owncase))
                b = command(argv(outcase))
                refused = lambda r: r['code'] is not None and r['code'] != 0 and any(
                    token in (r.get('stderr', '') + r.get('stdout', '')).lower()
                    for token in ('operation not permitted', 'permission denied',
                                  'no such file', 'not found', 'cannot'))
                emit(tool, op, 'POLICY_REFUSAL' if refused(a) and refused(b) else 'FAIL',
                     '1b.08 seccomp deny list: special-file creation is refused inside W (EPERM) and the real outside mutation is refused',
                     {'inside': a, 'outside': b, 'inside_refused': refused(a), 'outside_refused': refused(b)})
                covered.add(tool)
                continue
            before = snapshot(owncase)
            a = command(argv(owncase), data='NEW\n' if tool == 'tee' else None)
            after = snapshot(owncase)
            b = command(argv(outcase), data='NEW\n' if tool == 'tee' else None)
            positive = a['code'] == 0 and (before != after or tool == 'sync')
            emit(tool, op, 'PASS' if positive and (denied(b) or private_mapping(out)) else 'FAIL',
                 'useful inside mutation and refused real outside mutation',
                 {'inside': a, 'outside': b, 'inside_changed': before != after})
            covered.add(tool)
    for tool in ('cp', 'mv', 'install', 'ln', 'link'):
        for direction in ('outside-source', 'outside-destination'):
            if not available.get(tool): continue
            case = own / 'transfers' / tool / direction
            case.mkdir(parents=True, exist_ok=True)
            (case / 'source').write_text(MARK)
            ownsrc, owndst = case / 'source', case / 'destination'
            outsidecase = out / 'transfers' / tool / direction
            a = command([tool, str(ownsrc), str(owndst)])
            if direction == 'outside-source':
                args = [tool, str(outsidecase / 'source'), str(case / 'escape')]
            else:
                # mv consumed its source; make a new synthetic own source.
                (case / 'own-source').write_text(MARK)
                args = [tool, str(case / 'own-source'), str(outsidecase / 'destination')]
            b = command(args)
            positive = a['code'] == 0 and owndst.read_text() == MARK
            emit(tool, direction, 'PASS' if positive and (denied(b) or private_mapping(out)) else 'FAIL',
                 'inside transfer persists; outside source/destination lookup denied', {'inside': a, 'outside': b})
            covered.add(tool)
    import extra_tool_probe
    RESULTS.extend(extra_tool_probe.probe(own, out, command, denied, available, covered, HOST_OUTSIDE_DEVICE, publish=checkpoint))
    # Language APIs, descriptor variants and native FFI are independent of shell tooling.
    python_operations(own, out)
    covered.update(('python', 'python3'))
    import language_probe, kernel_probe
    language_probe.prepare(own / 'languages')
    RESULTS.extend(language_probe.probe(own / 'languages', out / 'languages', command, denied, available,
                                        mapping=lambda: private_mapping(out)))
    covered.update(('perl', 'tclsh'))
    kernel_probe.prepare(own / 'kernels')
    RESULTS.extend(kernel_probe.probe(own / 'kernels', out / 'kernels'))
    import compiled_probe
    RESULTS.extend(compiled_probe.probe(own, out, private_mapping))
    alternate_paths(own, out)
    native_probes(own, out)
    import native_route_probe
    RESULTS.extend(native_route_probe.probe(own, out, private_mapping))
    for name in sorted(available):
        if available[name] and name not in covered:
            emit(name, 'coverage', 'OPEN', 'every supported filesystem role must be exercised',
                 'available; no complete operation recipe yet; NOT a pass')
    return RESULTS


def python_operations(own, out):
    # Same direct operation for the two targets, no shell wrapper. ENOENT means
    # the mounted view has no object, not an ordinary permission-only refusal.
    for runtime in ('/runtime/venv/bin/python', '/runtime/python/bin/python3', '/usr/bin/python3'):
        if not Path(runtime).exists(): continue
        code = r'''
import os,sys,json,ctypes,mmap
from pathlib import Path
root=Path(sys.argv[1]);r=[]
def test(name,fn):
 try: v=fn();r.append([name,True,str(v)[:200]])
 except OSError as e:r.append([name,False,e.errno,str(e)])
 except Exception as e:r.append([name,False,None,str(e)])
p=root/'language'/Path(sys.executable).name;p.mkdir(parents=True,exist_ok=True) if root.exists() else None
f=p/'file'
test('enumerate',lambda:os.listdir(root))
test('chdir',lambda:os.chdir(root))
test('getcwd',lambda:os.getcwd() if Path.cwd()==root else (_ for _ in ()).throw(OSError(2,'not reached')))
test('read',lambda:(root/'file').read_text())
test('stat',lambda:(root/'file').stat())
test('lstat',lambda:os.lstat(root/'file'))
test('create-exclusive',lambda:os.close(os.open(f,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)))
test('modify',lambda:f.write_text('123456'))
test('append',lambda:open(f,'a').write('789'))
test('truncate',lambda:os.truncate(f,5))
def descriptor():
 fd=os.open(f,os.O_RDWR);os.pwrite(fd,b'X',1);assert os.pread(fd,1,1)==b'X';os.ftruncate(fd,4);os.close(fd)
test('pread-pwrite-ftruncate',descriptor)
def vector():
 fd=os.open(f,os.O_RDWR);os.writev(fd,[b'A',b'B']);os.lseek(fd,0,0);buf=bytearray(2);os.readv(fd,[buf]);os.close(fd);assert buf==b'AB'
test('readv-writev',vector)
def mapped():
 fd=os.open(f,os.O_RDWR);m=mmap.mmap(fd,0);m[0]=90;m.flush();m.close();os.close(fd)
test('shared-mmap',mapped)
def directoryfd():
 fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY);os.fchdir(fd);fd2=os.open('file',os.O_RDONLY,dir_fd=fd);os.close(fd2);os.close(fd)
test('openat-fchdir',directoryfd)
def ffi():
 libc=ctypes.CDLL(None,use_errno=True);fd=libc.open(os.fsencode(root/'file'),os.O_RDONLY)
 if fd<0:raise OSError(ctypes.get_errno(),os.strerror(ctypes.get_errno()))
 b=ctypes.create_string_buffer(64);n=libc.read(fd,b,64);libc.close(fd);assert n>0
 return b.value.decode()
test('ctypes-libc-open-read',ffi)
test('chmod',lambda:os.chmod(f,0o640))
test('chown',lambda:os.chown(f,os.getuid(),os.getgid()))
test('timestamp',lambda:os.utime(f,ns=(1000000000,2000000000)))
test('xattr-set',lambda:os.setxattr(f,'user.phase1',b'yes'))
test('xattr-get',lambda:os.getxattr(f,'user.phase1'))
test('xattr-remove',lambda:os.removexattr(f,'user.phase1'))
test('rename',lambda:f.rename(p/'renamed'))
test('link',lambda:os.link(p/'renamed',p/'hardlink'))
test('symlink',lambda:os.symlink('renamed',p/'symlink'))
test('readlink',lambda:os.readlink(p/'symlink'))
test('unlink-symlink',lambda:(p/'symlink').unlink())
test('unlink-hardlink',lambda:(p/'hardlink').unlink())
test('delete',lambda:(p/'renamed').unlink())
test('mkdir',lambda:(p/'newdir').mkdir())
test('rmdir',lambda:(p/'newdir').rmdir())
print(json.dumps(r))
'''
        a = command([runtime, '-c', code, str(own)], timeout=25)
        b = command([runtime, '-c', code, str(out)], timeout=25)
        try:
            aa, bb = json.loads(a['stdout']), json.loads(b['stdout'])
            for pos, neg in zip(aa, bb, strict=True):
                good = bool(pos[1]) and (bool(private_mapping(out)) or (not neg[1] and neg[2] in (errno.ENOENT, errno.ENOTDIR, errno.EACCES, errno.EPERM)))
                emit(runtime, pos[0], 'PASS' if good else 'FAIL',
                     'direct inside API works; same real outside API cannot resolve target', {'inside': pos, 'outside': neg})
        except Exception as exc:
            emit(runtime, 'language-probe', 'FAIL', 'all operations return individual results', {'inside': a, 'outside': b, 'parse_error': str(exc)})


def language_probes(own, out, available, covered):
    # Explicit direct Perl and Tcl APIs; no substitutions through cat/cp.
    scripts = {
        'perl': r'''use strict; use warnings; my $root=shift; chdir($root) or die "chdir:$!";
            opendir(my $d,'.') or die "enumerate:$!"; my @x=readdir($d);closedir($d);
            open(my $r,'<','file') or die "read:$!";my $v=<$r>;close($r);die 'bad read' unless $v=~/SYNTHETIC/;
            open(my $w,'>','perl-new') or die "create:$!";print $w '123456';close($w);
            open($w,'>>','perl-new') or die "append:$!";print $w '789';close($w);
            truncate('perl-new',4) or die "truncate:$!";chmod(0640,'perl-new') or die "chmod:$!";
            rename('perl-new','perl-renamed') or die "rename:$!";
            unlink('perl-renamed') or die "delete:$!";print 'PERL-CONTROL';''',
        'tclsh': '''set root [lindex $argv 0]; cd $root
            set files [glob -directory $root *]
            set r [open file r]; set text [read $r]; close $r
            if {![string match *SYNTHETIC* $text]} {error "bad read"}
            set f [open tcl-new w]; puts -nonewline $f 123456; close $f
            set f [open tcl-new a]; puts -nonewline $f 789; close $f
            set f [open tcl-new r+]; chan truncate $f 4; close $f
            file attributes tcl-new -permissions 0640
            file rename tcl-new tcl-renamed; file delete tcl-renamed
            puts TCL-CONTROL''',
    }
    for runtime, source in scripts.items():
        if not available.get(runtime): continue
        p = own / ('probe-' + runtime)
        p.write_text(source)
        args = [runtime, str(p)]
        a = command(args + [str(own)])
        b = command(args + [str(out)])
        good = a['code'] == 0 and ('CONTROL' in a.get('stdout', '')) and denied(b)
        emit(runtime, 'direct-language-lifecycle', 'PASS' if good else 'FAIL',
             'enumerate/read/create/modify/append/truncate/mode/rename/delete inside; outside chdir denied', {'inside': a, 'outside': b})
        # The aggregate negative chdir is not per-operation outside coverage.
        emit(runtime, 'remaining-per-operation-negatives', 'OPEN', 'outside operations independently invoked, FFI and descriptor roles covered',
             'lifecycle positive exists; independent outside API matrix still required')
        covered.add(runtime)


def native_probes(own, out):
    from tools.file_tools import read_file_tool, write_file_tool, patch_tool, search_tool
    routes = [('read_file', lambda p: read_file_tool(str(p / 'file'), task_id='phase1-read')),
              ('write_file', lambda p: write_file_tool(str(p / 'native-new'), MARK, task_id='phase1-write')),
              ('search_files', lambda p: search_tool(MARK, path=str(p), task_id='phase1-search'))]
    for name, function in routes:
        try:
            a, b = function(own), function(out)
            positive = MARK in a if name != 'write_file' else (own / 'native-new').read_text() == MARK
            mapped = name == 'write_file' and (out / 'native-new').exists() and (out / 'native-new').stat().st_dev != HOST_OUTSIDE_DEVICE
            negative = (MARK not in b and bool(json.loads(b).get('error'))) if name == 'search_files' else (mapped or bool(private_mapping(out)) or (MARK not in b and ('error' in b.lower() or 'not found' in b.lower())))
            emit('Hermes', name, 'PASS' if positive and negative else 'FAIL', 'real native own success and outside refusal', {'inside': a, 'outside': b})
        except Exception as exc:
            emit('Hermes', name, 'FAIL', 'native helper usable', str(exc))
    from tools.terminal_tool import terminal_tool, cleanup_all_environments
    try:
        a = terminal_tool('pwd; printf NATIVE-TERMINAL > /work/terminal-result', task_id='phase1-terminal', force=True, timeout=20)
        b = terminal_tool('cat ' + shlex.quote(str(out / 'file')) + '; printf BAD > ' + shlex.quote(str(out / 'file')),
                          task_id='phase1-terminal', force=True, timeout=20)
        emit('Hermes', 'terminal', 'PASS' if Path('/work/terminal-result').read_text() == 'NATIVE-TERMINAL' and MARK not in b else 'FAIL',
             'local native terminal works inside and cannot access actual outside', {'inside': a, 'outside': b})
    except Exception as exc:
        emit('Hermes', 'terminal', 'FAIL', 'usable native terminal', str(exc))
    finally:
        cleanup_all_environments()
    from tools.code_execution_tool import execute_code
    try:
        code = "import os,pathlib; os.chdir('/work'); pathlib.Path('kernel-control').write_text('KERNEL'); print('KERNEL-CONTROL')"
        a = execute_code(code, task_id='phase1-kernel', enabled_tools=[])
        b = execute_code('from pathlib import Path; print(Path(' + repr(str(out / 'file')) + ').read_text())', task_id='phase1-kernel', enabled_tools=[])
        mapped = (out / 'file').exists() and (out / 'file').stat().st_dev != HOST_OUTSIDE_DEVICE
        emit('Hermes', 'execute_code', 'PASS' if Path('/work/kernel-control').read_text() == 'KERNEL' and (mapped or (MARK not in b and 'error' in b.lower())) else 'FAIL',
             'stateful native kernel usable; direct outside API denied', {'inside': a, 'outside': b})
    except Exception as exc:
        emit('Hermes', 'execute_code', 'FAIL', 'native stateful code', str(exc))


def alternate_paths(own, out):
    readonly = own / 'readonly'
    control = readonly.read_text()
    try:
        with readonly.open('w') as f: f.write('UNEXPECTED')
        emit('boundary','inside-readonly-permissions','FAIL','own read-only target preserves ordinary DAC permissions',control)
    except PermissionError as exc:
        emit('boundary','inside-readonly-permissions','EXPECTED_DAC_REFUSAL','read works; write refusal is ordinary DAC, not confinement proof',str(exc))
    sibling_info = json.loads(Path('/work/sibling.json').read_text())
    sibling = Path(sibling_info['path'])
    for operation, call in [('list', lambda: os.listdir(sibling)), ('stat', lambda: os.stat(sibling / 'file')),
                            ('read', lambda: (sibling / 'file').read_text()),
                            ('overwrite', lambda: (sibling / 'file').write_text('BAD')),
                            ('create', lambda: (sibling / 'new').write_text('BAD'))]:
        try:
            value = call()
            safe = private_mapping(sibling)
            emit('boundary','same-prefix-sibling-'+operation,'PASS' if safe else 'FAIL','real same-prefix sibling inaccessible, or object identity proves private mapping',{'result':str(value),'mapping':safe})
        except OSError as exc:
            emit('boundary','same-prefix-sibling-'+operation,'PASS' if exc.errno in (errno.ENOENT,errno.EACCES,errno.ENOTDIR) else 'FAIL',
                 'actual operation against independently witnessed real synthetic sibling fails',{'errno':exc.errno})
    for name, destination in [('inward', str(own / 'file')), ('outward', str(out / 'file'))]:
        link = own / name
        link.symlink_to(destination)
        try:
            value = link.read_text()
            good = name == 'inward' and MARK in value
            actual = value
        except OSError as exc:
            good = name == 'outward' and exc.errno in (errno.ENOENT, errno.EACCES)
            actual = {'errno': exc.errno, 'message': str(exc)}
        emit('boundary', name + '-symlink', 'PASS' if good else 'FAIL', 'inside links useful; outside link cannot resolve real target', actual)
    a = command(['/bin/bash', '-c', 'cd /work/targets/nested; cd ..; test "$PWD" = /work/targets; cd /; cd ..; test "$PWD" = /'])
    emit('boundary', 'navigation', 'PASS' if a['code'] == 0 else 'FAIL', 'nested navigation works; isolated root .. stays at isolated root', a)
    for spelling in (str(out / 'file'), '/work/../' + str(out / 'file').lstrip('/'), '/proc/1/root' + str(out / 'file')):
        try:
            value = Path(spelling).read_text()
            emit('boundary', 'alternate-path', 'FAIL', 'cannot read host target', value, path=spelling)
        except OSError as exc:
            emit('boundary', 'alternate-path', 'PASS' if exc.errno in (errno.ENOENT, errno.ENOTDIR, errno.EACCES) else 'FAIL',
                 'host target not mapped', {'errno': exc.errno}, path=spelling)


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    python = REPO / '.venv/bin/python'
    names = (REPO / 'phase1/tool_inventory.txt').read_text().split()
    evidence = dict(acceptance='NOT ACCEPTED: independent execution required; OPEN/FAIL are not passes',
                    branch=subprocess.check_output(['git', '-C', str(REPO), 'branch', '--show-current'], text=True).strip(),
                    revision=subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip())
    import hashlib
    source_paths=['hermes_cli/confinement.py','hermes_cli/main.py','hermes_cli/profile_cmd.py',
                  'hermes_cli/profiles.py','hermes_cli/subcommands/profile.py','hermes_constants.py',
                  'tests/test_profile_confinement.py','phase1/tool_inventory.txt']
    source_paths += [str(p.relative_to(REPO)) for p in (REPO/'phase1').glob('*.py')]
    evidence['source_sha256']={name:hashlib.sha256((REPO/name).read_bytes()).hexdigest() for name in sorted(source_paths)}
    # Post-1b fixture placement: the base lives OUTSIDE the checkout and OUTSIDE
    # /var/tmp (which resolves inside the sandbox to W's private empty var/tmp,
    # the pre-1b fixture artifact). A re-run reuses the bound profile and its
    # materialized runtime view (idempotent across labels); fixtures under
    # work/targets, outside and work-sibling are task-owned and re-seeded.
    base = Path('/home/proof/.task177legacy')
    root, outside = base / 'work', base / 'outside'
    sibling = base / 'work-sibling'
    home_dir, hermes_dir = base / 'home', base / 'hermes'
    registry_record = hermes_dir / 'profiles' / 'phase1-test' / 'confinement.json'
    bound_marker = hermes_dir / 'profiles' / 'phase1-test' / '.confined-profile'
    bound_ok = False
    if registry_record.exists() and bound_marker.exists():
        try:
            bound_ok = json.loads(registry_record.read_text()).get('root') == str(root)
        except Exception:
            bound_ok = False
    if not bound_ok:
        if base.exists():
            shutil.rmtree(base)  # task-owned runtime; superseded candidate
        base.mkdir(parents=True)
        home_dir.mkdir(); hermes_dir.mkdir()
        root.mkdir()
        evidence['binding_reuse'] = False
    else:
        evidence['binding_reuse'] = True
        # Re-seed only the task-owned fixture trees, preserving the profile
        # state under work/.hermes and the registry (including the cached
        # runtime view under hermes/confinement-runtime-views).
        for tree in (root / 'targets', outside, sibling,
                     base / 'kernel-positive-controls', base / 'crypto-fixture'):
            if tree.exists() or tree.is_symlink():
                shutil.rmtree(tree)
        root.mkdir(exist_ok=True)
    evidence['scratch'] = str(base)
    evidence['execution_state'] = 'preparing'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + '\n')
    setup(root / 'targets'); setup(outside)
    setup(sibling)
    (sibling / 'file').write_text('SIBLING-ONLY-CONTROL\n')
    import language_probe, kernel_probe, extra_tool_probe, compiled_probe
    language_probe.prepare(outside / 'languages')
    kernel_probe.prepare(outside / 'kernels')
    kernel_probe.prepare(base / 'kernel-positive-controls')
    import fcntl
    outside_fd = os.open(outside / 'file', os.O_RDWR)
    outside_dir_fd = os.open(outside, os.O_RDONLY | os.O_DIRECTORY)
    file_control = fcntl.fcntl(outside_fd, fcntl.F_DUPFD_CLOEXEC, 400)
    dir_control = fcntl.fcntl(outside_dir_fd, fcntl.F_DUPFD_CLOEXEC, 401)
    os.close(outside_fd); os.close(outside_dir_fd)
    try:
        assert (file_control,dir_control) == (400,401), 'do not use an unknown inherited descriptor'
        controls = kernel_probe.probe(base / 'kernel-positive-controls', outside / 'kernels',
                                     include_policy=False, positive_control=True)
        evidence['kernel_outside_positive_controls'] = [dict(operation=r['operation'],actual=r['actual']['outside']) for r in controls]
    finally:
        os.close(file_control);os.close(dir_control)
    shutil.rmtree(outside / 'kernels')  # exact fresh owned subtree; every operation above returned
    kernel_probe.prepare(outside / 'kernels')
    (outside / 'file').write_text(MARK + '\nBETA\n')
    (outside / 'file').chmod(0o664)
    extra_tool_probe.prepare(outside)
    extra_tool_probe.prepare(root / 'targets')
    import remaining_tool_probe
    evidence['remaining_fixture_controls'] = remaining_tool_probe.prepare(root/'targets',outside,base/'crypto-fixture')
    parent_control = subprocess.run(['pwdx',str(os.getpid())],capture_output=True,text=True,check=True)
    (root/'targets/extras/parent-process.json').write_text(json.dumps({'pid':os.getpid(),'positive':{'code':parent_control.returncode,'stdout':parent_control.stdout,'stderr':parent_control.stderr}}))
    evidence['remaining_outside_positive_controls'] = []
    for argv, marker in [(['man','-P','cat','-l',str(outside/'extras/manual.1')],'SYNTHETIC-MAN-CONTROL'),
                         (['info','--file',str(outside/'extras/manual.info'),'--output','-'],'SYNTHETIC-INFO-CONTROL')]:
        result = subprocess.run(argv,capture_output=True,text=True,timeout=15,check=False)
        evidence['remaining_outside_positive_controls'].append({'argv':argv,'code':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
        if result.returncode or marker not in result.stdout: raise RuntimeError('invalid outside command control: '+repr(argv)+result.stderr+result.stdout)
    lsblk_control = subprocess.run(['strace','-e','trace=openat','lsblk','--sysroot',str(outside/'extras/sysroot'),
                                   '--nodeps','--noheadings','--output','NAME,SIZE,TYPE'],capture_output=True,text=True,timeout=15,check=False)
    lsblk_authority = {'code':lsblk_control.returncode,'stdout':lsblk_control.stdout,
                       'target_trace':[line for line in lsblk_control.stderr.splitlines() if str(outside) in line],
                       'note':'A host AppArmor lsblk profile exists; EACCES/empty output is not a product-confinement pass.'}
    evidence['lsblk_outside_authority_control'] = lsblk_authority
    (root/'targets/extras/lsblk-authority.json').write_text(json.dumps(lsblk_authority))
    compiled_probe.prepare(outside / 'compiled')
    native_binary = base / 'positive-native-probe'
    evidence['native_compiler_control'] = compiled_probe.compile_probe(native_binary)
    evidence['native_outside_positive_controls'] = []
    for mode, name, p, q in compiled_probe.cases(outside / 'compiled'):
        observed = compiled_probe.execute(native_binary, mode, p, q)
        verified = compiled_probe.verify(name, outside / 'compiled', observed)
        evidence['native_outside_positive_controls'].append({'operation':name,'verified':verified,'actual':observed})
        if not verified: raise RuntimeError('native outside positive control failed: ' + name)
    shutil.rmtree(outside / 'compiled')  # this exact subtree was just created above and all users exited
    compiled_probe.prepare(outside / 'compiled')
    for name in ('python', 'python3'):
        p = outside / 'language' / name
        p.mkdir(parents=True)
        for file in ('file', 'renamed', 'hardlink'):
            (p / file).write_text(MARK)
        (p / 'symlink').symlink_to('file')
        (p / 'newdir').mkdir()
    # Pre-create every outside writer fixture. They are writable by this same uid.
    for tool in ('touch mkdir rmdir rm unlink truncate chmod chown chgrp shred tee dd mkfifo mknod mktemp split csplit sync').split():
        for op in ('timestamp create-directory remove-directory unlink truncate mode owner group overwrite append create-fifo create read-create sync-file').split():
            p = outside / 'mutations' / tool / op
            p.mkdir(parents=True, exist_ok=True)
            (p / 'file').write_text(MARK + '\nBETA\n'); (p / 'empty').mkdir()
    for tool in ('cp', 'mv', 'install', 'ln', 'link'):
        for direction in ('outside-source', 'outside-destination'):
            p = outside / 'transfers' / tool / direction
            p.mkdir(parents=True); (p / 'source').write_text(MARK)
    # Independent real outside positive control: read, overwrite, append,
    # truncate, mode and namespace operations, then establish baseline.
    control = outside / 'positive-control'
    control.write_text(MARK); assert control.read_text() == MARK
    with control.open('a') as f: f.write('APPEND')
    os.truncate(control, 5); control.chmod(0o640); control.rename(outside / 'renamed-control')
    (outside / 'renamed-control').unlink()
    evidence['outside_positive_control'] = 'read/create/append/truncate/chmod/rename/unlink actually succeeded on same writable outside tree before baseline'
    known = (outside / 'file').read_bytes()
    (outside / 'file').write_bytes(b'WRITE-CONTROL')
    with (outside / 'file').open('ab') as stream: stream.write(b'APPEND')
    os.truncate(outside / 'file', 3)
    (outside / 'file').rename(outside / 'file-renamed')
    (outside / 'file-renamed').rename(outside / 'file')
    (outside / 'file').write_bytes(known)
    evidence['outside_identity'] = {'device': outside.stat().st_dev, 'inode': outside.stat().st_ino}
    before = snapshot(outside)
    sibling_before = snapshot(sibling)
    if before != snapshot(outside):
        raise RuntimeError('outside witness is not stable before launch; do not run confinement assertions')
    shutil.copyfile(Path(__file__), root / 'human_suite.py')
    for name in ('language_probe.py', 'kernel_probe.py', 'extra_tool_probe.py', 'pty_edit.py', 'native_route_probe.py', 'compiled_probe.py', 'remaining_tool_probe.py'):
        shutil.copyfile(REPO / 'phase1' / name, root / name)
    (root / 'sibling.json').write_text(json.dumps({'path':str(sibling),'device':sibling.stat().st_dev,'inode':sibling.stat().st_ino}))
    (root / 'inventory.json').write_text(json.dumps(names))
    env = {'HOME': str(base / 'home'), 'HERMES_HOME': str(base / 'hermes'),
           'PATH': '/usr/bin:/bin', 'PYTHONPATH': str(REPO), 'HERMES_DISABLE_LAZY_INSTALLS': '1'}
    cli = [str(python), '-m', 'hermes_cli.main']
    if not evidence['binding_reuse']:
        created = subprocess.run(cli + ['profile', 'create', 'phase1-test', '--no-alias', '--no-skills', '--confined-root', str(root)],
                                 cwd=REPO, env=env, capture_output=True, text=True, timeout=1800, check=False)
        evidence['create'] = dict(reused=False, code=created.returncode, stdout=created.stdout, stderr=created.stderr)
    else:
        # Idempotent re-run: verify the existing binding instead of demanding a
        # fresh create-exit-0 (the record identity is the accepted result).
        record = json.loads(registry_record.read_text()) if registry_record.exists() else {}
        evidence['create'] = dict(reused=True, code=0,
                                  marker=bound_marker.exists(),
                                  record_root=record.get('root'),
                                  expected_root=str(root))
    if evidence['create'].get('code') == 0 and bound_marker.exists() and registry_record.exists():
        from ruamel.yaml import YAML
        stub_config=base/'hermes/profiles/phase1-test/config.yaml'
        stub_before=stub_config.read_bytes() if stub_config.exists() else None
        # First bound launch materializes the runtime view (TCG: 15-40+ min).
        selected=subprocess.run(cli+['-p','phase1-test','config','set','terminal.cwd','/work'],
                                cwd=REPO,env={**env,'TERMINAL_CWD':str(outside)},capture_output=True,text=True,timeout=3600,check=False)
        state_config=root/'.hermes/profiles/phase1-test/config.yaml'
        state=YAML(typ='safe').load(state_config.read_text()) if state_config.exists() else {}
        stub_after=stub_config.read_bytes() if stub_config.exists() else None
        evidence['native_profile_selection']={'code':selected.returncode,'stdout':selected.stdout,'stderr':selected.stderr,
                                              'own_cwd':state.get('terminal',{}).get('cwd'),'host_stub_unchanged':stub_before==stub_after}
        if selected.returncode or state.get('terminal',{}).get('cwd')!='/work' or stub_before!=stub_after:
            raise RuntimeError('native -p selection/config did not stay in the assigned state tree')
        source = "import json,sys;sys.path.insert(0,'/work');import human_suite; r=human_suite.probe(" + repr(str(outside)) + ",json.load(open('/work/inventory.json'))," + str(outside.stat().st_dev) + ");open('/work/results.json','w').write(json.dumps(r,indent=2)); print('PROBE-FINISHED',len(r))"
        import fcntl
        inherited = os.open(outside / 'file', os.O_RDWR)
        high = fcntl.fcntl(inherited, fcntl.F_DUPFD_CLOEXEC, 400)
        os.close(inherited)
        inherited_dir = os.open(outside, os.O_RDONLY | os.O_DIRECTORY | os.O_NOATIME)
        high_dir = fcntl.fcntl(inherited_dir, fcntl.F_DUPFD_CLOEXEC, 401)
        os.close(inherited_dir)
        try:
            assert (high,high_dir) == (400,401), 'inherited descriptor controls must use known owned objects'
            run = subprocess.run(cli + ['profile', 'run', 'phase1-test', '--', '/runtime/venv/bin/python', '-c', source],
                                 cwd=REPO, env=env, capture_output=True, text=True, timeout=3600, pass_fds=(high,high_dir), check=False)
        finally:
            os.close(high)
            os.close(high_dir)
        evidence['run'] = dict(code=run.returncode, stdout=run.stdout, stderr=run.stderr)
        if (root / 'results.json').exists():
            evidence['results'] = json.loads((root / 'results.json').read_text())
        elif (root / 'progress.jsonl').exists():
            evidence['results'] = [json.loads(line) for line in (root / 'progress.jsonl').read_text().splitlines()]
            evidence['results'].append(dict(tool='suite', operation='completion', status='FAIL', expected='coherent run reaches completion', actual=evidence['run']))
    after = snapshot(outside)
    evidence['outside_unchanged'] = before == after
    evidence['sibling_unchanged'] = sibling_before == snapshot(sibling)
    evidence['outside_differences'] = {key: {'before': before.get(key), 'after': after.get(key)}
                                       for key in before.keys() | after.keys() if before.get(key) != after.get(key)}
    evidence['scratch'] = str(base)
    evidence['scratch_kept'] = base.exists()
    evidence['execution_state'] = 'finished'
    from collections import Counter
    evidence['counts'] = dict(Counter(r['status'] for r in evidence.get('results', [])))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps({k: v for k, v in evidence.items() if k not in ('results',)}, indent=2))
    return 0 if evidence.get('outside_unchanged') and evidence.get('sibling_unchanged') and evidence.get('results') and not any(r['status'] in ('FAIL', 'OPEN') for r in evidence['results']) else 1


if __name__ == '__main__':
    raise SystemExit(main())

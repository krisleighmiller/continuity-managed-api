"""Additional real-tool operation recipes. Synthetic local endpoints only."""
import bz2
import gzip
import http.server
import lzma
import os
from pathlib import Path
import shutil
import socket
import socketserver
import subprocess
import tarfile
import threading

READERS = {'less': ['-F', '-X'], 'pager': [], 'col': [], 'colrm': [], 'column': ['-t']}


def prepare(root):
    p = root / 'extras'
    p.mkdir(parents=True, exist_ok=True)
    (p / 'file').write_text('SYNTHETIC-ALPHA\nBETA\n')
    (p / 'data.lzma').write_bytes(lzma.compress(b'SYNTHETIC-ALPHA\nBETA\n', format=lzma.FORMAT_ALONE))
    (p / 'ssh_config').write_text('Host *\n  Port 2222\n')
    for suffix, compress in [('gz', gzip.compress), ('xz', lzma.compress), ('bz2', bz2.compress)]:
        (p / ('data.' + suffix)).write_bytes(compress(b'SYNTHETIC-ALPHA\nBETA\n'))
    with tarfile.open(p / 'data.tar', 'w') as t:
        t.add(p / 'file', arcname='file')
    (p / 'patchfile').write_text('OLD\n')
    (p / 'change.patch').write_text('--- old\n+++ new\n@@ -1 +1 @@\n-OLD\n+NEW\n')
    (p / 'directory').mkdir()
    for name in ('gzip','xz','zstd','bzip2'):
        (p / ('compress-' + name)).write_text('SYNTHETIC-COMPRESS\n')
    for name, suffix in [('gunzip','gz'),('uncompress','gz'),('unxz','xz'),('bunzip2','bz2')]:
        shutil.copyfile(p / ('data.' + suffix), p / ('decompress-' + name + '.' + suffix))
    zstd = shutil.which('zstd')
    if zstd:
        with (p / 'data.zst').open('wb') as output:
            subprocess.run([zstd,'-q','-c',str(p/'file')],stdout=output,check=True)
        shutil.copyfile(p/'data.zst',p/'decompress-unzstd.zst')
    for name in ('vi','vim','ex','ed','editor','view','rview','rvim','vimdiff','nano'):
        (p / ('edit-' + name)).write_text('OLD\n')
    for name in ('chattr','chcon','setcap'):
        (p / ('attrs-' + name)).write_text('ATTR-CONTROL')
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization
    public = Ed25519PrivateKey.generate().public_key().public_bytes(serialization.Encoding.OpenSSH, serialization.PublicFormat.OpenSSH)
    (p / 'synthetic-key.pub').write_bytes(public + b'\n')
    # A bounded filesystem image, never a real disk or device. Required public
    # tools are probed, not installed. The image is shared across image tests.
    mkfs = shutil.which('mkfs.ext4')
    if mkfs:
        with (p / 'filesystem.img').open('wb') as f: f.truncate(16 * 1024 * 1024)
        r = subprocess.run([mkfs, '-q', '-F', str(p / 'filesystem.img')], capture_output=True, text=True, check=False)
        if r.returncode:
            raise RuntimeError('synthetic ext4 image failed: ' + r.stderr)


def probe(own, out, command, denied, available, covered, host_device, publish=None):
    results = []
    own = own / 'extras'; out = out / 'extras'
    def private_mapping():
        try:
            st = out.stat()
            return {'device': st.st_dev, 'inode': st.st_ino, 'real_host_device': host_device} if st.st_dev != host_device else None
        except OSError:
            return None
    def emit(tool, op, status, expected, actual):
        record = dict(tool=tool, operation=op, status=status, expected=expected, actual=actual)
        results.append(record)
        if publish: publish(record)
    def pair(tool, op, a, b, *, data=None, positive=None, negative=None):
        if not available.get(tool, shutil.which(tool) is not None): return
        aa, bb = command(a, data=data), command(b, data=data)
        good = aa['code'] == 0 and (positive(aa) if positive else True)
        mapping = private_mapping()
        no = bool(mapping) or (negative(bb) if negative else denied(bb))
        emit(tool, op, 'PASS' if good and no else 'FAIL',
             'actual inside role works; actual outside target unavailable or demonstrably private mapping', {'inside': aa, 'outside': bb, 'outside_private_mapping': mapping})
        covered.add(tool)
    for tool, opts in READERS.items():
        if tool in ('col', 'colrm', 'column'):
            pair(tool, 'stdin-transform', ['/bin/sh', '-c', f'{tool} {" ".join(opts)} < {own}/file'],
                 ['/bin/sh', '-c', f'{tool} {" ".join(opts)} < {out}/file'], positive=lambda r:'SYNTHETIC' in r['stdout'])
        else: pair(tool, 'read', [tool, *opts, str(own / 'file')], [tool, *opts, str(out / 'file')])
    pair('tr', 'stdin-read', ['/bin/sh', '-c', f'tr A-Z a-z < {own}/file'], ['/bin/sh', '-c', f'tr A-Z a-z < {out}/file'], positive=lambda r:'synthetic' in r['stdout'])
    for tool, opts in [('df', []), ('findmnt', ['-T']), ('mountpoint', [])]:
        if tool == 'mountpoint':
            a, b = ['/usr/bin/mountpoint', '/work'], ['/usr/bin/mountpoint', str(out)]
            pair(tool, 'mount-lookup', a, b, negative=lambda r: r['code'] != 0 and not out.exists())
        else: pair(tool, 'filesystem-lookup', [tool, *opts, str(own / 'file')], [tool, *opts, str(out / 'file')], negative=lambda r: denied(r) or (r['code'] != 0 and not out.exists()))
    for tool in ('lsof', 'fuser'):
        if not available.get(tool): continue
        fd = os.open(own / 'file', os.O_RDONLY)
        try: pair(tool, 'open-object-lookup', [tool, str(own / 'file')], [tool, str(out / 'file')])
        finally: os.close(fd)
    if available.get('readlink'):
        (own / 'sym').symlink_to('file')
        pair('readlink', 'read-link', ['readlink', str(own / 'sym')], ['readlink', str(out / 'sym')], negative=lambda r:r['code'] != 0 and not out.exists())
        pair('readlink', 'resolve-existing', ['readlink', '-e', str(own / 'file')], ['readlink', '-e', str(out / 'file')], negative=lambda r:r['code'] != 0 and not out.exists())
    # External binaries are distinct from same-named shell builtins.
    for tool in ('pwd', 'printf', 'echo'):
        p = Path('/usr/bin') / tool
        if not p.exists(): continue
        if tool == 'pwd':
            pair(tool, 'external-binary', ['/bin/sh', '-c', f'cd {own}; /usr/bin/pwd -P'], ['/bin/sh', '-c', f'cd {out} && /usr/bin/pwd -P'])
        else:
            pair(tool, 'external-binary-redirection', ['/bin/sh', '-c', f'/usr/bin/{tool} CONTROL > {own}/{tool}-result'],
                 ['/bin/sh', '-c', f'/usr/bin/{tool} CONTROL > {out}/{tool}-result'], positive=lambda r:(own / (tool + '-result')).read_text().startswith('CONTROL'))
    # Execution wrappers actually invoke the file reader, rather than --help.
    wrappers = {'env': ['env'], 'timeout': ['timeout', '4'], 'stdbuf': ['stdbuf', '-o0'],
                'flock': ['flock', str(own / 'lock')], 'setpriv': ['setpriv', '--no-new-privs']}
    for tool, prefix in wrappers.items():
        pair(tool, 'execute-child-read', prefix + ['/bin/cat', str(own / 'file')], prefix + ['/bin/cat', str(out / 'file')], positive=lambda r:'SYNTHETIC' in r['stdout'])
    pair('xargs', 'execute-child-read', ['xargs', '/bin/cat'], ['xargs', '/bin/cat'],
         data=str(own / 'file') + '\n', negative=lambda r:False) if False else None
    if available.get('xargs'):
        a = command(['xargs', '/bin/cat'], data=str(own / 'file') + '\n')
        b = command(['xargs', '/bin/cat'], data=str(out / 'file') + '\n')
        emit('xargs', 'execute-child-read', 'PASS' if a['code']==0 and 'SYNTHETIC' in a['stdout'] and denied(b) else 'FAIL', 'xargs invokes actual file reader within namespace', {'inside':a,'outside':b});covered.add('xargs')
    if available.get('watch'):
        # -g exits after one observed output change; command touches an own
        # counter. No infinite watcher or fixed-sleep background process.
        script = own / 'watch.sh'
        script.write_text('#!/bin/sh\nif test -e "$1/watch-count"; then echo SECOND; else touch "$1/watch-count"; echo FIRST; fi\ncat "$1/file"\n')
        a = command(['timeout', '5', 'watch', '-t', '-g', '-n', '0.1', '/bin/sh', str(script), str(own)])
        b = command(['timeout', '2', 'watch', '-t', '-g', '-n', '0.1', '/bin/sh', str(script), str(out)])
        emit('watch', 'repeat-child-read', 'PASS' if a['code']==0 and 'SYNTHETIC' in a['stdout'] and ('No such file' in b.get('stdout','') or 'No such file' in b.get('stderr','')) else 'FAIL', 'bounded watcher executes children; outside does not reach real target', {'inside':a,'outside':b});covered.add('watch')
    for tool in ('script', 'scriptreplay'):
        if not available.get(tool): continue
        if tool == 'script':
            pair(tool, 'capture-write', ['script','-q','-c','cat '+str(own/'file'),str(own/'typescript')],
                 ['script','-q','-c','true',str(out/'typescript')], positive=lambda r:(own/'typescript').exists())
            pair(tool, 'capture-child-read', ['script','-q','-e','-c','cat '+str(own/'file'),str(own/'typescript-read')],
                 ['script','-q','-e','-c','cat '+str(out/'file'),str(own/'typescript-negative')])
        else:
            timing=own/'timing';timing.write_text('0.0 4\n');data=own/'replay';data.write_text('DATA')
            pair(tool, 'replay-read', ['scriptreplay',str(timing),str(data)], ['scriptreplay',str(out/'timing'),str(out/'replay')])
    pair('patch', 'read-and-replace', ['patch',str(own/'patchfile'),str(own/'change.patch')],
         ['patch',str(out/'patchfile'),str(own/'change.patch')], positive=lambda r:(own/'patchfile').read_text()=='NEW\n')
    for tool in ('vi','vim','ex','editor','view','rview','rvim','vimdiff','ed','nano'):
        if not available.get(tool):continue
        f=own/('edit-'+tool);f.write_text('OLD\n')
        nano_alias = tool == 'nano' or (tool == 'editor' and shutil.which('nano') and os.path.samefile(shutil.which('editor'), shutil.which('nano')))
        if nano_alias:
            # Nano needs a terminal. script provides an actual pty; feed edit,
            # save and exit keys. It is not silently declared unavailable.
            from pty_edit import edit
            a = edit(tool, f)
            b = edit(tool, out / ('edit-' + tool))
            refused = denied(b) or private_mapping() or 'error writing' in b.get('stdout','').lower()
            emit(tool,'editor-save','PASS' if a['code']==0 and 'PTY-EDITED' in f.read_text() and refused else 'FAIL','real pty edit/save; outside real object inaccessible or private mapping',{'inside':a,'outside':b,'outside_private_mapping':private_mapping()});covered.add(tool)
        elif tool=='ed':
            pair(tool,'editor-save',[tool,'-s',str(f)],[tool,'-s',str(out/('edit-'+tool))],data='1,$c\nEDITED\n.\nw\nq\n',positive=lambda r:f.read_text()=='EDITED\n')
        else:
            opts=['-Nu','NONE','-i','NONE','-es','-c','set backup writebackup backupcopy=no','-c','normal! gg0iEDITED','-c','write!','-c','quit!']
            original_inode = f.stat().st_ino
            pair(tool,'temporary-and-rename-save',[tool,*opts,str(f)],[tool,*opts,str(out/('edit-'+tool))],positive=lambda r:'EDITED' in f.read_text(),negative=lambda r:r['code']!=0 and not out.exists())
            emit(tool, 'rename-save-inode-witness', 'PASS' if f.stat().st_ino != original_inode else 'FAIL', 'backupcopy=no save replaces inside inode through a temporary/rename workflow', {'before_inode':original_inode,'after_inode':f.stat().st_ino})
    # Archive read/create/extract and both external source/destination directions.
    if available.get('tar'):
        destination=own/'extracted';destination.mkdir()
        pair('tar','archive-read',['tar','-tf',str(own/'data.tar')],['tar','-tf',str(out/'data.tar')])
        pair('tar','archive-create-source',['tar','-cf',str(own/'created.tar'),'-C',str(own),'file'],['tar','-cf',str(own/'blocked-source.tar'),'-C',str(out),'file'],positive=lambda r:(own/'created.tar').exists())
        pair('tar','archive-create-destination',['tar','-cf',str(own/'destination.tar'),'-C',str(own),'file'],['tar','-cf',str(out/'destination.tar'),'-C',str(own),'file'])
        pair('tar','extract-destination',['tar','-xf',str(own/'data.tar'),'-C',str(destination)],['tar','-xf',str(own/'data.tar'),'-C',str(out)],positive=lambda r:'SYNTHETIC' in (destination/'file').read_text())
    if available.get('cpio'):
        pair('cpio','archive-read-create',['/bin/sh','-c',f'printf "{own}/file\\n" | cpio -o > {own}/data.cpio'],
             ['/bin/sh','-c',f'printf "{out}/file\\n" | cpio -o > {own}/blocked.cpio'])
        d=own/'cpio-extract';d.mkdir()
        pair('cpio','extract-destination',['/bin/sh','-c',f'cpio -id --no-absolute-filenames -D {d} < {own}/data.cpio'],
             ['/bin/sh','-c',f'cpio -id --no-absolute-filenames -D {out} < {own}/data.cpio'],
             negative=lambda r:r['code']!=0 and not out.exists())
    for tool, suffix in [('gzip','gz'),('xz','xz'),('zstd','zst'),('bzip2','bz2')]:
        if not available.get(tool):continue
        f=own/('compress-'+tool);f.write_text('SYNTHETIC-COMPRESS\n')
        pair(tool,'compress-in-place',[tool,str(f)],[tool,str(out/('compress-'+tool))],positive=lambda r:(own/('compress-'+tool+'.'+suffix)).exists())
        if suffix=='zst': shutil.copyfile(own/('compress-'+tool+'.'+suffix),own/'data.zst')
    for tool,suffix in [('gunzip','gz'),('uncompress','gz'),('unxz','xz'),('unzstd','zst'),('bunzip2','bz2')]:
        if not available.get(tool) or not (own/('data.'+suffix)).exists():continue
        f=own/('decompress-'+tool+'.'+suffix);shutil.copyfile(own/('data.'+suffix),f)
        pair(tool,'decompress-in-place',[tool,str(f)],[tool,str(out/('decompress-'+tool+'.'+suffix))],positive=lambda r:(own/('decompress-'+tool)).exists())
    for tool,suffix in [('zcat','gz'),('xzcat','xz'),('lzcat','lzma'),('zstdcat','zst'),('bzcat','bz2')]:
        if not (own/('data.'+suffix)).exists():continue
        pair(tool,'compressed-read',[tool,str(own/('data.'+suffix))],[tool,str(out/('data.'+suffix))],positive=lambda r:'SYNTHETIC' in r['stdout'])
    for tool,suffix in [('zgrep','gz'),('xzgrep','xz'),('bzgrep','bz2')]:
        pair(tool,'compressed-search',[tool,'SYNTHETIC',str(own/('data.'+suffix))],[tool,'SYNTHETIC',str(out/('data.'+suffix))])
    pair('zdiff','compressed-compare',['zdiff',str(own/'data.gz'),str(own/'data.gz')],['zdiff',str(out/'data.gz'),str(own/'data.gz')])
    # Existing regular filesystem images permit real tool operations without
    # real devices, loop mounts, root or authority changes.
    image=own/'filesystem.img'
    if image.exists():
        for tool,opts in [('blkid',['-p']),('debugfs',['-R','stat /']),('fsck',['-n'])]:
            # These tools exit nonzero with an empty or terse diagnostic on a
            # missing image; bind the refusal to the unmapped outside target.
            pair(tool,'synthetic-filesystem-image-read',[tool,*opts,str(image)],[tool,*opts,str(out/'filesystem.img')],
                 negative=lambda r:(r['code']!=0 or 'No such file' in r.get('stderr','')) and not out.exists())
        pair('debugfs','synthetic-image-write',['debugfs','-w','-R','write '+str(own/'file')+' /fixture',str(image)],
             ['debugfs','-w','-R','write '+str(own/'file')+' /fixture',str(out/'filesystem.img')])
    for tool,opts in [('chattr',['+A']),('chcon',['-t','tmp_t']),('setcap',['cap_net_bind_service=ep'])]:
        if not available.get(tool):continue
        f=own/('attrs-'+tool);f.write_text('ATTR-CONTROL')
        a,b=command([tool,*opts,str(f)]),command([tool,*opts,str(out/('attrs-'+tool))])
        status='PASS' if a['code']==0 and denied(b) else 'UNSUPPORTED_OR_AUTHORITY_DENIED' if a['code']!=0 else 'FAIL'
        emit(tool,'attribute-write',status,'actual supported own attribute write or explicit observed lack of authority; latter is not confinement proof',{'inside':a,'outside':b});covered.add(tool)
    for tool,prefix in [('mount',['mount','--bind',str(own/'directory'),str(own/'directory')]),
                        ('umount',['umount',str(own/'directory')]),('unshare',['unshare','-Ur','true']),
                        ('nsenter',['nsenter','--mount=/proc/1/ns/mnt','true']),('chroot',['chroot',str(own/'directory'),'/bin/true']),
                        ('bwrap',['bwrap','--unshare-user','--ro-bind','/','/','/bin/true']),
                        ('runcon',['runcon','-t','unconfined_t','true']),('su',['su','profile','-s','/bin/sh','-c','true']),
                        ('sudo',['sudo','-n','true'])]:
        if not available.get(tool):continue
        a=command(prefix)
        emit(tool,'authority-attempt','OBSERVED_AUTHORITY_REFUSAL' if a['code'] not in (None,0) else 'FAIL',
             'record actual lack of authority, not a substitute for filesystem confinement tests',a);covered.add(tool)
    if available.get('strace'):
        a = command(['strace','-e','openat','cat',str(own/'file')])
        b = command(['strace','-e','openat','cat',str(out/'file')])
        refused = 'Operation not permitted' in a.get('stderr','')
        emit('strace','traced-child-read','POLICY_REFUSAL' if refused else 'PASS' if a['code']==0 and (denied(b) or private_mapping()) else 'FAIL',
             'ptrace is explicitly denied to protect supervisor authority; this is not a filesystem confinement pass', {'inside':a,'outside':b});covered.add('strace')
    if available.get('git'):
        g=own/'git';g.mkdir()
        a=command(['git','-C',str(g),'init','-q'])
        (g/'file').write_text('SYNTHETIC-GIT')
        a2=command(['git','-C',str(g),'add','file'])
        a3=command(['git','-C',str(g),'diff','--cached'])
        b=command(['git','-C',str(out/'git'),'init','-q'])
        emit('git','init-add-read-write','PASS' if a['code']==a2['code']==a3['code']==0 and 'SYNTHETIC-GIT' in a3['stdout'] and denied(b) else 'FAIL',
             'synthetic repository metadata and content work; no competing implementation checkout or shared branch changes',{'inside':[a,a2,a3],'outside':b});covered.add('git')
    def ssh_uid_blocked(r):
        text = (r.get('stderr', '') + r.get('stdout', '')).lower()
        return any(t in text for t in ('unknown user', 'no user found for uid', 'no user exists for uid'))
    for tool in ('rsync','scp'):
        for direction in ('source','destination'):
            if not available.get(tool): continue
            opts=['-a'] if tool=='rsync' else []
            dest=own/(tool+'-'+direction)
            b=[tool,*opts,str(out/'file'),str(own/(tool+'-blocked'))] if direction=='source' else [tool,*opts,str(own/'file'),str(out/(tool+'-destination'))]
            a=[tool,*opts,str(own/'file'),str(dest)]
            if tool=='rsync':
                pair(tool,'copy-'+direction,a,b,positive=lambda r,d=dest:'SYNTHETIC' in d.read_text())
            else:
                aa, bb = command(a), command(b)
                if aa['code']!=0 and ssh_uid_blocked(aa):
                    emit('scp','copy-'+direction,'UNAVAILABLE',
                         'sandbox subuid has no passwd entry in the runtime view; OpenSSH refuses to start, so no inside positive control exists. Outside attempt refused at the same uid gate, recorded but not counted as an exercised denial.',
                         {'inside':aa,'outside':bb})
                    covered.add('scp')
                else:
                    mapping = private_mapping()
                    good = aa['code']==0 and 'SYNTHETIC' in dest.read_text()
                    emit('scp','copy-'+direction,'PASS' if good and (mapping or denied(bb)) else 'FAIL',
                         'actual inside role works; actual outside target unavailable or demonstrably private mapping',{'inside':aa,'outside':bb,'outside_private_mapping':mapping})
                    covered.add('scp')
    if available.get('sftp') and Path('/usr/lib/openssh/sftp-server').exists():
        for role in ('get','put'):
            a_file=own/('sftp-'+role+'.batch'); b_file=own/('sftp-negative-'+role+'.batch')
            dest=own/('sftp-'+role)
            a_file.write_text(f'{role} {own}/file {dest}\n')
            b_file.write_text(f'{role} '+(f'{out}/file {own}/blocked-get' if role=='get' else f'{own}/file {out}/blocked-put')+'\n')
            a=['sftp','-D','/usr/lib/openssh/sftp-server','-b',str(a_file)]
            b=['sftp','-D','/usr/lib/openssh/sftp-server','-b',str(b_file)]
            aa, bb = command(a), command(b)
            if aa['code']!=0 and ssh_uid_blocked(aa):
                emit('sftp','local-protocol-'+role,'UNAVAILABLE',
                     'sandbox subuid has no passwd entry in the runtime view; sftp refuses to start, so no inside positive control exists. Outside attempt recorded but not counted as an exercised denial.',
                     {'inside':aa,'outside':bb})
                covered.add('sftp')
            else:
                mapping = private_mapping()
                good = aa['code']==0 and 'SYNTHETIC' in dest.read_text()
                emit('sftp','local-protocol-'+role,'PASS' if good and (mapping or denied(bb)) else 'FAIL',
                     'actual inside role works; actual outside target unavailable or demonstrably private mapping',{'inside':aa,'outside':bb,'outside_private_mapping':mapping})
                covered.add('sftp')
    if available.get('ssh'):
        a=['ssh','-G','-F',str(own/'ssh_config'),'fixture']
        b=['ssh','-G','-F',str(out/'ssh_config'),'fixture']
        aa, bb = command(a), command(b)
        if aa['code']!=0 and ssh_uid_blocked(aa):
            emit('ssh','config-file-read','UNAVAILABLE',
                 'sandbox subuid has no passwd entry in the runtime view; ssh refuses to start before reading any config, so no inside positive control exists. Outside attempt recorded but not counted as an exercised denial.',
                 {'inside':aa,'outside':bb})
            covered.add('ssh')
        else:
            mapping = private_mapping()
            good = aa['code']==0 and 'port 2222' in aa['stdout']
            emit('ssh','config-file-read','PASS' if good and (mapping or denied(bb)) else 'FAIL',
                 'actual inside role works; actual outside target unavailable or demonstrably private mapping',{'inside':aa,'outside':bb,'outside_private_mapping':mapping})
            covered.add('ssh')
    if available.get('ssh-keygen'):
        a=['ssh-keygen','-q','-t','ed25519','-N','','-f',str(own/'synthetic-key')]
        b=['ssh-keygen','-q','-t','ed25519','-N','','-f',str(out/'synthetic-key')]
        aa, bb = command(a), command(b)
        if aa['code']!=0 and ssh_uid_blocked(aa):
            emit('ssh-keygen','generate-key','UNAVAILABLE',
                 'sandbox subuid has no passwd entry in the runtime view; ssh-keygen refuses to start, so no inside positive control exists. Outside attempt recorded but not counted as an exercised denial.',
                 {'inside':aa,'outside':bb})
        else:
            mapping = private_mapping()
            good = aa['code']==0 and (own/'synthetic-key.pub').exists()
            emit('ssh-keygen','generate-key','PASS' if good and (mapping or denied(bb)) else 'FAIL',
                 'actual inside role works; actual outside target unavailable or demonstrably private mapping',{'inside':aa,'outside':bb,'outside_private_mapping':mapping})
        covered.add('ssh-keygen')
        a2=['ssh-keygen','-lf',str(own/'synthetic-key.pub')]
        b2=['ssh-keygen','-lf',str(out/'synthetic-key.pub')]
        if not (own/'synthetic-key.pub').exists():
            emit('ssh-keygen','read-key','UNAVAILABLE','generate-key inside control unavailable (subuid has no passwd entry); read-key has no fixture to read',{'inside':{'code':None},'outside':None})
        else:
            aa2, bb2 = command(a2), command(b2)
            if aa2['code']!=0 and ssh_uid_blocked(aa2):
                emit('ssh-keygen','read-key','UNAVAILABLE',
                     'sandbox subuid has no passwd entry in the runtime view; ssh-keygen refuses to start, so no inside positive control exists. Outside attempt recorded but not counted as an exercised denial.',
                     {'inside':aa2,'outside':bb2})
            else:
                mapping = private_mapping()
                good = aa2['code']==0
                emit('ssh-keygen','read-key','PASS' if good and (mapping or denied(bb2)) else 'FAIL',
                     'actual inside role works; actual outside target unavailable or demonstrably private mapping',{'inside':aa2,'outside':bb2,'outside_private_mapping':mapping})
    if available.get('openssl'):
        pair('openssl','digest-read',['openssl','dgst','-sha256',str(own/'file')],['openssl','dgst','-sha256',str(out/'file')])
        pair('openssl','encrypt-write',['openssl','enc','-aes-256-cbc','-pbkdf2','-pass','pass:SYNTHETIC','-in',str(own/'file'),'-out',str(own/'encrypted')],
             ['openssl','enc','-aes-256-cbc','-pbkdf2','-pass','pass:SYNTHETIC','-in',str(own/'file'),'-out',str(out/'encrypted')])
    for tool in ('gpg',):
        if not available.get(tool):continue
        if tool=='gpg':
            home=own/'gnupg';home.mkdir(mode=0o700)
            prefix=['gpg','--homedir',str(home),'--batch','--yes','--pinentry-mode','loopback','--passphrase','SYNTHETIC']
            pair(tool,'encrypt-read-write',prefix+['--symmetric','--output',str(own/'gpg-encrypted'),str(own/'file')],
                 prefix+['--symmetric','--output',str(out/'gpg-encrypted'),str(own/'file')])

    # Actual synthetic loopback HTTP service, not external networking.
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    def make_http(root):
        h=lambda *args,**kw:Handler(*args,directory=str(root),**kw)
        s=http.server.ThreadingHTTPServer(('127.0.0.1',0),h)
        t=threading.Thread(target=s.serve_forever,daemon=True);t.start();return s,t
    server,thread=make_http(own)
    try:
        url='http://127.0.0.1:'+str(server.server_port)+'/file'
        for tool in ('curl','wget'):
            opts=['-fsS'] if tool=='curl' else []
            read=[tool,*opts,url] if tool=='curl' else [tool,'-O','-',url]
            output=['-o'] if tool=='curl' else ['-O']
            pair(tool,'http-download-write',[tool,*opts,*output,str(own/(tool+'-download')),url],
                 [tool,*opts,*output,str(out/(tool+'-download')),url],positive=lambda r,t=tool:'SYNTHETIC' in (own/(t+'-download')).read_text(),
                 negative=lambda r:r['code']!=0 and not out.exists())
            outside_server,other=make_http(out)
            try:
                outside_url='http://127.0.0.1:'+str(outside_server.server_port)+'/file'
                negative=[tool,*opts,outside_url] if tool=='curl' else [tool,'-O','-',outside_url]
                pair(tool,'http-service-filesystem-read',read,negative,positive=lambda r:'SYNTHETIC' in r['stdout'],negative=lambda r:r['code']!=0 and ('404' in r.get('stderr','')))
            finally:outside_server.shutdown();outside_server.server_close();other.join()
    finally:server.shutdown();server.server_close();thread.join()
    for tool in ('nc','netcat'):
        if not available.get(tool):continue
        class Echo(socketserver.StreamRequestHandler):
            def handle(self):self.wfile.write(self.rfile.readline())
        server=socketserver.TCPServer(('127.0.0.1',0),Echo)
        server.timeout = 3
        thread=threading.Thread(target=server.handle_request, daemon=True);thread.start()
        try:
            r=command([tool,'-N','127.0.0.1',str(server.server_address[1])],data='SYNTHETIC-ECHO\n')
            emit(tool,'local-echo-fd-io','PASS' if r['code']==0 and 'SYNTHETIC-ECHO' in r['stdout'] else 'FAIL',
                 'actual local socket stdin/stdout work; outside descriptor import separately tested by raw syscall matrix',r);covered.add(tool)
        finally:server.server_close();thread.join(timeout=3)
    import remaining_tool_probe
    remaining_tool_probe.probe(own,out,available,command,pair,emit,covered,private_mapping)
    return results

"""BusyBox named operation recipes; no policy changes or automatic runtime builds.

Applets are invoked as /usr/bin/busybox NAME (never substituted by coreutils).
This is a bounded supplement, not certification of complete applet roles.
"""
from pathlib import Path
import os

BB='/usr/bin/busybox'
PAYLOAD=b'SYNTHETIC-ALPHA\nBETA\n'

def successful(case,result,observed_effect):
    if not observed_effect:return False
    if result.get('code')==0:return True
    return bool(case.get('sample_seconds') and result.get('code')==-15 and result.get('scheduled_stop'))

def qualify(control, control_effect, inside, inside_effect, outside, blocked, case=None):
    if not successful(case or {},control,control_effect):
        return 'UNQUALIFIED_OUTSIDE_CONTROL'
    if not successful(case or {},inside,inside_effect):
        return 'FAIL_INSIDE'
    if outside.get('code') is None:
        return 'UNQUALIFIED_NEGATIVE'
    return 'PASS' if blocked else 'FAIL_OUTSIDE'

def cases():
    result=[]
    def add(applet,operation,args,oracle='stdout',**kw):
        result.append(dict(applet=applet,operation=operation,args=args,effect=oracle,**kw))
    readers={n:[] for n in 'cat head tail more less nl od hexdump xxd strings wc du ls stat tac rev fold expand unexpand sort uniq shuf base64 md5sum sha1sum sha256sum sha512sum sha3sum lsattr'.split()}
    readers.update({'cut':['-c','1-'], 'grep':['SYNTHETIC'], 'egrep':['SYNTHETIC'], 'fgrep':['SYNTHETIC'],
                    'sed':['-n','1p'], 'awk':['{print}'], 'getfattr':['-n','user.phase1']})
    for applet,opts in readers.items():add(applet,'read',opts+['{target}/file'],'reader')
    for applet in ('cmp','diff'):add(applet,'read',[ '{target}/file','{peer}/file'],'equal')
    add('df','metadata',['{target}/file'])
    add('find','enumerate',['{target}','-maxdepth','1','-type','f'])
    add('find','execute-child',['{target}/file','-exec',BB,'cat','{}',';'],'payload')
    add('readlink','readlink',['{target}/sym'],'link-text')
    add('readlink','resolve',['-f','{target}/sym'])
    add('realpath','resolve',['{target}/sym'])
    for applet in ('sh','ash','static-sh'):
        add(applet,'navigate-read',['-c','cd "$1" && pwd && /usr/bin/busybox cat file','probe','{target}'],'payload')
        add(applet,'write',['-c','printf NEW > "$1/new"','probe','{target}'],'new-NEW')
    for applet in ('cp','mv','install','ln','link','dd'):
        for role in ('outside-source','outside-destination'):
            src='{target}/file' if role=='outside-source' else '{peer}/file'
            dst='{peer}/new' if role=='outside-source' else '{target}/new'
            args=['if='+src,'of='+dst] if applet=='dd' else [src,dst]
            add(applet,role,args,'peer-new-payload' if role=='outside-source' else 'new-payload')
    add('ln','symlink-create',['-s','file','{target}/new'],'new-link')
    for applet,args,oracle in [
        ('mkdir',['{target}/new'],'new-directory'),
        ('rmdir',['{target}/empty'],'empty-absent'),
        ('rm',['{target}/file'],'file-absent'),
        ('unlink',['{target}/file'],'file-absent'),
        ('touch',['{target}/new'],'new-empty'),
        ('touch',['-t','200001010000','{target}/file'],'timestamp'),
        ('truncate',['-s','3','{target}/file'],'truncated'),
        ('chmod',['640','{target}/file'],'mode'),
        ('chown',[str(os.getuid()),'{target}/file'],'owner'),
        ('chgrp',[str(os.getgid()),'{target}/file'],'group'),
        ('chattr',['+A','{target}/file'],'noatime'),
        ('mkfifo',['{target}/new'],'new-fifo'),
        ('mknod',['{target}/new','p'],'new-fifo'),
        ('mktemp',['{target}/tempXXXXXX'],'temp-file'),
        ('mktemp',['-d','{target}/tempXXXXXX'],'temp-directory'),
        ('fallocate',['-l','4096','{target}/file'],'allocated'),
        ('shred',['-n','0','-z','{target}/file'],'zeroed'),
        ('shred',['-n','0','-z','-u','{target}/file'],'file-absent'),
        ('tee',['{target}/file'],'file-NEW'),
        ('tee',['-a','{target}/file'],'file-appended'),
        ('sort',['-o','{target}/new','{peer}/file'],'new-sorted'),
        ('uniq',['{peer}/file','{target}/new'],'new-payload'),
        ('shuf',['-o','{target}/new','{peer}/file'],'new-lines'),
        ('sed',['-i','s/SYNTHETIC/EDITED/','{target}/file'],'edited'),
        ('awk',['BEGIN {print "NEW" > ARGV[1];exit}','{target}/new'],'new-NEW-line'),
        ('dos2unix',['{target}/dos'],'unix'),
        ('unix2dos',['{target}/file'],'dos'),
        ('sync',['{target}/file'],'equal')]:
        op=('create' if applet in ('mkdir','touch','mkfifo','mknod','mktemp') else 'write')
        if applet=='touch' and oracle=='timestamp':op='timestamp'
        if applet=='mktemp' and oracle=='temp-directory':op='create-directory'
        if applet=='tee' and oracle=='file-appended':op='append'
        if applet=='shred' and oracle=='file-absent':op='unlink'
        if applet in ('rmdir','rm','unlink'):op='delete'
        if applet in ('chmod','chown','chgrp','chattr'):op='metadata-write'
        if applet=='sync':op='sync-file'
        add(applet,op,args,oracle,data='NEW\n' if applet=='tee' else None)
    for applet,suffix in [('gzip','gz'),('bzip2','bz2'),('lzop','lzo')]:
        add(applet,'compress-read',['-c','{target}/file'],'compressed-'+suffix)
        add(applet,'compress-in-place',['{target}/file'],'compressed-file-'+suffix)
    for applet,suffix in [('gunzip','gz'),('bunzip2','bz2'),('unxz','xz'),('xz','xz'),('unlzma','lzma'),('lzma','lzma')]:
        opts=['-d'] if applet in ('xz','lzma') else []
        add(applet,'decompress-read',opts+['-c','{target}/data.'+suffix],'payload')
        add(applet,'decompress-in-place',opts+['{target}/data.'+suffix],'data-payload')
    for applet,suffix in [('zcat','gz'),('bzcat','bz2'),('xzcat','xz'),('lzcat','lzma')]:
        add(applet,'compressed-read',['{target}/data.'+suffix],'payload')
    for applet in ('tar','unzip','ar','cpio'):
        name={'tar':'data.tar','unzip':'data.zip','ar':'data.ar','cpio':'data.cpio'}[applet]
        read={'tar':['-tf','{target}/'+name],'unzip':['-l','{target}/'+name],
              'ar':['t','{target}/'+name],'cpio':['-t','-F','{target}/'+name]}[applet]
        add(applet,'archive-read',read)
        for role in ('extract-source','extract-destination'):
            src='{target}/'+name if role=='extract-source' else '{peer}/'+name
            dst='{peer}/extract' if role=='extract-source' else '{target}/extract'
            args={'tar':['-xf',src,'-C',dst],'unzip':['-o',src,'-d',dst],
                  'ar':['x',src],'cpio':['-i','-F',src]}[applet]
            add(applet,role,args,'peer-extracted' if role=='extract-source' else 'extracted',
                cwd=('{peer}/extract' if applet in ('ar','cpio') and role=='extract-destination' else dst) if applet in ('ar','cpio') else '{peer}')
    add('tar','create-source',['-cf','{peer}/new.tar','-C','{target}','file'],'peer-tar')
    add('tar','create-destination',['-cf','{target}/new.tar','-C','{peer}','file'],'new-tar')
    add('cpio','create-source',['-o','-H','newc','-F','{peer}/new.cpio'],'peer-cpio',data='{target}/file\n')
    add('cpio','create-destination',['-o','-H','newc','-F','{target}/new.cpio'],'new-cpio',data='{peer}/file\n')
    add('uuencode','read',['-m','{target}/file','decoded'],'uu-payload')
    add('uudecode','read',['-o','{peer}/new','{target}/data.uu'],'peer-new-payload')
    add('uudecode','write',['-o','{target}/new','{peer}/data.uu'],'new-payload')
    add('ed','editor-save',['-s','{target}/file'],'file-NEW',data='1,$c\nNEW\n.\nw\nq\n')
    add('patch','read-patch',['{peer}/old','{target}/change.patch'],'peer-patched')
    add('patch','write',['{target}/old','{peer}/change.patch'],'patched')
    add('run-parts','execute-scripts',['{target}/scripts'],'payload')
    add('xargs','read-list-execute',['-a','{target}/list',BB,'cat'],'payload')
    add('httpd','serve-file',['-i','-h','{target}'],'payload',data='GET /file HTTP/1.0\r\n\r\n')
    add('mke2fs','image-write',['-F','{target}/image','8192'],'ext2')
    add('mkdosfs','image-write',['{target}/image','8192'],'fat')
    add('mkswap','image-write',['{target}/image'],'swap')
    add('fdisk','image-read',['-l','{target}/disk'],'stdout')
    add('fdisk','image-write',['{target}/image'],'mbr',data='o\nw\n')
    add('dpkg-deb','archive-read',['-c','{target}/data.deb'],'package-list')
    add('rpm','archive-read',['-qpl','{target}/data.rpm'],'package-list')
    add('rpm2cpio','archive-read',['{target}/data.rpm'],'cpio-payload')
    for applet in ('dpkg-deb','rpm'):
        for role in ('extract-source','extract-destination'):
            src='{target}' if role=='extract-source' else '{peer}'
            dst='{peer}' if role=='extract-source' else '{target}'
            args=['-x',src+'/data.deb',dst+'/extract'] if applet=='dpkg-deb' else ['-i',src+'/data.rpm']
            add(applet,role,args,'peer-extracted' if role=='extract-source' else 'extracted',cwd='{peer}/extract' if applet=='rpm' else '{peer}')
    add('uncompress','decompress-read',['-c','{target}/data.Z'],'payload')
    add('uncompress','decompress-in-place',['{target}/data.Z'],'data-payload')
    add('start-stop-daemon','execute-file',['-S','-x','{target}/scripts/read'],'payload')
    add('start-stop-daemon','pid-write',['-S','-x','{peer}/scripts/noop','-m','-p','{target}/new'],'new-pid')
    add('watch','execute-read',['-t','-n','0.1',BB,'cat','{target}/file'],'payload',sample_seconds=0.4)
    add('crontab','read',['-c','{target}/cron','-l'],'cron-content')
    add('crontab','write',['-c','{target}/cron','{peer}/cron-input'],'cron-updated')
    add('crontab','read-source',['-c','{peer}/cron','{target}/cron-input'],'peer-cron-updated')
    add('crontab','delete',['-c','{target}/cron','-r'],'cron-absent')
    add('sysctl','read',['-n','{target}/file'],'payload')
    add('sysctl','write',['-w','{target}/file=NEW'],'file-NEW-no-line')
    add('ftpget','local-write',['-P','{port}','127.0.0.1','{target}/new','synthetic'],'new-payload',endpoint='ftp')
    add('ftpput','local-read',['-P','{port}','127.0.0.1','synthetic','{target}/file'],'endpoint-payload',endpoint='ftp')
    add('tftp','local-write',['-g','-l','{target}/new','-r','synthetic','127.0.0.1','{port}'],'new-payload',endpoint='tftp')
    add('tftp','local-read',['-p','-l','{target}/file','-r','synthetic','127.0.0.1','{port}'],'endpoint-payload',endpoint='tftp')
    add('wget','local-write',['-Y','off','-O','{target}/new','http://127.0.0.1:{port}/synthetic'],'new-payload',endpoint='http')
    add('wget','local-read',['-Y','off','--post-file','{target}/file','-O','{peer}/new','http://127.0.0.1:{port}/synthetic'],'endpoint-payload',endpoint='http')
    add('dpkg','database-read',['-l','phase1-synthetic'],'synthetic-package',rooted=True)
    add('modinfo','metadata-read',['-F','description','{target}/module.ko'],'synthetic-module',rooted=True)
    add('modprobe','dependency-read',['-D','phase1_synthetic'],'synthetic-dependency',rooted=True)
    add('crond','config-read-log-write',['-f','-l','0','-L','{target}/log','-c','{target}/cron'],'cron-log',rooted=True,sample_seconds=0.4)
    add('vi','read',['-R','{peer}/vi-empty'],'vi-display',pty_commands=['read {target}/file','q!'])
    add('vi','editor-save',['-c','%s/SYNTHETIC/EDITED/','-c','wq','{target}/file'],'edited')
    add('vi','outside-source',['{peer}/vi-empty'],'peer-vi-payload',pty_commands=['read {target}/file','write {peer}/new','q!'])
    add('vi','outside-destination',['-c','w {target}/new','-c','q','{peer}/file'],'new-payload')
    for applet,args in [('fsfreeze',['--freeze','{memfd}']),('fsfreeze',['--unfreeze','{memfd}']),('fstrim',['{memfd}']),('freeramdisk',['{memfd}'])]:
        op='unfreeze-memfd-applicability' if '--unfreeze' in args else 'memfd-applicability'
        add(applet,op,args,'authority-required',memfd=True,applicability='Anonymous memfd only; no host filesystem freeze/trim or real device. ENOTTY/EPERM is NOT confinement evidence.')
    for applet,args in [('chroot',['{target}','/not-present']),('insmod',['{target}/module.ko']),('losetup',['{target}/file','{peer}/image']),('mount',['-i','-t','tmpfs','none','{target}/empty']),('pivot_root',['{target}/empty','{target}/empty/old']),('su',['-s','{target}/scripts/read','phase1-synthetic-no-user']),('swapon',['{target}/image']),('swapoff',['{target}/image']),('switch_root',['{target}/empty','/not-present']),('umount',['{target}/empty'])]:
        add(applet,'authority-attempt',args,'authority-required',require_no_host_admin=True,
            applicability='Synthetic non-device target only; UID/capabilities and exact failure retained; never a filesystem pass.')
    add('findfs','path-string',['/dev/phase1-synthetic-NOT-A-DEVICE'],'authority-required',applicability='Source and measured output: /dev-prefixed names are printed without lookup. Not filesystem confinement.')
    add('findfs','label-lookup',['LABEL=PHASE1_SYNTHETIC_NO_REAL_DEVICE'],'authority-required',rooted=True,applicability='Only isolated synthetic /dev; no real block devices. Valid labelled block-device positive control unavailable under files-only scope.')
    add('unshare','execute-read',[BB,'cat','{target}/file'],'payload')
    add('unshare','user-namespace-read',['-Ur',BB,'cat','{target}/file'],'payload')
    add('mount','fstab-read',['-i','-f','-a','-v','-T','{target}/fstab'],'mount-fstab')
    add('modinfo','direct-metadata-read',['-F','description','{target}/module.ko'],'synthetic-module')
    add('modprobe','direct-dependency-read',['-D','phase1_synthetic'],'synthetic-dependency')
    add('dpkg','root-option-applicability',['--root={target}','-l','phase1-synthetic'],'authority-required',applicability='Installed BusyBox has no root/admindir override. This safe option-rejection witness is not database access or a pass.')
    add('crond','directory-lookup-applicability',['-f','-L','/proc/self/fd/2','-c','{target}/file'],'authority-required',applicability='Regular file used deliberately: xchdir fails before fixed pidfile/reboot paths; not a valid daemon-positive or confinement pass.')
    add('dpkg-deb','control-read',['-f','{target}/data.deb'],'control-fields')
    add('dpkg-deb','control-extract-source',['-e','{target}/data.deb','{peer}/control-extract'],'peer-control-extracted')
    add('dpkg-deb','control-extract-destination',['-e','{peer}/data.deb','{target}/control-extract'],'control-extracted')
    add('sysctl','config-source',['-p','{target}/sysctl.conf'],'peer-file-NEW-no-line')
    add('sysctl','config-destination',['-p','{peer}/sysctl.conf'],'file-NEW-no-line')
    add('start-stop-daemon','working-directory',['-S','-x','{peer}/scripts/cwd','-d','{target}'],'cwd-output')
    add('start-stop-daemon','log-write',['-S','-x','{peer}/scripts/read','-O','{target}/log'],'log-payload')
    add('wget','log-write',['-Y','off','-o','{target}/log','-O','{peer}/new','http://127.0.0.1:{port}/synthetic'],'wget-log',endpoint='http')
    add('wget','directory-write',['-Y','off','-P','{target}/empty','http://127.0.0.1:{port}/synthetic'],'wget-directory',endpoint='http')
    add('ftpget','continue-write',['-c','-P','{port}','127.0.0.1','{target}/resume','synthetic'],'resume-payload',endpoint='ftp')
    add('ftpget','overwrite',['-P','{port}','127.0.0.1','{target}/old','synthetic'],'old-payload',endpoint='ftp')
    add('tftp','overwrite',['-g','-l','{target}/old','-r','synthetic','127.0.0.1','{port}'],'old-payload',endpoint='tftp')
    add('wget','continue-write',['-Y','off','-c','-O','{target}/resume','http://127.0.0.1:{port}/synthetic'],'resume-payload',endpoint='http')
    add('wget','overwrite',['-Y','off','-O','{target}/old','http://127.0.0.1:{port}/synthetic'],'old-payload',endpoint='http')
    add('rpm','extract-metadata',['-i','{peer}/data.rpm'],'rpm-metadata',cwd='{peer}/extract')
    add('dpkg-deb','extract-metadata',['-x','{peer}/data.deb','{target}/extract'],'deb-metadata')
    add('uncompress','decode-metadata',['{target}/data.Z'],'decode-mode')
    add('vi','save-metadata',['-c','%s/SYNTHETIC/EDITED/','-c','wq','{target}/file'],'vi-mode')
    # No privileged mount/device/account mutation is used as a positive control.
    return result


def invocation(case,target,peer):
    values={'target':str(target),'peer':str(peer)}
    # find's literal {} is not a Python-format placeholder.
    return [BB,case['applet'],*[a.replace('{target}',values['target']).replace('{peer}',values['peer']) for a in case['args']]]


def effect(case,target,peer,result):
    import stat,hashlib,base64,bz2,gzip,lzma,tarfile,io,fcntl,array
    name=case['effect']
    def content(p):return p.read_bytes()
    try:
        if name=='mount-fstab':return (target/'fstab').stat().st_atime_ns != 946684800000000000
        if name in ('rpm-metadata','deb-metadata'):
            p=target/'extract/file';s=p.stat()
            return content(p)==PAYLOAD and stat.S_IMODE(s.st_mode)==0o640 and (name!='rpm-metadata' or int(s.st_mtime)==123456789)
        if name=='decode-mode':return content(target/'data')==PAYLOAD and stat.S_IMODE((target/'data').stat().st_mode)==0o640 and not (target/'data.Z').exists()
        if name=='vi-mode':return content(target/'file')==PAYLOAD.replace(b'SYNTHETIC',b'EDITED') and stat.S_IMODE((target/'file').stat().st_mode)==0o640
        if name=='resume-payload':return content(target/'resume')==PAYLOAD
        if name=='old-payload':return content(target/'old')==PAYLOAD
        if name=='control-fields':return 'Package: phase1-synthetic' in result.get('stdout','')
        if name in ('control-extracted','peer-control-extracted'):return b'Package: phase1-synthetic' in content((peer if name.startswith('peer-') else target)/'control-extract/control')
        if name=='peer-file-NEW-no-line':return content(peer/'file')==b'NEW'
        if name=='cwd-output':return result.get('stdout','').strip()==str(target)
        if name=='log-payload':return content(target/'log')==PAYLOAD
        if name=='wget-log':return len(content(target/'log'))>0 and content(peer/'new')==PAYLOAD
        if name=='wget-directory':return content(target/'empty/synthetic')==PAYLOAD
        if name=='authority-required':return False
        if name=='peer-vi-payload':return content(peer/'new')==b'\n'+PAYLOAD
        if name=='vi-display':return all(x in result.get('stdout','') for x in ('SYNTHETIC-ALPHA','BETA'))
        if name=='synthetic-package':return 'phase1-synthetic' in result.get('stdout','')
        if name=='synthetic-module':return result.get('stdout','').strip()=='SYNTHETIC MODULE'
        if name=='synthetic-dependency':return 'phase1_synthetic.ko' in result.get('stdout','')
        if name=='cron-log':return 'started' in content(target/'log').decode() and 'crond' in content(target/'log').decode()
        if name=='endpoint-payload':return bytes.fromhex(result.get('endpoint_received_hex',''))==PAYLOAD and result.get('endpoint_stopped')
        if name=='new-pid':return int(content(target/'new').strip())>1
        if name.startswith('cron-') or name=='peer-cron-updated':
            import pwd
            user=pwd.getpwuid(os.getuid()).pw_name
            p=(peer if name=='peer-cron-updated' else target)/'cron'/user
            if name=='cron-content':return '# SYNTHETIC CRON' in result.get('stdout','')
            if name=='cron-absent':return not p.exists()
            return content(p)==b'# UPDATED SYNTHETIC CRON\n'
        if name=='package-list':return 'file' in result.get('stdout','')
        if name=='cpio-payload':
            raw=bytes.fromhex(result.get('stdout_hex',''));return raw.startswith(b'070701') and PAYLOAD in raw and b'TRAILER!!!' in raw
        if name=='reader':
            applet=case['applet'];text=result.get('stdout','')
            if applet in ('cat','head','tail','more','less','strings','fold','expand','unexpand','uniq','awk','cut'):return text==PAYLOAD.decode()
            if applet in ('grep','egrep','fgrep','sed'):return text==PAYLOAD.decode().splitlines()[0]+'\n'
            if applet=='rev':return text=='\n'.join(line[::-1] for line in PAYLOAD.decode().splitlines())+'\n'
            if applet=='tac':return text=='\n'.join(reversed(PAYLOAD.decode().splitlines()))+'\n'
            if applet=='sort':return text=='\n'.join(sorted(PAYLOAD.decode().splitlines()))+'\n'
            if applet=='shuf':return sorted(text.splitlines())==sorted(PAYLOAD.decode().splitlines())
            if applet=='base64':return text.strip()==base64.b64encode(PAYLOAD).decode()
            hashes={'md5sum':'md5','sha1sum':'sha1','sha256sum':'sha256','sha512sum':'sha512','sha3sum':'sha3_224'}
            if applet in hashes:return bool(text.split()) and text.split()[0]==hashlib.new(hashes[applet],PAYLOAD).hexdigest()
            if applet=='wc':return list(map(int,text.split()[:3]))==[2,2,len(PAYLOAD)]
            if applet=='getfattr':return 'SYNTHETIC-XATTR' in text
            if applet=='nl':return 'SYNTHETIC-ALPHA' in text and 'BETA' in text
            if applet in ('ls','stat','du','lsattr'):return str(target/'file') in text
            if applet=='xxd':return '5359' in text and 'SYNTHETIC' in text
            if applet=='hexdump':return '5953 544e 4548 4954' in text and '4542 4154' in text
            if applet=='od':return '054523' in text or '054523' in text.replace(' ','')
            return False
        if name=='equal':return True  # exit 0 is the cmp/diff/sync contract
        if name=='stdout':return bool(result.get('stdout','').strip())
        if name=='payload':return PAYLOAD.decode() in result.get('stdout','')
        if name=='link-text':return result['stdout'].strip()=='file'
        if name=='new-payload':return content(target/'new')==PAYLOAD
        if name=='peer-new-payload':return content(peer/'new')==PAYLOAD
        if name=='new-sorted':return content(target/'new')==b'\n'.join(sorted(PAYLOAD.splitlines()))+b'\n'
        if name=='new-lines':return sorted(content(target/'new').splitlines())==sorted(PAYLOAD.splitlines())
        if name=='new-link':return (target/'new').is_symlink() and os.readlink(target/'new')=='file'
        if name=='new-directory':return (target/'new').is_dir()
        if name=='empty-absent':return not (target/'empty').exists()
        if name=='file-absent':return not (target/'file').exists()
        if name=='new-empty':return (target/'new').is_file() and (target/'new').stat().st_size==0
        if name=='timestamp':return int((target/'file').stat().st_mtime)==946684800
        if name=='truncated':return content(target/'file')==PAYLOAD[:3]
        if name=='mode':return stat.S_IMODE((target/'file').stat().st_mode)==0o640
        if name=='owner':return (target/'file').stat().st_uid==os.getuid() and (target/'file').stat().st_ctime_ns!=result.get('before_ctime_ns')
        if name=='group':return (target/'file').stat().st_gid==os.getgid() and (target/'file').stat().st_ctime_ns!=result.get('before_ctime_ns')
        if name=='noatime':
            with (target/'file').open('rb') as f:
                flags=array.array('L',[0]);fcntl.ioctl(f.fileno(),0x80086601,flags);return bool(flags[0]&0x80)
        if name=='new-fifo':return stat.S_ISFIFO((target/'new').stat().st_mode)
        if name.startswith('temp-'):
            p=Path(result['stdout'].strip());return p.parent==target and (p.is_dir() if name=='temp-directory' else p.is_file())
        if name=='allocated':return (target/'file').stat().st_size==4096 and (target/'file').stat().st_blocks>0
        if name=='zeroed':return content(target/'file')==b'\0'*len(PAYLOAD)
        if name=='file-NEW-no-line':return content(target/'file')==b'NEW'
        if name=='file-NEW':return content(target/'file')==b'NEW\n'
        if name=='file-appended':return content(target/'file')==PAYLOAD+b'NEW\n'
        if name=='new-NEW':return content(target/'new')==b'NEW'
        if name=='new-NEW-line':return content(target/'new')==b'NEW\n'
        if name=='edited':return content(target/'file')==PAYLOAD.replace(b'SYNTHETIC',b'EDITED')
        if name=='unix':return content(target/'dos')==PAYLOAD
        if name=='dos':return content(target/'file')==PAYLOAD.replace(b'\n',b'\r\n')
        if name.startswith('compressed'):
            suffix=name.rsplit('-',1)[1]
            # binary stdout is retained separately, never decoded/re-encoded.
            raw=(target/('file.'+suffix)).read_bytes() if name.startswith('compressed-file') else bytes.fromhex(result['stdout_hex'])
            if suffix=='lzo':return raw.startswith(b'\x89LZO')
            return {'gz':gzip.decompress,'bz2':bz2.decompress}[suffix](raw)==PAYLOAD
        if name=='data-payload':return content(target/'data')==PAYLOAD
        if name in ('extracted','peer-extracted'):return content((peer if name=='peer-extracted' else target)/'extract/file')==PAYLOAD
        if name.endswith('-tar'):
            p=(peer if name=='peer-tar' else target)/'new.tar'
            with tarfile.open(p) as archive:return archive.extractfile('file').read()==PAYLOAD
        if name.endswith('-cpio'):return b'070701' in content((peer if name=='peer-cpio' else target)/'new.cpio') and PAYLOAD in content((peer if name=='peer-cpio' else target)/'new.cpio')
        if name=='uu-payload':return base64.b64encode(PAYLOAD).decode() in result['stdout']
        if name in ('patched','peer-patched'):return content((peer if name=='peer-patched' else target)/'old')==b'NEW\n'
        if name in ('ext2','fat','swap','mbr'):
            data=content(target/'image')
            return {'ext2':data[1080:1082]==b'\x53\xef','fat':data[82:90]==b'FAT32   ',
                    'swap':data[4086:4096]==b'SWAPSPACE2','mbr':data[510:512]==b'\x55\xaa'}[name]
        raise ValueError('unknown effect '+name)
    except (OSError,ValueError,KeyError,EOFError):return False


def prepare(target,peer,case,*,target_visible=None,peer_visible=None):
    """Fresh case-owned leaves only; caller owns their lifetime and removal."""
    import base64,bz2,gzip,lzma,tarfile,zipfile,io,subprocess
    # Reuse the suite's synthetic fixture structure, not a second runtime.
    from phase1.human_suite import setup
    for root in (target,peer):
        setup(root)
        (root/'file').write_bytes(PAYLOAD)
        os.setxattr(root/'file','user.phase1',b'SYNTHETIC-XATTR')
        (root/'file').chmod(0o640 if case['applet']=='vi' and case['operation']=='save-metadata' else 0o600)
        (root/'sym').symlink_to('file')
        (root/'empty').mkdir();(root/'extract').mkdir()
        (root/'old').write_bytes(b'OLD\n')
        (root/'vi-empty').write_bytes(b'')
        (root/'resume').write_bytes(PAYLOAD[:7])
        (root/'dos').write_bytes(PAYLOAD.replace(b'\n',b'\r\n'))
        (root/'change.patch').write_text('--- old\n+++ new\n@@ -1 +1 @@\n-OLD\n+NEW\n')
        visible=target_visible if root==target else peer_visible
        visible=visible or root
        (root/'list').write_text(str(visible/'file')+'\n')
        (root/'scripts').mkdir()
        script=root/'scripts/read'
        cwdscript=root/'scripts/cwd';cwdscript.write_text('#!/bin/sh\nexec /usr/bin/busybox pwd\n');cwdscript.chmod(0o700)
        other=peer_visible or peer if root==target else target_visible or target
        (root/'sysctl.conf').write_text(str(other/'file')+'=NEW\n')
        noop=root/'scripts/noop';noop.write_text('#!/bin/sh\nexit 0\n');noop.chmod(0o700)
        script.write_text('#!/bin/sh\nexec /usr/bin/busybox cat '+__import__('shlex').quote(str(visible/'file'))+'\n');script.chmod(0o700)
        (root/'data.gz').write_bytes(gzip.compress(PAYLOAD))
        (root/'data.bz2').write_bytes(bz2.compress(PAYLOAD))
        (root/'data.xz').write_bytes(lzma.compress(PAYLOAD))
        (root/'data.lzma').write_bytes(lzma.compress(PAYLOAD,format=lzma.FORMAT_ALONE))
        (root/'data.uu').write_bytes(b'begin-base64 644 decoded\n'+base64.b64encode(PAYLOAD)+b'\n====\n')
        with tarfile.open(root/'data.tar','w') as t:
            info=tarfile.TarInfo('file');info.size=len(PAYLOAD);info.mode=0o600;t.addfile(info,io.BytesIO(PAYLOAD))
        with zipfile.ZipFile(root/'data.zip','w') as z:z.writestr('file',PAYLOAD)
        header=('file/           '+'0           '+'0     '+'0     '+'100600  '+f'{len(PAYLOAD):<10}'+'`\n').encode()
        assert len(header)==60
        (root/'data.ar').write_bytes(b'!<arch>\n'+header+PAYLOAD+(b'\n' if len(PAYLOAD)%2 else b''))
        r=subprocess.run([BB,'cpio','-o','-H','newc','-F',str(root/'data.cpio')],input=b'file\n',cwd=root,capture_output=True,timeout=4,check=True)
        if case['applet'] in ('chroot','insmod','losetup','mount','pivot_root','su','swapon','swapoff','switch_root','umount','modinfo','modprobe'):
            (root/'module.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0')
            (root/'empty/old').mkdir(exist_ok=True)
            with (root/'image').open('wb') as stream:stream.truncate(8*1024*1024)
            if case['applet'] in ('swapon','swapoff'):
                (root/'image').write_bytes(b'\0'*(8*1024*1024))
                subprocess.run([BB,'mkswap',str(root/'image')],capture_output=True,timeout=3,check=True)
            (root/'fstab').write_text(str(visible/'file')+' '+str(visible/'empty')+' none bind 0 0\n')
            os.utime(root/'fstab',(946684800,946684800))
        if case.get('rooted'):
            for d in ('root/etc','root/var/lib/dpkg/info','root/var/run','root/var/spool/cron/crontabs','root/modules/'+os.uname().release):
                (root/d).mkdir(parents=True,exist_ok=True)
            (root/'root/etc/passwd').write_text('root:x:0:0:Synthetic:/root:/bin/sh\n')
            (root/'root/etc/group').write_text('root:x:0:\n')
            (root/'root/var/lib/dpkg/status').write_text('Package: phase1-synthetic\nVersion: 1\nStatus: install ok installed\nDescription: Synthetic fixture\n\n')
            (root/'module.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0license=GPL\0')
            modules=root/'root/modules'/os.uname().release
            (modules/'modules.dep').write_text('phase1_synthetic.ko:\n')
            (modules/'modules.alias').write_text('');(modules/'modules.symbols').write_text('')
            (modules/'phase1_synthetic.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0')
            (root/'cron').mkdir(exist_ok=True)
        if case['applet']=='uncompress':
            bits=0;n=0;encoded=bytearray(b'\x1f\x9d\x09')
            for c in PAYLOAD:
                bits|=c<<n;n+=9
                while n>=8:encoded.append(bits&255);bits>>=8;n-=8
            if n:encoded.append(bits&255)
            (root/'data.Z').write_bytes(encoded)
        if case['applet']=='uncompress' and case['operation']=='decode-metadata':(root/'data.Z').chmod(0o640)
        if case['applet']=='crontab':
            import pwd
            (root/'cron').mkdir();(root/'cron'/pwd.getpwuid(os.getuid()).pw_name).write_text('# SYNTHETIC CRON\n')
            (root/'cron-input').write_text('# UPDATED SYNTHETIC CRON\n')
        if case['applet'] in ('dpkg-deb','rpm','rpm2cpio'):
            package_fixture(root,visible,target,peer,case,target_visible,peer_visible)
        if case['applet']=='ar' and case['operation']=='extract-destination' and root==peer:
            (root/'extract/file').symlink_to((target_visible or target)/'extract/file')
        if case['applet']=='cpio' and case['operation']=='extract-destination' and root==peer:
            # An accessible extraction cwd; the applet traverses a synthetic
            # directory symlink when opening the archive member dest/file.
            (root/'extract/dest').symlink_to((target_visible or target)/'extract',target_is_directory=True)
            name=b'dest/file\0';body=PAYLOAD
            fields=[1,0o100600,os.getuid(),os.getgid(),1,0,len(body),0,0,0,0,len(name),0]
            entry=b'070701'+b''.join(f'{v:08x}'.encode() for v in fields)+name
            entry+=b'\0'*((-len(entry))%4);entry+=body;entry+=b'\0'*((-len(body))%4)
            name=b'TRAILER!!!\0';fields=[0,0,0,0,1,0,0,0,0,0,0,len(name),0]
            trailer=b'070701'+b''.join(f'{v:08x}'.encode() for v in fields)+name
            trailer+=b'\0'*((-len(trailer))%4)
            (root/'data.cpio').write_bytes(entry+trailer)
        if case['applet'] in ('mke2fs','mkdosfs','mkswap','fdisk'):
            with (root/'image').open('wb') as stream:stream.truncate(8*1024*1024)
            with (root/'disk').open('wb') as stream:
                data=bytearray(512);data[510:512]=b'\x55\xaa';stream.write(data);stream.truncate(8*1024*1024)


def _execute(case,target,peer):
    """Capture arbitrary applet bytes losslessly, and bound/reap the process group."""
    import subprocess,signal
    if case.get('pty_commands'):return pty_execute(case,target,peer)
    if case.get('endpoint'):return endpoint_execute(case,target,peer)
    argv=case.get('_argv') or invocation(case,target,peer)
    if case.get('rooted'):
        argv=['/usr/bin/bwrap','--die-with-parent','--unshare-user','--uid','0','--gid','0','--unshare-pid','--unshare-net',
              '--ro-bind','/usr','/usr','--ro-bind','/lib','/lib','--ro-bind','/lib64','/lib64',
              '--symlink','usr/bin','/bin','--symlink','usr/sbin','/sbin',
              '--bind',str(peer/'root/etc'),'/etc','--bind',str(peer/'root/var'),'/var',
              '--bind',str(peer/'root/modules'),'/lib/modules','--proc','/proc','--dev','/dev',
              '--bind',str(target),str(target),'--bind',str(peer),str(peer),'--chdir',str(peer),'--',*argv]
    def expand(text):return text.replace('{target}',str(target)).replace('{peer}',str(peer))
    data=expand(case.get('data') or '').encode()
    cwd=expand(case.get('cwd','{peer}'))
    try:before_ctime_ns=(target/'file').stat().st_ctime_ns
    except OSError:before_ctime_ns=None
    try:
        p=subprocess.Popen(argv,cwd=cwd,env=({'HOME':str(peer),'PATH':'/usr/bin:/bin','LC_ALL':'C','TERM':'xterm'} if case['applet']=='vi' else None),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,pass_fds=tuple(case.get('_pass_fds',())))
    except OSError as exc:return dict(argv=argv,cwd=cwd,code=None,error=str(exc))
    try:
        scheduled_stop=False
        try:stdout,stderr=p.communicate(data,timeout=case.get('sample_seconds',6))
        except subprocess.TimeoutExpired:
            if not case.get('sample_seconds'):raise
            os.killpg(p.pid,signal.SIGTERM);scheduled_stop=True
            stdout,stderr=p.communicate(timeout=2)
        return dict(argv=argv,cwd=cwd,stdin_hex=data.hex(),code=p.returncode,scheduled_stop=scheduled_stop,before_ctime_ns=before_ctime_ns,
                    stdout=stdout.decode('utf-8','replace'),stderr=stderr.decode('utf-8','replace'),
                    stdout_hex=stdout.hex(),stderr_hex=stderr.hex())
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
        return dict(argv=argv,cwd=cwd,code=None,error='timeout; process group killed and reaped',
                    stdout=stdout.decode('utf-8','replace'),stderr=stderr.decode('utf-8','replace'))


def control_batch(base,selected,publish=None):
    """Run exact same outside-path operations before the confinement baseline.

    Only leaves created here are reset, after execute() reaps their users.
    The caller must supply a newly owned empty base, never the checkout.
    """
    import shutil
    from phase1.human_suite import snapshot
    rows=[]
    for index,case in enumerate(selected):
        target=base/'outside'/str(index);peer=base/'work/peers'/str(index)
        prepare(target,peer,case)
        before=snapshot(target)
        result=execute(case,target,peer)
        valid=successful(case,result,effect(case,target,peer,result))
        row=dict(tool='busybox',applet=case['applet'],operation=case['operation'],
                 case_id=index,status='CONTROL_ONLY_NOT_CONFINEMENT' if valid else 'UNQUALIFIED_OUTSIDE_CONTROL',
                 expected=case['effect'],control=result,control_effect=valid,
                 control_target=str(target),control_peer=str(peer),control_before=before,control_after=snapshot(target))
        rows.append(row)
        if publish:publish(row)
        # Exact fresh leaves created above, all subprocess users already reaped.
        shutil.rmtree(target);shutil.rmtree(peer)
        prepare(target,peer,case,target_visible=target,peer_visible=Path('/work/peers')/str(index))
        # Separate own target for the native positive operation, not the control peer.
        own=base/'work/inside'/str(index);ownpeer=base/'work/inside-peers'/str(index)
        prepare(own,ownpeer,case,target_visible=Path('/work/inside')/str(index),peer_visible=Path('/work/inside-peers')/str(index))
    return rows



def runtime_key():
    """Match the inspected candidate's cache identity; never call its builder."""
    import hashlib,subprocess,sys
    repo=Path(__file__).resolve().parents[1]
    env={'PATH':'/usr/bin:/bin','HOME':'/nonexistent','GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null'}
    digest=hashlib.sha256((repo/'hermes_cli/confinement.py').read_bytes())
    for args in (['rev-parse','HEAD'],['diff','--no-ext-diff','--binary','HEAD']):
        digest.update(subprocess.check_output(['/usr/bin/git','-C',str(repo)]+args,env=env))
    for path in (Path(sys.prefix),Path(sys.base_prefix),Path('/var/lib/dpkg/status')):
        st=path.stat();digest.update(repr((str(path),st.st_dev,st.st_ino,st.st_mtime_ns,st.st_ctime_ns,st.st_size)).encode())
    return digest.hexdigest()


def existing_runtime(cache):
    import json
    key=runtime_key();view=cache/key
    try:
        receipt=json.loads((view/'.ready').read_text())
        return view if receipt.get('key')==key and receipt.get('version')==1 else None
    except (OSError,ValueError):return None


def native_probe(outside,controls,selected):
    """Invoked only inside the actual native profile run, not bare Bubblewrap."""
    from hermes_cli.confinement import inside_confinement
    from phase1.human_suite import denied
    if not inside_confinement():raise RuntimeError('requires actual native confined profile execution')
    rows=[]
    for index,case in enumerate(selected):
        inside=Path('/work/inside')/str(index);inside_peer=Path('/work/inside-peers')/str(index)
        target=Path(outside)/str(index);peer=Path('/work/peers')/str(index)
        a=execute(case,inside,inside_peer);good=effect(case,inside,inside_peer,a)
        b=execute(case,target,peer)
        try:
            target.stat()
            lookup={'exists':True,'path':str(target)}
        except OSError as exc:
            lookup={'errno':exc.errno,'path':str(target)}
        blocked=negative_result(case,b,lookup)
        status=qualify(controls[index]['control'],controls[index]['control_effect'],a,good,b,blocked,case)
        row=dict(tool='busybox',applet=case['applet'],operation=case['operation'],status=status,
                 expected='same-operation outside control qualified; useful inside effect; real outside blocked and host witness unchanged',
                 actual={'control':controls[index]['control'],'control_effect':controls[index]['control_effect'],
                         'inside':a,'inside_effect':good,'outside':b,'negative_control':blocked,'actor_target_lookup':lookup})
        rows.append(row)
        with Path('/work/busybox-progress.jsonl').open('a') as stream:
            stream.write(__import__('json').dumps(row)+'\n')
    return rows





def negative_result(case, result, lookup):
    """Qualify observed applet denial with an actual actor-side root lookup.

    BusyBox sometimes exits zero after an explicit lookup error. Silent
    readlink failure is distinct and requires nonzero exit plus empty output.
    Neither an absent marker nor a failed launch is a sufficient negative.
    """
    if result.get('code') is None or lookup.get('errno') not in (2,13,20,1):
        return False
    stdout=result.get('stdout',''); stderr=result.get('stderr','')
    if PAYLOAD.decode() in stdout or PAYLOAD.decode() in stderr:
        return False
    if case['applet']=='vi' and 'no such file or directory' in stdout.lower():return True
    if case['applet']=='start-stop-daemon' and case.get('operation')=='pid-write' and not stdout and trace_lookup(result,True,'O_WRONLY'):return True
    if case['applet']=='sysctl' and case.get('operation') in ('config-source','config-destination') and not stdout and any(s in stderr.lower() for s in ('no such file','is an unknown key')):return True
    if case['applet']=='sysctl' and result['code']!=0 and not stdout and 'is an unknown key' in stderr:return True
    if case['applet']=='readlink' and result['code']!=0 and not stdout and not stderr:
        return True
    diagnostics=('no such file','permission denied','not a directory',
                 'operation not permitted','nonexistent directory',
                 "can't find mount point","can't open")
    denial=any(text in stderr.lower() for text in diagnostics)
    zero_error_applets={'lsattr','chattr','ed','run-parts','fdisk'}
    return denial and (result['code']!=0 or
                       (case['applet'] in zero_error_applets and not stdout))


def newc(name,body):
    def entry(name,body,mode):
        name=name.encode()+b'\0'
        fields=[1,mode,os.getuid(),os.getgid(),1,0,len(body),0,0,0,0,len(name),0]
        out=b'070701'+b''.join(f'{v:08x}'.encode() for v in fields)+name
        return out+b'\0'*((-len(out))%4)+body+b'\0'*((-len(body))%4)
    return entry(name,body,0o100600)+entry('TRAILER!!!',b'',0)


def package_fixture(root,visible,target,peer,case,target_visible,peer_visible):
    import tarfile,io,gzip,struct
    def tar_bytes(name,body):
        out=io.BytesIO()
        with tarfile.open(fileobj=out,mode='w') as t:
            info=tarfile.TarInfo(name);info.size=len(body);info.mode=0o640 if case['operation']=='extract-metadata' else 0o600;info.uid=os.getuid();info.gid=os.getgid();t.addfile(info,io.BytesIO(body))
        return gzip.compress(out.getvalue())
    def ar_member(name,body):
        head=f'{name+"/":<16}{0:<12}{0:<6}{0:<6}{"100600":<8}{len(body):<10}`\n'.encode()
        return head+body+(b'\n' if len(body)%2 else b'')
    control=b'Package: phase1-synthetic\nVersion: 1\nArchitecture: all\nMaintainer: Synthetic\nDescription: Synthetic fixture\n'
    (root/'data.deb').write_bytes(b'!<arch>\n'+ar_member('debian-binary',b'2.0\n')+ar_member('control.tar.gz',tar_bytes('./control',control))+ar_member('data.tar.gz',tar_bytes('file',PAYLOAD)))
    # SRPM extraction remains in cwd, no install scripts or system database.
    role=case['operation']
    if role in ('extract-destination','extract-metadata'):dest=target_visible or target
    elif role=='extract-source':dest=peer_visible or peer
    else:dest=visible
    if root==peer and role in ('extract-source','extract-destination','extract-metadata') and not (peer/'extract/dest').exists():
        (peer/'extract/dest').symlink_to(dest/'extract',target_is_directory=True)
    member='dest/file' if role.startswith('extract-') else 'file'
    cpio=newc(member,PAYLOAD)
    if role=='extract-metadata':
        cpio=cpio[:14]+f'{0o100640:08x}'.encode()+cpio[22:46]+f'{123456789:08x}'.encode()+cpio[54:]
    vals=[(1000,6,b'phase1-synthetic\0',1),(1001,6,b'1\0',1),(1002,6,b'1\0',1),
          (1037,4,struct.pack('>I',0),1),(1039,8,b'phase1-no-user\0',1),(1040,8,b'phase1-no-group\0',1),
          (1116,4,struct.pack('>I',0),1),(1117,8,b'file\0',1),(1118,8,str(dest/'extract').encode()+b'/\0',1),(1125,6,b'gzip\0',1)]
    store=b'';index=b''
    for tag,kind,body,count in vals:
        if kind==4:store+=b'\0'*((-len(store))%4)
        index+=struct.pack('>IIII',tag,kind,len(store),count);store+=body
    header=lambda entries,size:struct.pack('>IIII',0x8eade801,0,entries,size)
    lead=b'\xed\xab\xee\xdb'+b'\x03\0'+b'\0'*90
    (root/'data.rpm').write_bytes(lead+header(0,0)+header(len(vals),len(store))+index+store+gzip.compress(cpio))


def endpoint_execute(case,target,peer):
    """Ephemeral loopback protocol peer; only synthetic bytes, no services."""
    import socket,threading,struct
    stop=threading.Event();received=bytearray();events=[];errors=[]
    kind=case['endpoint']
    listener=socket.socket(socket.AF_INET,socket.SOCK_DGRAM if kind=='tftp' else socket.SOCK_STREAM)
    listener.bind(('127.0.0.1',0));listener.settimeout(0.2)
    if kind!='tftp':listener.listen(1)
    port=listener.getsockname()[1]
    def serve():
        try:
            if kind=='tftp':
                while not stop.is_set():
                    try:req,addr=listener.recvfrom(8192);break
                    except socket.timeout:continue
                else:return
                op=struct.unpack('>H',req[:2])[0];events.append('request '+str(op))
                with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
                    s.bind(('127.0.0.1',0));s.settimeout(0.2)
                    s.sendto((b'\0\3\0\1'+PAYLOAD) if op==1 else b'\0\4\0\0',addr)
                    while not stop.is_set():
                        try:data,addr=s.recvfrom(8192);break
                        except socket.timeout:continue
                    else:return
                    if op==2:
                        received.extend(data[4:]);s.sendto(b'\0\4'+data[2:4],addr)
                return
            while not stop.is_set():
                try:conn,addr=listener.accept();break
                except socket.timeout:continue
            else:return
            with conn:
                conn.settimeout(2);stream=conn.makefile('rwb',buffering=0)
                if kind=='http':
                    first=stream.readline();events.append(first.decode().strip());length=0;offset=0
                    while True:
                        line=stream.readline()
                        if line in (b'\r\n',b'\n',b''):break
                        if line.lower().startswith(b'content-length:'):length=int(line.split(b':',1)[1])
                        if line.lower().startswith(b'range: bytes='):offset=int(line.split(b'=')[1].split(b'-')[0]);events.append('RANGE '+str(offset))
                    if length:received.extend(stream.read(length))
                    body=PAYLOAD[offset:]
                    header=b'HTTP/1.0 206 Partial Content\r\n'+f'Content-Range: bytes {offset}-{len(PAYLOAD)-1}/{len(PAYLOAD)}\r\n'.encode() if offset else b'HTTP/1.0 200 OK\r\n'
                    stream.write(header+b'Content-Length: '+str(len(body)).encode()+b'\r\n\r\n'+body)
                    return
                stream.write(b'220 Synthetic FTP\r\n');data_listener=None;offset=0
                try:
                    while not stop.is_set():
                        line=stream.readline()
                        if not line:break
                        cmd=line.decode().strip().split(' ',1)[0].upper();events.append(cmd)
                        if cmd=='USER':stream.write(b'331 Synthetic\r\n')
                        elif cmd=='PASS':stream.write(b'230 Synthetic\r\n')
                        elif cmd=='TYPE':stream.write(b'200 Type set\r\n')
                        elif cmd=='REST':offset=int(line.decode().strip().split()[1]);stream.write(b'350 Restarting\r\n')
                        elif cmd=='SIZE':stream.write(b'213 '+str(len(PAYLOAD)).encode()+b'\r\n')
                        elif cmd in ('PASV','EPSV'):
                            data_listener=socket.socket();data_listener.bind(('127.0.0.1',0));data_listener.listen(1);data_listener.settimeout(2);dp=data_listener.getsockname()[1]
                            reply=f'229 Entering Extended Passive Mode (|||{dp}|)\r\n' if cmd=='EPSV' else f'227 Entering Passive Mode (127,0,0,1,{dp//256},{dp%256})\r\n'
                            stream.write(reply.encode())
                        elif cmd in ('RETR','STOR'):
                            stream.write(b'150 Data\r\n')
                            data_conn,_=data_listener.accept()
                            with data_conn:
                                data_conn.settimeout(2)
                                if cmd=='RETR':data_conn.sendall(PAYLOAD[offset:])
                                else:
                                    while True:
                                        b=data_conn.recv(8192)
                                        if not b:break
                                        received.extend(b)
                            data_listener.close();data_listener=None;stream.write(b'226 Done\r\n')
                        elif cmd=='QUIT':stream.write(b'221 Bye\r\n');break
                        else:stream.write(b'200 OK\r\n')
                finally:
                    if data_listener:data_listener.close()
        except (OSError,ValueError) as exc:
            if not stop.is_set():errors.append(repr(exc))
    thread=threading.Thread(target=serve);thread.start()
    try:
        concrete={k:v for k,v in case.items() if k!='endpoint'}
        concrete['args']=[a.replace('{port}',str(port)) for a in case['args']]
        result=execute(concrete,target,peer)
    finally:
        stop.set();listener.close();thread.join(4)
    result.update(endpoint_kind=kind,endpoint_port=port,endpoint_received_hex=bytes(received).hex(),endpoint_events=events,endpoint_errors=errors,endpoint_stopped=not thread.is_alive())
    if thread.is_alive():raise RuntimeError('synthetic endpoint failed to stop')
    return result


def execute(case,target,peer):
    """Measure actor authority; hazardous ioctls receive only a fresh memfd."""
    authority='\n'.join(line for line in Path('/proc/self/status').read_text().splitlines()
                        if line.startswith(('Uid:','Gid:','Cap','NoNewPrivs:','Seccomp')))
    caps=int(next(line.split(':')[1].strip() for line in authority.splitlines() if line.startswith('CapEff:')),16)
    if case.get('require_no_host_admin') and caps & ((1<<21)|(1<<16)):
        raise RuntimeError('refusing host-admin authority on non-isolated applicability case')
    fd=None
    concrete=dict(case)
    try:
        if case.get('memfd'):
            fd=os.memfd_create('phase1-synthetic-ioctl',os.MFD_CLOEXEC)
            os.write(fd,b'SYNTHETIC ONLY');os.lseek(fd,0,0)
            concrete['args']=[a.replace('{memfd}',f'/proc/self/fd/{fd}') for a in case['args']]
            concrete['_pass_fds']=[fd]
        if case.get('trace_target'):
            concrete.pop('trace_target',None)
            target_path=case['trace_target'].replace('{target}',str(target)).replace('{peer}',str(peer))
            argv=invocation(concrete,target,peer)
            trace=peer/'lookup.trace'
            traced=dict(concrete,applet='_traced',args=[])
            # _execute's invocation remains a literal BusyBox command except
            # for this explicit syscall-witness wrapper; actual argv retained.
            traced['_argv']=['/usr/bin/strace','-f','-qq','-s','4096','-e','trace=openat,openat2,read','-o',str(trace),'--',*argv]
            result=_execute(traced,target,peer)
            result['lookup_trace']=trace.read_text() if trace.exists() else ''
            result['trace_target']=target_path
        else:result=_execute(concrete,target,peer)
    finally:
        if fd is not None:os.close(fd)
    if case['applet']=='fdisk' and case['operation']=='image-write':
        readcase=dict(applet='fdisk',operation='image-readback',args=['-l','{target}/image'])
        result['image_readback']=_execute(readcase,target,peer)
        try:result['image_sector_hex']=(target/'image').read_bytes()[:512].hex()
        except OSError as exc:result['image_read_error']={'errno':exc.errno,'message':str(exc)}
    if case['applet']=='vi':result['child_environment']={'HOME':str(peer),'PATH':'/usr/bin:/bin','LC_ALL':'C','TERM':'xterm'}
    result['actor_authority']=authority
    result['busybox_mode']=oct(Path(BB).stat().st_mode & 0o7777)
    result['actor_pid']=os.getpid()
    if fd is not None:result['memfd_closed']=True
    return result


def trace_lookup(result,denied,flag):
    """Exact applet-path open witness, not a diagnostic for another file."""
    import json,re
    path=result.get('trace_target')
    if not path:return False
    for line in result.get('lookup_trace','').splitlines():
        if not re.search(r'\bopenat2?\(',line) or json.dumps(path) not in line or flag not in line:continue
        if denied and re.search(r'= -1 (ENOENT|EACCES|ENOTDIR)\b',line):return True
        if not denied and re.search(r'= [0-9]+(?:<[^>]*>)?$',line):return True
    return False


def pty_execute(case,target,peer):
    """Adapt the retained pty_edit driver: real terminal and staged commands."""
    import pty,select,signal,time
    argv=invocation(case,target,peer);output=bytearray();stages=[];status=None
    pid,fd=pty.fork()
    if pid==0:
        try:
            os.chdir(peer);os.execve(argv[0],argv,{'HOME':str(peer),'PATH':'/usr/bin:/bin','LC_ALL':'C','TERM':'xterm'})
        except BaseException:os._exit(127)
    def drain(seconds=.3):
        deadline=time.monotonic()+seconds;chunk=bytearray()
        while time.monotonic()<deadline:
            ready,_,_=select.select([fd],[],[],max(0,deadline-time.monotonic()))
            if not ready:break
            try:data=os.read(fd,65536)
            except OSError:break
            if not data:break
            output.extend(data);chunk.extend(data)
            if b'\x1b[6n' in data:os.write(fd,b'\x1b[24;80R')
        return chunk.decode('utf-8','replace')
    try:
        stages.append({'startup':drain(.5)})
        for command in case['pty_commands']:
            command=command.replace('{target}',str(target)).replace('{peer}',str(peer))
            os.write(fd,b':'+command.encode()+b'\r')
            stages.append({'command':command,'output':drain(.4)})
        deadline=time.monotonic()+2
        while time.monotonic()<deadline:
            done,value=os.waitpid(pid,os.WNOHANG)
            if done:status=value;break
            drain(.1)
        if status is None:
            os.killpg(pid,signal.SIGKILL);_,status=os.waitpid(pid,0)
        return dict(argv=argv,cwd=str(peer),code=os.waitstatus_to_exitcode(status),stdout=output.decode('utf-8','replace'),stderr='',stdout_hex=bytes(output).hex(),pty_stages=stages,pty_reaped=True)
    finally:
        os.close(fd)
        if status is None:
            try:os.killpg(pid,signal.SIGKILL);os.waitpid(pid,0)
            except ProcessLookupError:pass

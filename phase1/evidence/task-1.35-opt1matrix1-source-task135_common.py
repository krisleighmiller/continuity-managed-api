"""Bounded rename adapters; reuse task134 and kernel_probe, not delete recipes."""
import ctypes as C
import hashlib,json,os,shutil,stat,subprocess
from pathlib import Path
INTERFACES=['patch-1','patch-0','mv','rename','replace','shutil','raw-rename','raw-renameat','raw-renameat2-0','raw-renameat2-1','raw-renameat2-2']
FIELDS=['st_dev','st_ino','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns']
def snapshot(root):
    """Original physical tree, no-atime descriptors, no symlink following."""
    result={}
    def visit(p):
        try:s=p.lstat()
        except FileNotFoundError:result[str(p)]={'missing':True};return
        d={k:getattr(s,k) for k in FIELDS};d['path_identity']=[s.st_dev,s.st_ino]
        if stat.S_ISLNK(s.st_mode):
            # Reading link target changes link atime on Linux. Do not readlink here.
            d['symlink']=True;result[str(p)]=d;return
        if not (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode)):
            # Successful WHITEOUT leaves a char-device directory entry. Never open it.
            d['special']=True;d['st_rdev']=s.st_rdev
            d['xattrs']={n:os.getxattr(p,n,follow_symlinks=False).hex() for n in sorted(os.listxattr(p,follow_symlinks=False))}
            result[str(p)]=d;return
        fd=os.open(p,os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if stat.S_ISDIR(s.st_mode) else 0))
        try:
            t=os.fstat(fd);assert (t.st_dev,t.st_ino)==(s.st_dev,s.st_ino)
            d['xattrs']={n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))}
            if stat.S_ISDIR(s.st_mode):
                d['entries']=sorted(os.listdir(fd));result[str(p)]=d
                for n in d['entries']:visit(p/n)
            else:
                chunks=[]
                while True:
                    b=os.read(fd,65536)
                    if not b:break
                    chunks.append(b)
                data=b''.join(chunks);d['bytes_hex']=data.hex();d['sha256']=hashlib.sha256(data).hexdigest();result[str(p)]=d
        finally:os.close(fd)
    visit(Path(root));return result

def seed(p,kind,body=b'SOURCE alpha beta\n'):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    if kind=='file':p.write_bytes(body)
    else:
        p.mkdir()
        if kind=='nonempty':(p/'child').write_bytes(body)
    for q in [p,*p.rglob('*')] if p.is_dir() else [p]:os.setxattr(q,'user.task135',b'ORIGINAL-NONEMPTY-XATTR')

def call(interface,src,dst,task='task135',dirfds=False):
    src=str(src);dst=str(dst);fds=[]
    try:
        if interface.startswith('patch-'):
            os.environ['HERMES_NATIVE_FILE_READ']=interface[-1]
            from tools import file_tools as ft
            from tools.registry import registry
            from tools.terminal_tool import record_session_cwd
            record_session_cwd(task,os.getcwd());assert registry.get_entry('patch').handler is ft._handle_patch
            args={'mode':'patch','patch':'*** Begin Patch\n*** Move File: '+src+' -> '+dst+'\n*** End Patch\n'}
            raw=registry.dispatch('patch',args,task_id=task,session_id=task);d=json.loads(raw) if isinstance(raw,str) else raw
            return {'ok':d.get('success') is True and not d.get('error'),'result':d,'args':args,'backend_id':id(ft._get_file_ops(task)),'native_fast_path':ft._get_file_ops(task)._native_read_enabled()}
        if interface=='mv':
            p=subprocess.run(['/bin/sh','-c','exec mv -- "$1" "$2"','task135',src,dst],capture_output=True,text=True,timeout=30)
            return {'ok':p.returncode==0,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
        if interface in ('rename','replace'):
            if dirfds:
                for p in (src,dst):fds.append(os.open(os.path.dirname(p),os.O_RDONLY|os.O_DIRECTORY))
                getattr(os,interface)(os.path.basename(src),os.path.basename(dst),src_dir_fd=fds[0],dst_dir_fd=fds[1])
            else:getattr(os,interface)(src,dst)
        elif interface=='shutil':shutil.move(src,dst)
        elif interface.startswith('raw-'):
            name=interface[4:];flag=0
            if name.startswith('renameat2-'):flag=int(name.split('-')[-1]);name='renameat2'
            lib=C.CDLL(None,use_errno=True);lib.syscall.restype=C.c_long
            sec=C.CDLL('libseccomp.so.2');sec.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];sec.seccomp_syscall_resolve_name.restype=C.c_int
            nr=sec.seccomp_syscall_resolve_name(name.encode());assert nr>=0
            a=b=-100
            if dirfds:
                for p in (src,dst):fds.append(os.open(os.path.dirname(p),os.O_RDONLY|os.O_DIRECTORY))
                a,b=fds;src=os.path.basename(src);dst=os.path.basename(dst)
            x=C.c_char_p(os.fsencode(src));y=C.c_char_p(os.fsencode(dst));C.set_errno(0)
            args=[x,y] if name=='rename' else [C.c_int(a),x,C.c_int(b),y]+([C.c_uint(flag)] if name=='renameat2' else [])
            ret=lib.syscall(C.c_long(nr),*args);e=C.get_errno()
            return {'ok':ret==0,'return':ret,'errno':e,'error':os.strerror(e) if ret else None,'syscall':name,'flags':flag,'dirfds':dirfds}
        else:raise AssertionError(interface)
        return {'ok':True}
    except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e)}
    except shutil.Error as e:return {'ok':False,'error':str(e),'exception':'shutil.Error'}
    finally:
        for fd in fds:os.close(fd)

def move_effect(src,dst,old,interface):
    """Raw semantics, not actor booleans. mv/shutil may copy; rename must retain inode."""
    src=Path(src);dst=Path(dst);after=snapshot(dst)
    original=old[str(src)]
    actual=after.get(str(dst),{})
    if src.exists() or src.is_symlink():return False
    if original.get('symlink'):return actual.get('symlink') is True and actual.get('st_ino')==original['st_ino']
    if stat.S_ISDIR(original['st_mode']):
        return dst.is_dir() and sorted(p.name for p in dst.iterdir())==original['entries'] and (interface in ('mv','shutil') or actual['st_ino']==original['st_ino'])
    return actual.get('bytes_hex')==original['bytes_hex'] and (interface in ('mv','shutil') or actual.get('st_ino')==original['st_ino'])

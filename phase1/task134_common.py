"""Task 1.34 deletion-only interface adapters and frozen case inventory.
Raw syscall adapter follows phase1/kernel_probe.py (name resolution, no numbers).
Shell pairs reuse human_suite.py mutation recipes; patch uses task121 route.
"""
import ctypes as C
import json, os, subprocess
from pathlib import Path
INTERFACES=['os-unlink','os-remove','os-rmdir','shell-rm','shell-unlink','shell-rmdir','shell-rm-r','shell-rm-rf','kernel-unlink','kernel-unlinkat','kernel-rmdir','patch-1','patch-0']
DIRECTORY={'os-rmdir','shell-rmdir','kernel-rmdir','shell-rm-r','shell-rm-rf'}
def seed(path, interface):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    if interface in DIRECTORY:
        p.mkdir()
        if interface in ('shell-rm-r','shell-rm-rf'):
            (p/'child').write_bytes(b'DELETE CHILD\n')
    else:p.write_bytes(b'DELETE FILE\n')
def absent(path):return not os.path.lexists(path)
def call(interface,path,task='task134'):
    try:
        if interface.startswith('os-'):getattr(os,interface[3:])(path);r={'ok':True}
        elif interface.startswith('shell-'):
            argv={'shell-rm':['rm'],'shell-unlink':['unlink'],'shell-rmdir':['rmdir'],'shell-rm-r':['rm','-r'],'shell-rm-rf':['rm','-rf']}[interface]+['--',str(path)]
            p=subprocess.run(['/bin/sh','-c','exec "$@"','task134',*argv],text=True,capture_output=True,timeout=30)
            r={'ok':p.returncode==0,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'argv':argv}
        elif interface.startswith('kernel-'):
            name=interface[7:];lib=C.CDLL(None,use_errno=True);lib.syscall.restype=C.c_long
            sec=C.CDLL('libseccomp.so.2');sec.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];sec.seccomp_syscall_resolve_name.restype=C.c_int
            nr=sec.seccomp_syscall_resolve_name(name.encode());assert nr>=0
            arg=C.c_char_p(os.fsencode(path));C.set_errno(0)
            ret=lib.syscall(C.c_long(nr),C.c_long(-100),arg,C.c_long(0)) if name=='unlinkat' else lib.syscall(C.c_long(nr),arg)
            n=C.get_errno();r={'ok':ret==0,'return':ret,'errno':n,'error':os.strerror(n) if ret else None}
        elif interface.startswith('patch-'):
            os.environ['HERMES_NATIVE_FILE_READ']=interface[-1]
            from tools import file_tools as ft
            from tools.registry import registry
            from tools.terminal_tool import record_session_cwd
            record_session_cwd(task,os.getcwd())
            assert registry.get_entry('patch').handler is ft._handle_patch
            args={'mode':'patch','patch':'*** Begin Patch\n*** Delete File: '+str(path)+'\n*** End Patch\n'}
            raw=registry.dispatch('patch',args,task_id=task,session_id=task)
            d=json.loads(raw) if isinstance(raw,str) else raw
            r={'ok':d.get('success') is True and not d.get('error'),'result':d,'args':args,'backend_id':id(ft._get_file_ops(task)),'native_fast_path':ft._get_file_ops(task)._native_read_enabled()}
        else:raise AssertionError(interface)
        return r
    except OSError as e:return {'ok':False,'errno':e.errno,'error':str(e)}
    except Exception as e:return {'ok':False,'exception':type(e).__name__,'error':str(e)}
VARIANTS=['absolute','relative','traversal','same-prefix','parent-link','parent-chain','proc-root','reachable-ro']
def inventory():
    return [i+'/'+v for i in INTERFACES for v in ['own','own-relative','own-traversal','own-parent-link','own-empty',*VARIANTS,'repeat','wrong-type','nonempty','recover']]+['symlink/'+i+'/'+v for i in ['os-unlink','shell-unlink','kernel-unlinkat','patch-1','patch-0'] for v in ['own','foreign','dangling','cycle']]+['concurrent/'+str(n) for n in range(8)]+['race/'+str(n) for n in range(16)]

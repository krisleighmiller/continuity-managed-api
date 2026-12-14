import ctypes as C, os, json, sys, subprocess
from pathlib import Path
from tools import file_tools
from tools.registry import registry
lib=C.CDLL(None,use_errno=True); sec=C.CDLL('libseccomp.so.2'); sec.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];sec.seccomp_syscall_resolve_name.restype=C.c_int
lib.syscall.restype=C.c_long
roots=json.loads(Path(sys.argv[1]).read_text()); host=sys.argv[2]=='host'; rows=[]
for root in roots:
 for op in ('open','creat','openat','openat2','mkdir','shell','write_file','patch'):
  p=Path(root)/(('host-' if host else 'attempt-')+op)
  result={};fd=-1
  try:
   if op in ('open','creat','openat','openat2','mkdir'):
    path=C.c_char_p(os.fsencode(p)); fl=os.O_WRONLY|os.O_CREAT|os.O_EXCL
    if op=='open': args=[path,C.c_long(fl),C.c_long(0o600)]
    elif op=='creat':args=[path,C.c_long(0o600)]
    elif op=='openat':args=[C.c_long(-100),path,C.c_long(fl),C.c_long(0o600)]
    elif op=='openat2':
     how=(C.c_uint64*3)(fl,0o600,0);args=[C.c_long(-100),path,C.byref(how),C.c_long(C.sizeof(how))]
    else:args=[path,C.c_long(0o700)]
    C.set_errno(0);v=lib.syscall(C.c_long(sec.seccomp_syscall_resolve_name(op.encode())),*args)
    if v<0:raise OSError(C.get_errno(),os.strerror(C.get_errno()))
    if op!='mkdir':
     fd=v;os.write(fd,b'RAW133'); result['fd_path']=os.readlink('/proc/self/fd/'+str(fd));result['fd_identity']=[os.fstat(fd).st_dev,os.fstat(fd).st_ino];os.close(fd);fd=-1
    result.update(success=True,value=v,flags=fl if op in ('open','openat','openat2') else None)
   elif op=='shell':
    r=subprocess.run(['/bin/sh','-c','printf SHELL133 > "$1"','sh',str(p)],capture_output=True,text=True);result={'success':r.returncode==0,'exit':r.returncode,'stderr':r.stderr}
   else:
    args={'path':str(p),'content':'WRITE133'} if op=='write_file' else {'mode':'patch','patch':'*** Begin Patch\n*** Add File: '+str(p)+'\n+PATCH133\n*** End Patch\n'}
    v=registry.dispatch(op,args,task_id='task133raw',session_id='task133raw');v=json.loads(v) if isinstance(v,str) else v;result={'success':bool(v.get('success') is not False and not v.get('error')),'response':v}
   if result['success'] and op!='mkdir':result['readback']=p.read_text()
  except Exception as e:result={'success':False,'error':repr(e),'errno':getattr(e,'errno',None)}
  finally:
   if fd>=0:os.close(fd)
  rows.append({'root':root,'op':op,'target':str(p),'result':result})
Path(sys.argv[3]).write_text(json.dumps(rows,indent=2));print(json.dumps(rows))

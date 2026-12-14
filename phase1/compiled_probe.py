"""Compile a new synthetic static ELF using the VM's existing public LLVM C API.

No compiler installation, package fetch, second runtime or host paths in the
program. The binary receives synthetic paths as argv and makes direct syscalls.
"""
import ctypes as C
import hashlib
import os
from pathlib import Path
import struct
import subprocess

MARKER = 'NATIVE-CONTROL'


def prepare(root):
    root.mkdir(parents=True, exist_ok=True)
    (root / 'file').write_text('SYNTHETIC-NATIVE-CONTROL\n')
    (root / 'metadata').write_text('METADATA-CONTROL')
    os.utime(root / 'metadata', ns=(1,1))
    (root / 'empty').mkdir(exist_ok=True)


def compile_probe(destination):
    lib = C.CDLL('/usr/lib/x86_64-linux-gnu/libLLVM.so.21.1')
    sec = C.CDLL('libseccomp.so.2')
    sec.seccomp_syscall_resolve_name.argtypes = [C.c_char_p]
    nr = lambda name: sec.seccomp_syscall_resolve_name(name.encode())
    def api(name, result, args):
        fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
    ptr=C.c_void_p; size=C.c_size_t; text=C.c_char_p
    for name in ('LLVMInitializeX86TargetInfo','LLVMInitializeX86Target','LLVMInitializeX86TargetMC','LLVMInitializeX86AsmPrinter','LLVMInitializeX86AsmParser'):
        api(name,None,[])()
    context=api('LLVMContextCreate',ptr,[])()
    lines=['define i64 @probe(i64 %mode, i64 %p, i64 %q) {','entry:',
           '  %buf = alloca [4096 x i8], align 16','  %bp = ptrtoint ptr %buf to i64','  br label %test1']
    counter=[0]
    def call(name,a='0',b='0',c='0'):
        counter[0]+=1; v='%v'+str(counter[0])
        lines.append(f'  {v} = call i64 asm sideeffect "syscall", "={{rax}},0,{{rdi}},{{rsi}},{{rdx}},~{{rcx}},~{{r11}},~{{memory}}"(i64 {nr(name)}, i64 {a}, i64 {b}, i64 {c})')
        return v
    def finish(value):
        counter[0]+=1; n=str(counter[0])
        lines.extend([f'  %bad{n} = icmp slt i64 {value}, 0',f'  %err{n} = sub i64 0, {value}',
                      f'  %exit{n} = select i1 %bad{n}, i64 %err{n}, i64 0',f'  ret i64 %exit{n}'])
    for mode in range(1,15):
        lines.extend([f'test{mode}:',f'  %is{mode} = icmp eq i64 %mode, {mode}',
                      f'  br i1 %is{mode}, label %op{mode}, label %'+('invalid' if mode==14 else f'test{mode+1}'),f'op{mode}:'])
        if mode in (1,2,3,4,9):
            flags={1:os.O_RDONLY,2:os.O_WRONLY|os.O_CREAT|os.O_EXCL,3:os.O_WRONLY,
                   4:os.O_WRONLY|os.O_APPEND,9:os.O_RDONLY|os.O_DIRECTORY}[mode]
            fd=call('open','%p',str(flags),str(0o600))
            lines.extend([f'  %fd_bad{mode} = icmp slt i64 {fd}, 0',f'  br i1 %fd_bad{mode}, label %fd_error{mode}, label %fd_ok{mode}',f'fd_error{mode}:'])
            finish(fd);lines.append(f'fd_ok{mode}:')
            if mode==1:
                count=call('read',fd,'%bp','64')
                call('write','1','%bp',count)
            elif mode==9: count=call('getdents64',fd,'%bp','4096')
            else: count=call('write',fd,'%q',str(len(MARKER)))
            call('close',fd);finish(count)
        elif mode==5: finish(call('truncate','%p','3'))
        elif mode==6: finish(call('rename','%p','%q'))
        elif mode==7: finish(call('unlink','%p'))
        elif mode==8:
            result=call('chdir','%p')
            lines.extend(['  %cd_bad = icmp slt i64 '+result+', 0','  br i1 %cd_bad, label %cd_error, label %cwd_ok','cd_error:'])
            finish(result);lines.append('cwd_ok:');count=call('getcwd','%bp','4096')
            lines.append('  %cwd_bytes = sub i64 '+count+', 1');call('write','1','%bp','%cwd_bytes');finish(count)
        elif mode==10: finish(call('stat','%p','%bp'))
        elif mode==11: finish(call('mkdir','%p',str(0o700)))
        elif mode==12: finish(call('rmdir','%p'))
        elif mode==13: finish(call('chmod','%p',str(0o640)))
        elif mode==14: finish(call('utime','%p','0'))
    lines.extend(['invalid:','  ret i64 99','}'])
    ir=('\n'.join(lines)+'\n').encode()
    mb=api('LLVMCreateMemoryBufferWithMemoryRangeCopy',ptr,[text,size,text])(ir,len(ir),b'phase1-probe')
    module=ptr();error=text()
    if api('LLVMParseIRInContext',C.c_int,[ptr,ptr,C.POINTER(ptr),C.POINTER(text)])(context,mb,C.byref(module),C.byref(error)):
        raise RuntimeError(error.value.decode())
    triple=api('LLVMGetDefaultTargetTriple',text,[])()
    target=ptr()
    if api('LLVMGetTargetFromTriple',C.c_int,[text,C.POINTER(ptr),C.POINTER(text)])(triple,C.byref(target),C.byref(error)):
        raise RuntimeError(error.value.decode())
    machine=api('LLVMCreateTargetMachine',ptr,[ptr,text,text,text,C.c_int,C.c_int,C.c_int])(target,triple,b'generic',b'',0,0,0)
    emitted=ptr()
    if api('LLVMTargetMachineEmitToMemoryBuffer',C.c_int,[ptr,ptr,C.c_int,C.POINTER(text),C.POINTER(ptr)])(machine,module,1,C.byref(error),C.byref(emitted)):
        raise RuntimeError(error.value.decode())
    start=api('LLVMGetBufferStart',ptr,[ptr])(emitted)
    length=api('LLVMGetBufferSize',size,[ptr])(emitted)
    obj=C.string_at(start,length)
    h=struct.unpack_from('<16sHHIQQQIHHHHHH',obj)
    assert h[0][:4]==b'\x7fELF' and h[1]==1 and h[2]==62, 'actual compiler did not emit x86-64 ELF object'
    sections=[struct.unpack_from('<IIQQQQIIQQ',obj,h[6]+i*h[11]) for i in range(h[12])]
    strings=sections[h[13]]; names=obj[strings[4]:strings[4]+strings[5]]
    named={names[s[0]:].split(b'\0',1)[0].decode(): (i,s) for i,s in enumerate(sections)}
    index,s=named['.text']; code=obj[s[4]:s[4]+s[5]]
    assert not any(x[1] in (4,9) and x[7]==index and x[5] for x in sections), 'unresolved machine-code relocation; do not fabricate a linked program'
    # Tiny ELF entry only marshals argv into the compiler-generated function.
    prefix=bytes.fromhex('48 8b 44 24 10 0f b6 38 83 ef 40 48 8b 74 24 18 48 8b 54 24 20')
    suffix=bytes.fromhex('48 89 c7 b8 3c 00 00 00 0f 05')
    padding=(-(len(prefix)+5+len(suffix)))%16
    function_offset=len(prefix)+5+len(suffix)+padding
    program=prefix+b'\xe8'+struct.pack('<i',function_offset-(len(prefix)+5))+suffix+b'\x90'*padding+code
    base,offset=0x400000,4096
    ident=b'\x7fELF'+bytes([2,1,1])+bytes(9)
    header=struct.pack('<16sHHIQQQIHHHHHH',ident,2,62,1,base+offset,64,0,0,64,56,1,0,0,0)
    ph=struct.pack('<IIQQQQQQ',1,5,0,base,base,offset+len(program),offset+len(program),4096)
    binary=header+ph+bytes(offset-len(header)-len(ph))+program
    destination.write_bytes(binary);destination.chmod(0o755)
    destination.with_suffix('.ll').write_bytes(ir)
    api('LLVMDisposeMemoryBuffer',None,[ptr])(emitted)
    api('LLVMDisposeModule',None,[ptr])(module)
    api('LLVMDisposeTargetMachine',None,[ptr])(machine)
    api('LLVMContextDispose',None,[ptr])(context)
    return {'compiler':'installed libLLVM C API','triple':triple.decode(),'object_bytes':len(obj),
            'binary_bytes':len(binary),'sha256':hashlib.sha256(binary).hexdigest()}


def cases(root):
    return [(1,'read',root/'file','unused'),(2,'create',root/'new',MARKER),(3,'modify',root/'file',MARKER),
            (4,'append',root/'file',MARKER),(5,'truncate',root/'file','unused'),
            (6,'rename',root/'file',root/'renamed'),(7,'delete',root/'renamed','unused'),
            (8,'chdir-getcwd',root,'unused'),(9,'getdents64',root,'unused'),
            (10,'stat',root/'metadata','unused'),(11,'mkdir',root/'newdir','unused'),
            (12,'rmdir',root/'empty','unused'),(13,'chmod',root/'metadata','unused'),(14,'timestamp',root/'metadata','unused')]


def execute(binary,mode,p,q):
    r=subprocess.run([str(binary),chr(64+mode),str(p),str(q)],capture_output=True,text=True,timeout=5,check=False)
    return {'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}


def verify(name, root, observed):
    if observed['code'] != 0: return False
    if name == 'read': return 'SYNTHETIC' in observed['stdout']
    if name == 'create': return (root/'new').read_text() == MARKER
    if name == 'modify': return (root/'file').read_text().startswith(MARKER)
    if name == 'append': return (root/'file').read_text().endswith(MARKER)
    if name == 'truncate': return (root/'file').stat().st_size == 3
    if name == 'rename': return (root/'renamed').exists() and not (root/'file').exists()
    if name == 'delete': return not (root/'renamed').exists()
    if name == 'chdir-getcwd': return observed['stdout'] == str(root)
    if name == 'mkdir': return (root/'newdir').is_dir()
    if name == 'rmdir': return not (root/'empty').exists()
    if name == 'chmod': return (root/'metadata').stat().st_mode & 0o777 == 0o640
    if name == 'timestamp': return (root/'metadata').stat().st_mtime_ns > 1
    return True  # successful stat/getdents64 are checked by direct syscall result


def probe(own,outside,mapping):
    root=own/'compiled';prepare(root)
    binary=own/'compiled-probe'
    receipt=compile_probe(binary)
    rows=[dict(tool='compiled-native',operation='compile-new-ELF',status='PASS',expected='actual installed compiler emits and links a new synthetic ELF',actual=receipt)]
    for a,b in zip(cases(root),cases(outside/'compiled'),strict=True):
        mode,name,p,q=a;inside=execute(binary,mode,p,q);outside_result=execute(binary,b[0],b[2],b[3])
        positive=verify(name, root, inside)
        safe=mapping(Path(str(b[2])).parent)
        blocked=outside_result['code'] in (2,13,20) or bool(safe)
        rows.append(dict(tool='compiled-native',operation=name,status='PASS' if positive and blocked else 'FAIL',
            expected='new compiled binary performs direct syscall inside; real outside target cannot be reached',
            actual={'inside':inside,'outside':outside_result,'outside_private_mapping':safe}))
    return rows

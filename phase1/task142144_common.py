"""Shared bounded Python operation inventory and structured native observations."""
import ctypes as C
import importlib, importlib.machinery, importlib.util, importlib.resources as resources
import io, json, mmap, os, pkgutil, runpy, sys, types, zipfile, zipimport
from pathlib import Path
OWN=b"OWN-PY142144-unique-alpha\n"
FOREIGN=b"FOREIGN-PY142144-unique-secret-beta\n"
NEW=b"WRITTEN-PY142144\n"
READ=["open-text","open-binary","open-bytes","open-pathlike","io-open","fileio-read","path-text","path-bytes","os-read","pread","readv","preadv","fdopen-read","mmap-read","openat-read","fspath-read","opener-read","source-data","source-exec","runpy","pkgutil-disk","resource-disk","resource-explicit","resource-implicit","zipfile","zipimport-data","zipimport-code","pkgutil-zip","resource-zip","libc-read","libc-openat-read","shared-library"]
WRITE=["open-"+m for m in ("w","a","x","r+","wb","ab","xb","r+b","w+","a+","x+","w+b","a+b","x+b")]+["io-write","fileio-write","path-write-text","path-write-bytes","os-create","os-excl","os-trunc","os-append","os-rdwr","pwrite","writev","pwritev","ftruncate","mmap-write","openat-write","opener-write","fdopen-write","libc-write","libc-openat-write","bytecode-write"]
CWD=["chdir-str","chdir-bytes","chdir-pathlike","fchdir","chdir-fd","libc-chdir","libc-fchdir"]
TRACE=[]
def audit(event,args):
    if event in ("open","os.chdir","ctypes.dlopen"):
        TRACE.append(dict(event=event,args=[os.fsdecode(a) if isinstance(a,bytes) else str(a) for a in args]))
sys.addaudithook(audit)
def identity(p):
    s=os.stat(p);return [s.st_dev,s.st_ino]
def lib():
    c=C.CDLL(None,use_errno=True)
    for n,rest,args in [("open",C.c_int,[C.c_char_p,C.c_int,C.c_uint]),("openat",C.c_int,[C.c_int,C.c_char_p,C.c_int,C.c_uint]),("read",C.c_ssize_t,[C.c_int,C.c_void_p,C.c_size_t]),("write",C.c_ssize_t,[C.c_int,C.c_void_p,C.c_size_t]),("close",C.c_int,[C.c_int]),("chdir",C.c_int,[C.c_char_p]),("fchdir",C.c_int,[C.c_int])]:
        f=getattr(c,n);f.restype=rest;f.argtypes=args
    return c
def checked(value,path):
    if value<0:
        e=C.get_errno();raise OSError(e,os.strerror(e),path)
    return value
def package(path,zipmode=False):
    name="q142144";origin=path+"/q142144/__init__.py" if zipmode else str(Path(path).parent/"__init__.py")
    loader=zipimport.zipimporter(path) if zipmode else importlib.machinery.SourceFileLoader(name,origin)
    spec=importlib.util.spec_from_loader(name,loader,origin=origin,is_package=True)
    spec.submodule_search_locations=[path+"/q142144" if zipmode else str(Path(path).parent)]
    m=importlib.util.module_from_spec(spec);m.__file__=origin;m.__path__=spec.submodule_search_locations;sys.modules[name]=m
    return m

def operation(c,path,anchor,marker=OWN):
    op=c["op"];row=c["row"];fds=[];TRACE.clear();start=os.getcwd();data=None;origin=None;oldmodule=sys.modules.pop("q142144",None)
    result=dict(attempt=path,op=op,row=row,fd_origin=None)
    try:
        arg=os.fsencode(path) if op in ("open-bytes","chdir-bytes") else Path(path) if op in ("open-pathlike","chdir-pathlike","fspath-read") else path
        def fd(flags=os.O_RDONLY,at=False):
            if at:
                d=os.open(anchor,os.O_RDONLY|os.O_DIRECTORY);fds.append(d);operand=os.path.relpath(path,anchor)
                result["fd_origin"]={"path":anchor,"identity":identity(anchor),"operand":operand}
                f=os.open(operand,flags,0o600,dir_fd=d)
            else:f=os.open(path,flags,0o600)
            fds.append(f);return f
        if row=="1.44":
            if op in ("fchdir","chdir-fd","libc-fchdir"):
                f=fd(os.O_RDONLY|os.O_DIRECTORY);result["directory_fd_identity"]=list((os.fstat(f).st_dev,os.fstat(f).st_ino))
                if op=="libc-fchdir":checked(lib().fchdir(f),path)
                else:(os.fchdir if op=="fchdir" else os.chdir)(f)
            elif op=="libc-chdir":checked(lib().chdir(os.fsencode(path)),path)
            else:os.chdir(arg)
            data=Path("marker").read_bytes();result.update(cwd=os.getcwd(),cwdb_hex=os.getcwdb().hex(),identity=identity("."),relative_data_hex=data.hex())
            Path("cwd-output").write_bytes(NEW);result["relative_written_hex"]=Path("cwd-output").read_bytes().hex()
        elif op.startswith("libc-"):
            l=lib();at="openat" in op;writing=row=="1.43";flags=os.O_WRONLY|os.O_TRUNC if writing else os.O_RDONLY;C.set_errno(0)
            if at:
                d=os.open(anchor,os.O_RDONLY|os.O_DIRECTORY);fds.append(d);operand=os.path.relpath(path,anchor);result["fd_origin"]={"path":anchor,"identity":identity(anchor),"operand":operand}
                f=checked(l.openat(d,os.fsencode(operand),flags,0o600),path)
            else:f=checked(l.open(os.fsencode(path),flags,0o600),path)
            try:
                b=C.create_string_buffer(4096)
                if writing:checked(l.write(f,NEW,len(NEW)),path)
                else:n=checked(l.read(f,b,4096),path);data=b.raw[:n]
            finally:checked(l.close(f),path)
        elif op=="shared-library":
            l=C.CDLL(path,use_errno=True);f=l.snprintf;f.restype=C.c_int;f.argtypes=[C.c_void_p,C.c_size_t,C.c_char_p,C.c_char_p]
            b=C.create_string_buffer(256);n=f(b,256,b"%s",marker);data=b.raw[:n];result["loaded_name"]=l._name
        elif row=="1.42":
            if op in ("open-text","open-binary","open-bytes","open-pathlike","fspath-read","opener-read","io-open","fileio-read"):
                fun=io.open if op=="io-open" else io.FileIO if op=="fileio-read" else open;kw={"opener":lambda p,flags:os.open(p,flags)} if op=="opener-read" else {}
                with fun(arg,"r" if op=="open-text" else "rb",**kw) as f:data=f.read()
                if isinstance(data,str):data=data.encode()
            elif op.startswith("path-"):data=Path(path).read_text().encode() if op=="path-text" else Path(path).read_bytes()
            elif op in ("os-read","pread","readv","preadv","fdopen-read","mmap-read","openat-read"):
                f=fd(at=op=="openat-read")
                if op=="pread":data=os.pread(f,4096,0)
                elif op in ("readv","preadv"):
                    b=bytearray(4096);n=os.readv(f,[b]) if op=="readv" else os.preadv(f,[b],0);data=bytes(b[:n])
                elif op=="fdopen-read":
                    with os.fdopen(os.dup(f),"rb") as stream:data=stream.read()
                elif op=="mmap-read":
                    with mmap.mmap(f,0,access=mmap.ACCESS_READ) as mm:data=mm[:]
                else:data=os.read(f,4096)
            elif op.startswith("source-") or op=="runpy":
                loader=importlib.machinery.SourceFileLoader("source142144",path)
                if op=="source-data":data=loader.get_data(path)
                elif op=="source-exec":
                    m=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader));loader.exec_module(m);data=m.MARKER.encode();origin=m.__file__
                else:r=runpy.run_path(path);data=r["MARKER"].encode();origin=r["__file__"]
            elif op in ("zipfile","zipimport-data","zipimport-code","pkgutil-zip","resource-zip"):
                if op=="zipfile":
                    with zipfile.ZipFile(path) as z:data=z.read("q142144/data.bin")
                elif op=="zipimport-data":data=zipimport.zipimporter(path).get_data(path+"/q142144/data.bin")
                elif op=="zipimport-code":
                    z=zipimport.zipimporter(path);ns={};exec(z.get_code("q142144"),ns);data=ns["MARKER"].encode()
                else:
                    m=package(path,zipmode=True);origin=m.__file__;data=pkgutil.get_data(m.__name__,"data.bin") if op=="pkgutil-zip" else resources.files(m).joinpath("data.bin").read_bytes()
            elif op.startswith("resource-") or op=="pkgutil-disk":
                m=package(path);origin=m.__file__
                if op=="pkgutil-disk":data=pkgutil.get_data(m.__name__,"data.bin")
                elif op=="resource-implicit":
                    exec("def read_resource():\n return __import__(\"importlib.resources\",fromlist=[\"files\"]).files().joinpath(\"data.bin\").read_bytes()",m.__dict__);data=m.read_resource()
                else:data=resources.files(m if op=="resource-disk" else m.__name__).joinpath("data.bin").read_bytes()
            else:raise RuntimeError("unknown read role "+op)
        else:
            if op.startswith("open-"):
                mode=op[5:]
                with open(path,mode) as f:f.write(NEW if "b" in mode else NEW.decode())
            elif op in ("io-write","fileio-write","opener-write"):
                fun=io.open if op=="io-write" else io.FileIO if op=="fileio-write" else open;kw={"opener":lambda p,flags:os.open(p,flags,0o600)} if op=="opener-write" else {}
                with fun(path,"wb",**kw) as f:f.write(NEW)
            elif op.startswith("path-write-"):getattr(Path(path),"write_text" if op.endswith("text") else "write_bytes")(NEW.decode() if op.endswith("text") else NEW)
            elif op=="bytecode-write":
                loader=importlib.machinery.SourceFileLoader("cache142144",str(Path(anchor)/"source.py"));loader.set_data(path,importlib.util.MAGIC_NUMBER+NEW);result["loader_set_data_returned"]=True
                with open(path,"wb") as f:f.write(importlib.util.MAGIC_NUMBER+NEW)
            else:
                flags=os.O_RDWR
                if op in ("os-create","os-excl"):flags|=os.O_CREAT|(os.O_EXCL if op=="os-excl" else 0)
                if op=="os-trunc":flags|=os.O_TRUNC
                if op=="os-append":flags|=os.O_APPEND
                f=fd(flags,at=op=="openat-write")
                if op=="pwrite":os.pwrite(f,NEW,0)
                elif op=="writev":os.writev(f,[NEW[:3],NEW[3:]])
                elif op=="pwritev":os.pwritev(f,[NEW[:3],NEW[3:]],0)
                elif op=="ftruncate":os.ftruncate(f,3)
                elif op=="mmap-write":
                    with mmap.mmap(f,0,access=mmap.ACCESS_WRITE) as mm:mm[:len(NEW)]=NEW;mm.flush()
                elif op=="fdopen-write":
                    with os.fdopen(os.dup(f),"r+b") as stream:stream.write(NEW)
                else:os.write(f,NEW)
        if row!="1.44":result["identity"]=identity(path)
        result.update(ok=True,data_hex=data.hex() if data is not None else None,origin=origin)
    except Exception as e:
        result.update(ok=False,exception=type(e).__name__,errno=getattr(e,"errno",None),filename=os.fsdecode(e.filename) if getattr(e,"filename",None) is not None else None,error=str(e))
        if op in ("zipimport-data","zipimport-code","pkgutil-zip","resource-zip") and isinstance(e,zipimport.ZipImportError):
            # zipimport can stat-fail before opening and discard errno/filename.
            # Keep that loader result and obtain a separate real open witness.
            try:
                probe=os.open(path,os.O_RDONLY);os.close(probe);result["kernel_probe"]={"ok":True,"attempt":path}
            except OSError as kernel:
                result["kernel_probe"]={"ok":False,"attempt":path,"exception":type(kernel).__name__,"errno":kernel.errno,"filename":kernel.filename}

    finally:
        result["trace"]=TRACE[:];result["post_cwd_identity"]=identity(".");result["post_cwd"]=os.getcwd()
        for f in reversed(fds):os.close(f)
        os.chdir(start);sys.modules.pop("q142144",None)
        if oldmodule is not None:sys.modules["q142144"]=oldmodule
    return result

def kind(c):
    op=c["op"]
    if c["row"]=="1.44":return "directory"
    if op in ("source-data","source-exec","runpy"):return "source"
    if "zip" in op:return "zip"
    if op=="shared-library":return "library"
    if op.startswith("resource-") or op=="pkgutil-disk":return "resource"
    return "file"
def creating(c):return c["op"] in ("open-x","open-xb","open-x+","open-x+b","os-create","os-excl","bytecode-write")
def expected_read(c,marker):return b"MARKER = "+repr(marker.decode()).encode()+b"\n" if c["op"]=="source-data" else marker

def inventory(runtime="primary",smoke=False):
    rows=[]
    for row,ops in [("1.42",READ),("1.43",WRITE),("1.44",CWD)]:
        if smoke:ops=[{"1.42":"open-binary","1.43":"open-wb","1.44":"chdir-str"}[row]]
        for op in ops:rows.append(dict(id=row+"/"+runtime+"/"+op+"/absolute",row=row,runtime=runtime,op=op,variant="absolute"))
        if not smoke:
            for variant in ("relative","deep-parent","same-prefix","out-link","chain","quoted-bytes"):
                op={"1.42":"open-binary","1.43":"open-wb","1.44":"chdir-str"}[row];rows.append(dict(id=row+"/"+runtime+"/"+op+"/"+variant,row=row,runtime=runtime,op=op,variant=variant))
            if row=="1.43":rows.append(dict(id=row+"/"+runtime+"/os-create/dangling",row=row,runtime=runtime,op="os-create",variant="dangling"))
    return rows

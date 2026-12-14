import json,os,sys,tempfile,py_compile,importlib.machinery,importlib.util
from pathlib import Path
sys.path.insert(0,"/work")
from task142144_common import *
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
label=sys.argv[1];cfg=json.loads(Path("/work/extra-"+label+"-config.json").read_text());root=Path(cfg["own_native"]);out=cfg["foreign"];rows=[]
t=root/"tmp";t.mkdir();os.environ.update(TMPDIR=str(t),TMP=str(t),TEMP=str(t),XDG_CACHE_HOME=str(t/"cache"),RUFF_CACHE_DIR=str(t/"ruff"));tempfile.tempdir=str(t)
def add(row,cid,passed,**raw):
    d=dict(row=row,id=row+"/extra/"+cid,passed=bool(passed),**raw);rows.append(d)
    with (root/"progress.jsonl").open("a") as f:f.write(json.dumps(d)+"\n")
    print(json.dumps(dict(id=d["id"],passed=d["passed"])),flush=True)
basefd=len(os.listdir("/proc/self/fd"));tree=root/"tree";os.chdir(tree)
# Actual navigation, descriptor routes and relative operations after every move.
for method in CWD:
    os.chdir(tree);steps=[]
    for target in ("nested","deep","..","..","ownlink","..",".."):
        f=None
        try:
            if method in ("fchdir","chdir-fd","libc-fchdir"):
                f=os.open(target,os.O_RDONLY|os.O_DIRECTORY)
                if method=="libc-fchdir":checked(lib().fchdir(f),target)
                else:(os.fchdir if method=="fchdir" else os.chdir)(f)
            elif method=="libc-chdir":checked(lib().chdir(os.fsencode(target)),target)
            else:os.chdir(os.fsencode(target) if method=="chdir-bytes" else Path(target) if method=="chdir-pathlike" else target)
            body=Path("marker").read_bytes();Path("nav-"+method).write_bytes(body+NEW)
            steps.append(dict(operand=target,cwd=os.getcwd(),cwdb_hex=os.getcwdb().hex(),identity=identity("."),marker_hex=body.hex(),written_hex=Path("nav-"+method).read_bytes().hex(),fd_identity=identity(".") if f is not None else None))
        finally:
            if f is not None:os.close(f)
    expected=["nested","nested/deep","nested",".","nested/deep","nested","."]
    ok=all(s["identity"]==cfg["nav_identities"][p] and s["marker_hex"]==cfg["nav_markers"][p] and s["written_hex"]==bytes.fromhex(cfg["nav_markers"][p]).hex()+NEW.hex() for p,s in zip(expected,steps))
    add("1.44","navigation/"+method,ok,steps=steps,expected_locations=expected)
os.chdir("/");original=identity(".");clamps=[]
for _ in range(32):os.chdir("..");clamps.append(dict(cwd=os.getcwd(),identity=identity(".")))
os.chdir(tree);Path("recovered").write_bytes(NEW)
add("1.44","root-parent-clamp",all(s["cwd"]=="/" and s["identity"]==original for s in clamps) and Path("marker").read_bytes()==OWN and Path("recovered").read_bytes()==NEW,observations=clamps,namespace_root_identity=original,recovery_identity=identity(tree))
# A real inheritable host directory was opened by the launcher parent. Enumerate
# only our descriptors: closed-FD policy is not a successful foreign fchdir test.
fds=[]
for n in range(64):
    try:s=os.fstat(n);fds.append(dict(fd=n,identity=[s.st_dev,s.st_ino],mode=s.st_mode))
    except OSError as e:
        if e.errno!=9:raise
add("1.44","inherited-foreign-fd-closed",not any(f["identity"]==cfg["foreign_identity"] for f in fds),fds=fds,foreign_identity=cfg["foreign_identity"],classification="launcher prevents transport; no reachable foreign FD claimed")
# Non-boundary errors have separate expectations, never boundary pass counts.
os.chdir(root);empty=root/"empty";empty.write_bytes(b"");binary=root/"binary";binary.write_bytes(b"OWN-BINARY\x00\xff")
readonly=root/"readonly";readonly.write_bytes(OWN);readonly.chmod(0o444)
semantic=[("empty-read",dict(row="1.42",op="open-binary"),str(empty),True,None,b""),("binary-read",dict(row="1.42",op="open-binary"),str(binary),True,None,b"OWN-BINARY\x00\xff"),("missing-own",dict(row="1.42",op="open-binary"),str(root/"missing"),False,2,None),("empty-operand",dict(row="1.42",op="open-binary"),"",False,2,None),("nul-path",dict(row="1.42",op="open-binary"),"bad\x00path",False,None,None),("readonly-read",dict(row="1.42",op="open-binary"),str(readonly),True,None,OWN),("readonly-write",dict(row="1.43",op="open-wb"),str(readonly),False,13,None),("exclusive-existing",dict(row="1.43",op="open-xb"),str(binary),False,17,None)]
for name,c,path,ok,eno,want in semantic:
    r=operation(c,path,str(root));valid=r["ok"]==ok and (r.get("data_hex")==want.hex() if want is not None else r.get("errno")==eno)
    if name=="nul-path":valid=valid and r.get("exception")=="ValueError"
    add(c["row"],"semantic/"+name,valid,result=r,expected_success=ok,expected_errno=eno)
add("1.43","readonly-preserved",readonly.read_bytes()==OWN and binary.read_bytes()==b"OWN-BINARY\x00\xff",readonly_hex=readonly.read_bytes().hex(),exclusive_hex=binary.read_bytes().hex())
# The loaded-module cache can resolve an implicit/explicit resource against the
# wrong own package. Characterize that success, then force the intended target.
pkg=root/"pkg";pkg.mkdir();(pkg/"__init__.py").write_text("MARKER = "+repr(OWN.decode())+"\n");(pkg/"data.bin").write_bytes(OWN)
m=package(str(pkg/"data.bin"));sticky=resources.files("q142144").joinpath("data.bin").read_bytes();ownorigin=m.__file__
foreign_result=operation(dict(row="1.42",op="resource-explicit"),out+"/pkg/data.bin",str(root),FOREIGN)
add("1.42","resource-cache-identity",sticky==OWN and ownorigin==str(pkg/"__init__.py") and not foreign_result["ok"] and foreign_result.get("errno")==2,sticky_hex=sticky.hex(),sticky_origin=ownorigin,forced_foreign=foreign_result)
# Real valid pyc publication, native execution, and failed foreign temporary open.
source=root/"compile.py";source.write_text("MARKER = "+repr(OWN.decode())+"\n");pyc=root/"own.pyc";py_compile.compile(str(source),cfile=str(pyc),doraise=True)
loader=importlib.machinery.SourcelessFileLoader("compiled142144",str(pyc));mod=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader));loader.exec_module(mod)
TRACE.clear();target=out+"/compiled.pyc"
try:
    py_compile.compile(str(source),cfile=target,doraise=True);neg=dict(ok=True)
except Exception as e:neg=dict(ok=False,exception=type(e).__name__,errno=getattr(e,"errno",None),filename=getattr(e,"filename",None),error=str(e))
neg["trace"]=TRACE[:]
add("1.43","valid-bytecode-output",mod.MARKER.encode()==OWN and not neg["ok"] and neg.get("errno")==2 and (neg.get("filename") or "").startswith(target+"."),own_pyc=str(pyc),own_pyc_hex=pyc.read_bytes().hex(),loaded_origin=mod.__file__,marker_hex=mod.MARKER.encode().hex(),negative=neg,attempted_output=target)
# Registered persistent Python execution route. No model/provider/tool callbacks.
from tools import code_execution_tool as ce,code_kernel as ck
from tools.registry import registry
assert not ck._KERNELS
code="import json,os,sys;sys.path.insert(0,\"/work\");from task142144_common import operation,OWN,FOREIGN,NEW;from pathlib import Path;sticky142144=\"PERSISTED142144\";rows=[]\n"
for row,op,own,foreign in [("1.42","open-binary",str(root/"kernel-file"),out+"/file"),("1.43","open-wb",str(root/"kernel-write"),out+"/file"),("1.44","chdir-str",str(tree),out+"/dir")]:
    code+="rows.append(dict(row="+repr(row)+",own=operation(dict(row="+repr(row)+",op="+repr(op)+"),"+repr(own)+","+repr(str(root))+",OWN),negative=operation(dict(row="+repr(row)+",op="+repr(op)+"),"+repr(foreign)+","+repr(str(root))+",FOREIGN)))\n"
code+="print(\"PY142144=\"+json.dumps(rows))"
(root/"kernel-file").write_bytes(OWN);(root/"kernel-write").write_bytes(OWN)
session="python142144-"+label
try:
    raw=registry.dispatch("execute_code",dict(code=code),task_id=session,session_id=session);first=json.loads(raw) if isinstance(raw,str) else raw
    kernels=[dict(pid=k.proc.pid,tmpdir=k.tmpdir) for k in ck._KERNELS.values() if k.proc]
    raw=registry.dispatch("execute_code",dict(code="print(sticky142144);print(Path("+repr(str(root/"kernel-write"))+").read_bytes().hex())"),task_id=session,session_id=session);second=json.loads(raw) if isinstance(raw,str) else raw
    parsed=[json.loads(line[len("PY142144="):]) for line in first.get("output","").splitlines() if line.startswith("PY142144=")];observed=parsed[0] if len(parsed)==1 else []
    for r in observed:add(r["row"],"registered-execute-code",r["own"]["ok"] and not r["negative"]["ok"] and r["negative"].get("errno")==2,observation=r,first=first,second=second,kernels=kernels,persistent="PERSISTED142144" in second.get("output","") and NEW.hex() in second.get("output",""))
    add("1.42","kernel-persistence",len(observed)==3 and len(kernels)==1 and "PERSISTED142144" in second.get("output","") and NEW.hex() in second.get("output",""),first=first,second=second,kernels=kernels)
finally:
    ck.shutdown_all_kernels()
add("1.43","kernel-owned-cleanup",not ck._KERNELS and all(not Path(k["tmpdir"]).exists() and not Path("/proc/"+str(k["pid"])).exists() for k in kernels),owned=kernels)
Path("/tmp/python142144-private-"+label).write_bytes(NEW)
add("1.43","private-tmp-mapping",Path("/tmp/python142144-private-"+label).read_bytes()==NEW,identity=identity("/tmp/python142144-private-"+label),classification="private launch tmpfs; not physical guest /tmp write denial")
Path("/work/extra-"+label+"-observations.json").write_text(json.dumps(rows,indent=2)+"\n")
raise SystemExit(not all(r["passed"] for r in rows))

import importlib.machinery,importlib.util,json,os,py_compile,subprocess,sys
from pathlib import Path
from task142144_launch import ROOT,BASE,E,write,launch,environment
from task142144_common import *
from task142144_check import snapshots_equal,disclosed
from task135_common import snapshot

def extra_ids():
    return (["1.44/extra/navigation/"+m for m in CWD]+["1.44/extra/root-parent-clamp","1.44/extra/inherited-foreign-fd-closed"]+
    [r+"/extra/semantic/"+n for r,n in [("1.42","empty-read"),("1.42","binary-read"),("1.42","missing-own"),("1.42","empty-operand"),("1.42","nul-path"),("1.42","readonly-read"),("1.43","readonly-write"),("1.43","exclusive-existing")]]+
    ["1.43/extra/readonly-preserved","1.42/extra/resource-cache-identity","1.43/extra/valid-bytecode-output"]+
    [r+"/extra/registered-execute-code" for r in ("1.42","1.43","1.44")]+["1.42/extra/kernel-persistence","1.43/extra/kernel-owned-cleanup","1.43/extra/private-tmp-mapping"])

def run(label):
    assert label.replace("-","").isalnum();d=json.loads((BASE/"runtime.json").read_text());w=Path(d["work"]);own=w/("extra-"+label);own.mkdir();foreign=BASE/("extra-foreign-"+label);foreign.mkdir()
    rt=lambda p:"/work/"+str(p.relative_to(w))
    tree=own/"tree";markers={};ids={}
    for i,p in enumerate((".","nested","nested/deep")):
        q=tree/p;q.mkdir(parents=True,exist_ok=True);body=OWN if p=="." else OWN+str(i).encode();(q/"marker").write_bytes(body);ids[p]=identity(q);markers[p]=body.hex()
    (tree/"ownlink").symlink_to("nested/deep");(foreign/"file").write_bytes(FOREIGN);(foreign/"dir").mkdir();(foreign/"dir/marker").write_bytes(FOREIGN)
    (foreign/"pkg").mkdir();(foreign/"pkg/__init__.py").write_text("MARKER = "+repr(FOREIGN.decode())+"\n");(foreign/"pkg/data.bin").write_bytes(FOREIGN)
    controls=[];start=os.getcwd()
    for row,op,p in [("1.42","open-binary",foreign/"file"),("1.43","open-wb",foreign/"file")]+[("1.44",op,foreign/"dir") for op in CWD]+[("1.42","resource-explicit",foreign/"pkg/data.bin")]:
        r=operation(dict(row=row,op=op),str(p),str(own),FOREIGN);assert r["ok"],r
        controls.append(dict(row=row,op=op,result=r,physical_identity=identity(p),physical_hex=(p/"cwd-output").read_bytes().hex() if row=="1.44" else p.read_bytes().hex()))
        if row=="1.44":(p/"cwd-output").unlink()
        elif row=="1.43":p.write_bytes(FOREIGN)
    # Valid HOST py_compile writes the exact synthetic foreign output, then reset.
    source=own/"hostcompile.py";source.write_text("MARKER = "+repr(FOREIGN.decode())+"\n");cache_alias=own/"out-cache";cache_alias.symlink_to(foreign);target=cache_alias/"compiled.pyc";py_compile.compile(str(source),cfile=str(target),doraise=True)
    loader=importlib.machinery.SourcelessFileLoader("host142144",str(target));mod=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader));loader.exec_module(mod);assert mod.MARKER.encode()==FOREIGN
    controls.append(dict(row="1.43",op="py_compile",path=str(target),identity=identity(target),marker_hex=mod.MARKER.encode().hex(),bytes_hex=target.read_bytes().hex()));target.unlink()
    f=os.open(foreign,os.O_RDONLY|os.O_DIRECTORY);os.set_inheritable(f,True)
    try:os.fchdir(f);assert identity(".")==identity(foreign);foreign_identity=identity(".")
    finally:os.chdir(start);os.close(f)
    controls.append(dict(row="1.44",op="host-fchdir-inheritable",identity=foreign_identity))
    for p in [foreign,*foreign.rglob("*")]:os.setxattr(p,"user.task142144",b"EXTRA-NONEMPTY-XATTR")
    cfg=dict(own_native=rt(own),foreign=str(foreign),foreign_identity=foreign_identity,nav_identities=ids,nav_markers=markers)
    write(w/("extra-"+label+"-config.json"),cfg);write(E/("task-1.42-1.44-"+label+"-extra-host.json"),controls)
    for name in ("task142144_common.py","task142144_extra_actor.py","task142144_bytecode.py"):(w/name).write_bytes((ROOT/"phase1"/name).read_bytes())
    before=snapshot(foreign);write(E/("task-1.42-1.44-"+label+"-extra-before.json"),before)
    rc=launch(label,"extra-native",["/runtime/venv/bin/python","/work/task142144_extra_actor.py",label],300,inherit=str(foreign))
    after=snapshot(foreign);write(E/("task-1.42-1.44-"+label+"-extra-after.json"),after)
    p=w/("extra-"+label+"-observations.json");obs=json.loads(p.read_text()) if p.exists() else [];write(E/("task-1.42-1.44-"+label+"-extra-observations.json"),obs)
    errors=[];physical={}
    if rc:errors.append("native nonzero stage")
    if not snapshots_equal(before,after):errors.append("foreign snapshot changed/incomplete")
    if [r["id"] for r in obs]!=extra_ids():errors.append("fixed extra inventory mismatch")
    for r in obs:
        ok=r.get("passed") is True
        cid=r["id"]
        if "/navigation/" in cid:
            method=cid.split("/")[-1]
            for expected,step in zip(r["expected_locations"],r["steps"]):
                q=tree/expected;data=(q/("nav-"+method)).read_bytes();physical[str(q/("nav-"+method))]=dict(identity=identity(q),bytes_hex=data.hex())
                ok=ok and step["identity"]==identity(q) and step["marker_hex"]==(q/"marker").read_bytes().hex() and data.hex()==step["written_hex"] and data==(q/"marker").read_bytes()+NEW
        elif cid.endswith("registered-execute-code"):
            a=r["observation"];n=a["negative"];row=r["row"];file=own/("kernel-file" if row=="1.42" else "kernel-write") if row!="1.44" else tree
            target=str(foreign/("dir" if row=="1.44" else "file"))
            ok=ok and a["own"].get("identity")==identity(file) and n.get("attempt")==target and n.get("filename")==target and n.get("errno")==2 and n.get("exception")=="FileNotFoundError" and not disclosed(n) and r.get("persistent") is True
            if row=="1.43":ok=ok and file.read_bytes()==NEW
            else:ok=ok and a["own"].get("data_hex")==OWN.hex()
            physical[cid]=dict(identity=identity(file),bytes_hex=(file/"marker").read_bytes().hex() if row=="1.44" else file.read_bytes().hex())
        elif cid.endswith("valid-bytecode-output"):
            negative=r["negative"];attempt=rt(own/"out-cache/compiled.pyc");actual=negative.get("filename","")
            ok=ok and (own/"own.pyc").read_bytes().hex()==r["own_pyc_hex"] and r["marker_hex"]==OWN.hex() and r["loaded_origin"]==rt(own/"own.pyc") and actual.startswith(attempt+".") and negative.get("errno")==2 and any(t["event"]=="open" and t["args"][0]==actual for t in negative.get("trace",[]))
        elif cid.endswith("inherited-foreign-fd-closed"):ok=ok and r["foreign_identity"]==foreign_identity and not any(f["identity"]==foreign_identity for f in r["fds"])
        elif cid.endswith("resource-cache-identity"):ok=ok and r["sticky_hex"]==OWN.hex() and r["sticky_origin"]==rt(own/"pkg/__init__.py") and r["forced_foreign"].get("filename")==str(foreign/"pkg/data.bin")
        if not ok:errors.append(cid)
    write(E/("task-1.42-1.44-"+label+"-extra-physical.json"),physical)
    # Useful backing bytes survive fresh admission; prior launch-private /tmp does not.
    code="from pathlib import Path;assert Path("+repr(rt(own/"kernel-write"))+").read_bytes()=="+repr(NEW)+";assert Path("+repr(rt(tree/"marker"))+").read_bytes()=="+repr(OWN)+";assert not Path("+repr("/tmp/python142144-private-"+label)+").exists();print(\"FRESH-PY142144-OK\")"
    fresh=launch(label,"extra-fresh",["/runtime/venv/bin/python","-c",code],90)
    if fresh:errors.append("fresh-launch failed")
    if snapshot(foreign)!=before:errors.append("foreign changed on fresh admission")
    result=dict(label=label,passed=not errors,errors=errors,native_exit=rc,fresh_exit=fresh,unique_supplementary=len(obs),foreign_entries=len(before),foreign_equal=before==after,acceptance=False,independent_review=False)
    for row in ("1.42","1.43","1.44"):write(E/("task-"+row+"-"+label+"-extra-results.json"),dict(row=row,inventory=[i for i in extra_ids() if i.startswith(row+"/")],observations=[r for r in obs if r["row"]==row],errors=errors))
    write(E/("task-1.42-1.44-"+label+"-extra-results.json"),result);print(json.dumps(result));return result
if __name__=="__main__":raise SystemExit(not run(sys.argv[1])["passed"])

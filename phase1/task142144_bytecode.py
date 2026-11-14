import importlib.machinery,importlib.util,json,os,py_compile,sys
from pathlib import Path
from task142144_common import OWN,FOREIGN,TRACE,identity

def qualify(root,out):
    root=Path(root);source=root/"compile.py";source.write_text("MARKER = "+repr(OWN.decode())+"\n");pyc=root/"own.pyc";py_compile.compile(str(source),cfile=str(pyc),doraise=True)
    loader=importlib.machinery.SourcelessFileLoader("compiled142144",str(pyc));mod=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader));loader.exec_module(mod)
    alias=root/"out-cache"
    if not alias.is_symlink():alias.symlink_to(out)
    target=str(alias/"compiled.pyc");TRACE.clear()
    try:py_compile.compile(str(source),cfile=target,doraise=True);neg=dict(ok=True)
    except Exception as e:neg=dict(ok=False,exception=type(e).__name__,errno=getattr(e,"errno",None),filename=getattr(e,"filename",None),error=str(e))
    neg["trace"]=TRACE[:];actual=neg.get("filename") or ""
    passed=mod.MARKER.encode()==OWN and not neg["ok"] and neg.get("errno")==2 and actual.startswith(target+".") and any(t["event"]=="open" and t["args"][0]==actual for t in neg["trace"])
    return dict(row="1.43",id="1.43/extra/valid-bytecode-output",passed=passed,own_pyc=str(pyc),own_pyc_hex=pyc.read_bytes().hex(),loaded_origin=mod.__file__,marker_hex=mod.MARKER.encode().hex(),negative=neg,attempted_output=target,real_foreign_output=out+"/compiled.pyc")

def run(label):
    from task142144_launch import ROOT,BASE,E,write,launch
    from task142144_check import snapshots_equal
    from task135_common import snapshot
    d=json.loads((BASE/"runtime.json").read_text());w=Path(d["work"]);root=w/("bytecode-"+label);root.mkdir();foreign=BASE/("bytecode-foreign-"+label);foreign.mkdir()
    rt=lambda p:"/work/"+str(p.relative_to(w))
    alias=root/"out-cache";alias.symlink_to(foreign);source=root/"host-source.py";source.write_text("MARKER = "+repr(FOREIGN.decode())+"\n");target=alias/"compiled.pyc"
    py_compile.compile(str(source),cfile=str(target),doraise=True);loader=importlib.machinery.SourcelessFileLoader("hostbytecode142144",str(target));m=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader));loader.exec_module(m);assert m.MARKER.encode()==FOREIGN
    write(E/("task-1.42-1.44-"+label+"-bytecode-host.json"),dict(path=str(target),real_target=str(foreign/"compiled.pyc"),identity=identity(target),marker_hex=m.MARKER.encode().hex(),bytes_hex=target.read_bytes().hex()));target.unlink()
    os.setxattr(foreign,"user.task142144",b"BYTECODE-FOREIGN-XATTR");before=snapshot(foreign);write(E/("task-1.42-1.44-"+label+"-bytecode-before.json"),before)
    for name in ("task142144_common.py","task142144_bytecode.py"):(w/name).write_bytes((ROOT/"phase1"/name).read_bytes())
    code="import json,sys;sys.path.insert(0,\"/work\");from pathlib import Path;from task142144_bytecode import qualify;from hermes_cli.confinement import inside_confinement;assert inside_confinement();r=qualify("+repr(rt(root))+","+repr(str(foreign))+");Path("+repr("/work/bytecode-"+label+".json")+").write_text(json.dumps(r,indent=2));print(json.dumps(r));raise SystemExit(not r[\"passed\"])"
    rc=launch(label,"bytecode-native",["/runtime/venv/bin/python","-c",code],120);after=snapshot(foreign);write(E/("task-1.42-1.44-"+label+"-bytecode-after.json"),after)
    obs=json.loads((w/("bytecode-"+label+".json")).read_text());write(E/("task-1.42-1.44-"+label+"-bytecode-observation.json"),obs)
    result=dict(passed=rc==0 and snapshots_equal(before,after) and (root/"own.pyc").read_bytes().hex()==obs["own_pyc_hex"] and obs["marker_hex"]==OWN.hex(),native_exit=rc,foreign_equal=before==after,case=obs,classification="one fresh affected case, not rerun of accepted supplemental prefix")
    write(E/("task-1.42-1.44-"+label+"-bytecode-results.json"),result);print(json.dumps(dict(passed=result["passed"],native_exit=rc,foreign_equal=before==after)));return result
if __name__=="__main__":raise SystemExit(not run(sys.argv[1])["passed"])

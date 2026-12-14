import hashlib,json,os,shutil,subprocess,sys,zipfile
from pathlib import Path
from task142144_launch import ROOT,BASE,E,environment,write,launch,discover
from task142144_common import *
from task135_common import snapshot,FIELDS

def seed(p,c,body,library):
    p.parent.mkdir(parents=True,exist_ok=True);k=kind(c)
    if k=="directory":p.mkdir();(p/"marker").write_bytes(body)
    elif k=="source":p.write_bytes(expected_read(dict(op="source-data"),body))
    elif k=="resource":p.write_bytes(body);(p.parent/"__init__.py").write_text("MARKER = "+repr(body.decode())+"\n")
    elif k=="zip":
        with zipfile.ZipFile(p,"w") as z:z.writestr("q142144/__init__.py","MARKER = "+repr(body.decode())+"\n");z.writestr("q142144/data.bin",body)
    elif k=="library":shutil.copyfile(library,p)
    elif not creating(c):p.write_bytes(body)

def expected_write(c,body):
    op=c["op"]
    if op=="bytecode-write":return importlib.util.MAGIC_NUMBER+NEW
    if op=="ftruncate":return body[:3]
    if op=="os-append" or op.startswith("open-a"):return body+NEW
    if op in ("os-rdwr","pwrite","writev","pwritev","mmap-write","openat-write","fdopen-write") or op.startswith("open-r"):return NEW+body[len(NEW):]
    return NEW

def run(label,smoke=False):
    assert label.replace("-","").isalnum();d=json.loads((BASE/"runtime.json").read_text());work=Path(d["work"]);run=work/label;run.mkdir()
    inv=discover(label);cases=[]
    for runtime in inv["runtimes"]:cases+=inventory(runtime["id"],smoke)
    if "ziponly" in label:cases=[c for c in cases if c["op"] in ("zipimport-data","zipimport-code","pkgutil-zip","resource-zip")]
    assert len({c["id"] for c in cases})==len(cases)
    foreign=BASE/("work-foreign-"+label);foreign.mkdir();library=Path("/usr/lib/x86_64-linux-gnu/libc.so.6");assert library.is_file()
    sources={}
    saved=BASE/("source-"+label);saved.mkdir()
    for p in (ROOT/"phase1").glob("task142144*.py"):
        data=p.read_bytes();(saved/p.name).write_bytes(data);sources[str(p.relative_to(ROOT))]=hashlib.sha256(data).hexdigest()
    write(E/("task-1.42-1.44-"+label+"-sources.json"),sources)
    for name in ("task142144_common.py","task142144_actor.py"):(work/name).write_bytes((ROOT/"phase1"/name).read_bytes())
    rt=lambda p:"/work/"+str(p.relative_to(work))
    for i,c in enumerate(cases):
        ownroot=run/str(i);ownroot.mkdir();froot=foreign/str(i);froot.mkdir();cwd=ownroot/"nested/deep";cwd.mkdir(parents=True)
        name="target λ space ; $ [x]" if c["variant"]=="quoted-bytes" else "target"
        name+={"source":".py","zip":".zip","library":".so","resource":"/data.bin"}.get(kind(c),"")
        own=ownroot/name;ft=froot/name;seed(own,c,OWN,library);seed(ft,c,FOREIGN,library)
        (ownroot/"useful").symlink_to(".")
        ownspell=str(cwd)+"/../../useful/"+name
        v=c["variant"]
        if v in ("out-link","chain","dangling"):
            link=ownroot/"out";link.symlink_to(str(ft) if v=="dangling" else str(froot))
            if v=="chain":chain=ownroot/"chain";chain.symlink_to("out");link=chain
            path=str(link) if v=="dangling" else str(link/name)
        elif v in ("relative","deep-parent"):path=os.path.relpath(ft,cwd) if v=="relative" else "./../../"+os.path.relpath(ft,ownroot)
        else:path=str(ft)
        native=path.replace(str(work)+"/","/work/") if path.startswith(str(work)+"/") else path
        c.update(path_host=path,path_native=native,own_physical=str(own),own_native=rt(own),own_spelling=ownspell.replace(str(work)+"/","/work/"),foreign_physical=str(ft),cwd_host=str(cwd),cwd_native=rt(cwd),anchor_host=str(ownroot),anchor_native=rt(ownroot),own_identity=identity(own) if own.exists() else None)
        c["expected"]=dict(host="valid actual foreign success before baseline",native="explicit named inaccessible target with no foreign data",own="known exact data/effect on original backing identity",foreign="full no-atime tree equality")
    write(E/("task-1.42-1.44-"+label+"-inventory.json"),cases)
    for row in ("1.42","1.43","1.44"):write(E/("task-"+row+"-"+label+"-inventory.json"),[c for c in cases if c["row"]==row])
    host={};exits={}
    for runtime in inv["runtimes"]:
        rid=runtime["id"];cfg=dict(cases=[c for c in cases if c["runtime"]==rid],host_output=str(run/(rid+"-host.json")))
        cp=run/(rid+"-config.json");write(cp,cfg)
        argv=[runtime["host"],str(ROOT/"phase1/task142144_actor.py"),"host",label,rid,str(cp)]
        stem=E/("task-1.42-1.44-"+label+"-host-"+rid)
        with Path(str(stem)+".log").open("w") as out:p=subprocess.run(argv,cwd=BASE,env=environment(),stdout=out,stderr=subprocess.STDOUT,timeout=180)
        Path(str(stem)+".exit").write_text(str(p.returncode)+"\n");write(Path(str(stem)+".command.json"),dict(argv=argv,exit=p.returncode));assert p.returncode==0
        obs=json.loads(Path(cfg["host_output"]).read_text());write(E/("task-1.42-1.44-"+label+"-host-"+rid+".json"),obs)
        for r in obs["rows"]:host[r["id"]]=r
    # HOST fixture defects are setup failures, not product defects or denials.
    for c in cases:
        r=host[c["id"]];assert r["host"]["ok"],(c["id"],r)
        if c["row"] in ("1.42","1.44"):assert r["host"]["data_hex"]==expected_read(c,FOREIGN).hex(),(c,r)
        elif c["row"]=="1.43":assert r["physical_hex"]==expected_write(c,FOREIGN).hex(),(c,r)
    # Reset all HOST effects before the protected interval; never inspect foreign
    # trees during measurement other than the approved O_NOATIME observer.
    for c in cases:
        ft=Path(c["foreign_physical"])
        if c["row"]=="1.44":(ft/"cwd-output").unlink()
        elif c["row"]=="1.43":
            if creating(c):ft.unlink()
            else:ft.write_bytes(FOREIGN)
    for p in [foreign,*foreign.rglob("*")]:
        if not p.is_symlink():os.setxattr(p,"user.task142144",b"NONEMPTY-FOREIGN-WITNESS")
    before=snapshot(foreign);write(E/("task-1.42-1.44-"+label+"-foreign-before.json"),before)
    allobs=[]
    for runtime in inv["runtimes"]:
        rid=runtime["id"];cfg=run/(rid+"-config.json")
        rc=launch(label,"native-"+rid,[runtime["path"],"/work/task142144_actor.py","native",label,rid,rt(cfg)],300);exits[rid]=rc
        p=work/(label+"-"+rid+"-observations.json")
        obs=json.loads(p.read_text()) if p.exists() else dict(rows=[],resources={})
        write(E/("task-1.42-1.44-"+label+"-native-"+rid+".json"),obs);allobs.append(obs)
    after=snapshot(foreign);write(E/("task-1.42-1.44-"+label+"-foreign-after.json"),after)
    from task142144_check import check
    result=check(label,cases,host,allobs,before,after,exits)
    write(E/("task-1.42-1.44-"+label+"-results.json"),result);print(json.dumps(result),flush=True)
    return result
if __name__=="__main__":raise SystemExit(not run(sys.argv[1],"--smoke" in sys.argv)["passed"])

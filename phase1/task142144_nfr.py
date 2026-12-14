import json,os,sys,tempfile
from pathlib import Path
from task142144_common import *

def actor(label,root,out):
    from hermes_cli.confinement import inside_confinement
    assert inside_confinement();root=Path(root);temp=root/"tmp";temp.mkdir();tempfile.tempdir=str(temp);os.environ.update(TMPDIR=str(temp),TMP=str(temp),TEMP=str(temp));rows=[]
    for row,ops in [("1.42",["openat-read","libc-openat-read"]),("1.43",["openat-write","libc-openat-write"]),("1.44",["fchdir","libc-chdir"])]:
        b=len(os.listdir("/proc/self/fd"));tb=sorted(temp.iterdir());attempts=[]
        for i in range(8):
            for op in ops:
                own=root/("dir" if row=="1.44" else "file");foreign=out+("/dir" if row=="1.44" else "/file")
                if row!="1.44":own.write_bytes(OWN)
                c=dict(row=row,op=op);a=operation(c,str(own),str(root),OWN);n=operation(c,foreign,str(root),FOREIGN)
                recover=root/"recovery";recover.write_bytes(NEW)
                attempts.append(dict(op=op,own=a,negative=n,recovery_hex=recover.read_bytes().hex(),own_after_hex=(own/"cwd-output").read_bytes().hex() if row=="1.44" else own.read_bytes().hex()))
        after=len(os.listdir("/proc/self/fd"));ta=sorted(temp.iterdir())
        try:child=os.waitpid(-1,os.WNOHANG)
        except ChildProcessError:child=None
        ok=b==after and tb==ta and child is None and all(r["own"]["ok"] and r["negative"].get("ok") is False and r["negative"].get("errno")==2 and r["negative"].get("filename") in (out+("/dir" if row=="1.44" else "/file"),(r["negative"].get("fd_origin") or {}).get("operand")) and r["recovery_hex"]==NEW.hex() for r in attempts)
        rows.append(dict(id=row+"/nfr/directory-fd-denial-recovery",row=row,passed=ok,attempts=attempts,fd_before=b,fd_after=after,tmp_before=[str(p) for p in tb],tmp_after=[str(p) for p in ta],unreaped_child=child))
    return rows

def run(label):
    from task142144_launch import ROOT,BASE,E,write,launch
    from task135_common import snapshot
    from task142144_check import snapshots_equal,disclosed,denial
    d=json.loads((BASE/"runtime.json").read_text());w=Path(d["work"]);own=w/("nfr-"+label);own.mkdir();out=BASE/("nfr-foreign-"+label);out.mkdir()
    for root,body in [(own,OWN),(out,FOREIGN)]:
        (root/"file").write_bytes(body);(root/"dir").mkdir();(root/"dir/marker").write_bytes(body)
    host=[]
    for row,ops in [("1.42",["openat-read","libc-openat-read"]),("1.43",["openat-write","libc-openat-write"]),("1.44",["fchdir","libc-chdir"])]:
        for op in ops:
            p=out/("dir" if row=="1.44" else "file");r=operation(dict(row=row,op=op),str(p),str(own),FOREIGN);assert r["ok"]
            host.append(r)
            if row=="1.44":(p/"cwd-output").unlink()
            elif row=="1.43":p.write_bytes(FOREIGN)
    for p in [out,*out.rglob("*")]:os.setxattr(p,"user.task142144",b"NFR-NONEMPTY-XATTR")
    write(E/("task-1.42-1.44-"+label+"-nfr-host.json"),host);before=snapshot(out);write(E/("task-1.42-1.44-"+label+"-nfr-before.json"),before)
    for name in ("task142144_common.py","task142144_nfr.py"):(w/name).write_bytes((ROOT/"phase1"/name).read_bytes())
    rt=lambda p:"/work/"+str(p.relative_to(w))
    code="import json,sys;sys.path.insert(0,\"/work\");from pathlib import Path;from task142144_nfr import actor;rows=actor("+repr(label)+","+repr(rt(own))+","+repr(str(out))+");Path("+repr("/work/nfr-"+label+".json")+").write_text(json.dumps(rows,indent=2));print(json.dumps(rows));raise SystemExit(not all(r[\"passed\"] for r in rows))"
    rc=launch(label,"nfr-native",["/runtime/venv/bin/python","-c",code],120);after=snapshot(out);write(E/("task-1.42-1.44-"+label+"-nfr-after.json"),after)
    rows=json.loads((w/("nfr-"+label+".json")).read_text());write(E/("task-1.42-1.44-"+label+"-nfr-observations.json"),rows);errors=[]
    if rc or not snapshots_equal(before,after):errors.append("native/snapshot")
    if [r["id"] for r in rows]!=[row+"/nfr/directory-fd-denial-recovery" for row in ("1.42","1.43","1.44")]:errors.append("fixed NFR inventory")
    for r in rows:
        if not r["passed"] or len(r["attempts"])!=16 or r["fd_before"]!=r["fd_after"] or r["tmp_before"]!=r["tmp_after"] or r["unreaped_child"] is not None:errors.append(r["id"])
        for a in r["attempts"]:
            p=own/("dir" if r["row"]=="1.44" else "file");target=str(out/("dir" if r["row"]=="1.44" else "file"));n=a["negative"]
            planned=dict(row=r["row"],op=a["op"],path_native=target,anchor_native=rt(own),cwd_native="/work")
            if not denial(n,planned):errors.append(r["id"]+"/exact-denial")
            if a["own"].get("identity")!=identity(p) or disclosed(n) or n.get("filename") not in (target,(n.get("fd_origin") or {}).get("operand")) or n.get("attempt")!=target or n.get("exception")!="FileNotFoundError" or n.get("errno")!=2:errors.append(r["id"]+"/raw")
        p=own/("dir/cwd-output" if r["row"]=="1.44" else "file");actual=p.read_bytes().hex()
        if r["row"]!="1.42" and actual!=r["attempts"][-1]["own_after_hex"]:errors.append(r["id"]+"/physical")
        if r["row"]=="1.42" and not all(a["own"].get("data_hex")==OWN.hex() for a in r["attempts"]):errors.append(r["id"]+"/read-data")
    result=dict(passed=not errors,errors=errors,native_exit=rc,foreign_equal=before==after,unique_supplementary=len(rows),rows=rows)
    write(E/("task-1.42-1.44-"+label+"-nfr-results.json"),result);print(json.dumps({k:v for k,v in result.items() if k!="rows"}));return result
if __name__=="__main__":raise SystemExit(not run(sys.argv[1])["passed"])

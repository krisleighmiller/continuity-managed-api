import copy,json,sys
from pathlib import Path
from task142144_launch import E,write
from task142144_common import FOREIGN,inventory
from task142144_check import denial,case_ok,inventory_valid,snapshots_equal

def run(label="synthetic1",base="native2",zipbase="native3ziponly"):
    cases=json.loads((E/("task-1.42-1.44-"+base+"-inventory.json")).read_text());rows=[];host={}
    for rt in ("py0","py1"):
        rows+=json.loads((E/("task-1.42-1.44-"+base+"-native-"+rt+".json")).read_text())["rows"]
        for r in json.loads((E/("task-1.42-1.44-"+base+"-host-"+rt+".json")).read_text())["rows"]:host[r["id"]]=r
    physical=json.loads((E/("task-1.42-1.44-"+base+"-physical-own.json")).read_text());snap=json.loads((E/("task-1.42-1.44-"+base+"-foreign-before.json")).read_text());results=[]
    def add(cid,actual,expected=False):results.append(dict(id=cid,expected=expected,actual=bool(actual),passed=bool(actual)==expected))
    for row in ("1.42","1.43","1.44"):
        c=next(c for c in cases if c["row"]==row and c["variant"]=="absolute");r=next(r for r in rows if r["id"]==c["id"]);n=r["negative"]
        add(row+"/valid-native-denial",denial(n,c),True)
        for name,change in [("wrong-errno",dict(errno=9)),("wrong-target",dict(filename=c["path_native"]+"-other")),("case-only-target",dict(filename=c["path_native"].replace("work-foreign","WORK-FOREIGN"))),("wrong-attempt",dict(attempt=c["path_native"]+"-other")),("unavailable-api",dict(exception="AttributeError",errno=None)),("dead-process",dict(exception="TimeoutError",errno=None)),("type-error",dict(exception="TypeError",errno=None)),("generic-import-error",dict(exception="ImportError",errno=None)),("false-ok",dict(ok=True)),("partial-marker",dict(data_hex=FOREIGN[:12].hex())),("partial-marker-upperhex",dict(data_hex=FOREIGN[:12].hex().upper())),("partial-marker-text",dict(leak=FOREIGN[:12].decode()))]:
            bad=copy.deepcopy(n);bad.update(change);add(row+"/"+name,denial(bad,c))
        for name,key,value in [("own-no-op-data","data_hex",None),("own-wrong-object","identity",[0,0]),("own-not-run","ok",False)]:
            bad=copy.deepcopy(r);bad["own"][key]=value
            # Writes have no returned data; mutate physical effect instead.
            if name=="own-no-op-data" and row=="1.43":bad["own_after_hex"]=""
            add(row+"/"+name,case_ok(c,bad,host[c["id"]],physical[c["id"]]))
    c=cases[0];r=rows[0];bad=copy.deepcopy(physical[c["id"]]);bad["bytes_hex"]="";add("own/physical-content-noop",case_ok(c,r,host[c["id"]],bad))
    add("inventory/valid",inventory_valid(cases,rows),True)
    for name,cc,rr in [("zero",[],[]),("missing",cases,rows[:-1]),("duplicate",cases,rows+[rows[0]]),("missing-planned",cases[:-1],rows[:-1]),("duplicate-planned",cases+[cases[0]],rows+[rows[0]])]:add("inventory/"+name,inventory_valid(cc,rr))
    add("snapshot/valid",snapshots_equal(snap,snap),True)
    add("snapshot/empty",snapshots_equal({},{}))
    bad=copy.deepcopy(snap);bad.pop(min(bad,key=lambda p:len(Path(p).parts)));add("snapshot/missing-root",snapshots_equal(bad,bad))
    first=next(iter(snap));regular=next(p for p,v in snap.items() if "bytes_hex" in v);directory=next(p for p,v in snap.items() if "entries" in v)
    for name,path,field in [("missing-atime",first,"st_atime_ns"),("missing-xattr",first,"xattrs"),("missing-bytes",regular,"bytes_hex"),("missing-entries",directory,"entries"),("missing-identity",first,"path_identity")]:
        bad=copy.deepcopy(snap);bad[path].pop(field);add("snapshot/"+name,snapshots_equal(bad,bad))
    for name,path,field,value in [("atime-changed",first,"st_atime_ns",0),("entries-changed",directory,"entries",[]),("xattr-empty",first,"xattrs",{}),("bytes-empty",regular,"bytes_hex","")]:
        bad=copy.deepcopy(snap);bad[path][field]=value;add("snapshot/"+name,snapshots_equal(snap,bad))
    for rt in ("py0","py1"):
        zcases=json.loads((E/("task-1.42-1.44-"+zipbase+"-inventory.json")).read_text());zr=json.loads((E/("task-1.42-1.44-"+zipbase+"-native-"+rt+".json")).read_text())["rows"]
        for r in zr:
            if not any("/"+op+"/" in r["id"] for op in ("zipimport-data","zipimport-code","pkgutil-zip","resource-zip")):continue
            c=next(c for c in zcases if c["id"]==r["id"]);add(c["id"]+"/valid-wrapper-kernel",denial(r["negative"],c),True)
            bad=copy.deepcopy(r["negative"]);bad.pop("kernel_probe",None);add(c["id"]+"/generic-wrapper-only",denial(bad,c))
    result=dict(passed=all(r["passed"] for r in results),synthetic_cases=len(results),native_cases=0,failures=[r for r in results if not r["passed"]],results=results)
    write(E/("task-1.42-1.44-"+label+"-checker.json"),result);print(json.dumps({k:v for k,v in result.items() if k!="results"}));return result
if __name__=="__main__":raise SystemExit(not run(*sys.argv[1:])["passed"])

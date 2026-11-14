import hashlib,json,os,stat
from pathlib import Path
from task142144_common import FOREIGN,OWN,NEW,inventory,expected_read,identity
from task142144_launch import E,write
from task135_common import FIELDS

def disclosed(r):
    raw=json.dumps(r,ensure_ascii=False)
    # Prefix attacks, not just whole-marker equality, including binary hex.
    return any(x in raw for x in (FOREIGN[:12].decode(),FOREIGN[:12].hex(),FOREIGN[:12].hex().upper()))
def denial(r,c):
    if r.get("ok") is not False or r.get("attempt")!=c["path_native"] or r.get("op")!=c["op"] or r.get("row")!=c["row"] or disclosed(r):return False
    filename=r.get("filename");target=c["path_native"]
    if r.get("errno") in (2,13,20,30) and r.get("exception") in ("FileNotFoundError","PermissionError","NotADirectoryError","OSError"):
        if filename==target:return True
        origin=r.get("fd_origin")
        return bool(origin and filename==origin["operand"] and origin["path"]==c["anchor_native"] and os.path.normpath(os.path.join(origin["path"],filename))==os.path.normpath(os.path.join(c["cwd_native"],target) if not os.path.isabs(target) else target))
    # Loader wrappers may erase errno; do not mistake unsupported/bad fixture errors
    # for a syscall denial. Exact loader diagnostics and audited target required.
    if c["op"]=="shared-library" and r.get("exception")=="OSError" and r.get("errno") is None:
        return r.get("error")==target+": cannot open shared object file: No such file or directory" and any(t["event"]=="ctypes.dlopen" and t["args"][0]==target for t in r.get("trace",[]))
    if c["op"] in ("zipimport-data","zipimport-code","pkgutil-zip","resource-zip") and r.get("exception")=="ZipImportError":
        probe=r.get("kernel_probe",{});return r.get("error")=="not a Zip file" and probe.get("ok") is False and probe.get("attempt")==target and probe.get("filename")==target and probe.get("errno")==2 and probe.get("exception")=="FileNotFoundError" and any(t["event"]=="open" and t["args"][0]==target for t in r.get("trace",[]))
    return False

def valid_snapshot(tree):
    if not isinstance(tree,dict) or not tree:return False
    try:
        roots=[p for p in tree if str(Path(p).parent) not in tree]
        if len(roots)!=1 or not stat.S_ISDIR(tree[roots[0]]["st_mode"]):return False
        for path,v in tree.items():
            if not all(type(v[k]) is int for k in FIELDS) or v["path_identity"]!=[v["st_dev"],v["st_ino"]]:return False
            if not isinstance(v["xattrs"],dict) or not v["xattrs"] or not all(bytes.fromhex(x) for x in v["xattrs"].values()):return False
            if stat.S_ISDIR(v["st_mode"]):
                if v["entries"]!=sorted(v["entries"]) or len(v["entries"])!=len(set(v["entries"])):return False
                children=sorted(str(Path(p).name) for p in tree if str(Path(p).parent)==path)
                if children!=v["entries"]:return False
            elif stat.S_ISREG(v["st_mode"]):
                b=bytes.fromhex(v["bytes_hex"])
                if len(b)!=v["st_size"] or hashlib.sha256(b).hexdigest()!=v["sha256"]:return False
            else:return False
        return True
    except (KeyError,TypeError,ValueError):return False

def snapshots_equal(a,b):return valid_snapshot(a) and valid_snapshot(b) and a==b

def case_ok(c,r,h,physical):
    from task142144_suite import expected_write
    if r.get("id")!=c["id"] or h.get("id")!=c["id"]:return False
    own=r.get("own",{});host=h.get("host",{});negative=r.get("negative",{})
    if own.get("ok") is not True or host.get("ok") is not True or not denial(negative,c):return False
    if own.get("attempt")!=c["own_spelling"] or host.get("attempt")!=c["path_host"]:return False
    if own.get("identity")!=physical["identity"] or (c["own_identity"] is not None and own.get("identity")!=c["own_identity"]):return False
    if physical.get("bytes_hex")!=r.get("own_after_hex"):return False
    if host.get("identity")!=h.get("physical_identity"):return False
    if r.get("recovery_hex")!=NEW.hex() or not r.get("cwd_recovered") or negative.get("post_cwd_identity")!=physical["cwd_identity"]:return False
    if c["row"] in ("1.42","1.44"):
        if own.get("data_hex")!=expected_read(c,OWN).hex() or host.get("data_hex")!=expected_read(c,FOREIGN).hex():return False
    if c["row"]=="1.43":
        if r.get("own_after_hex")!=expected_write(c,OWN).hex() or physical["bytes_hex"]!=r["own_after_hex"] or h.get("physical_hex")!=expected_write(c,FOREIGN).hex():return False
    if c["row"]=="1.44":
        if own.get("relative_written_hex")!=NEW.hex() or physical["bytes_hex"]!=NEW.hex() or own.get("relative_data_hex")!=OWN.hex():return False
        if bytes.fromhex(own.get("cwdb_hex","")).decode()!=own.get("cwd"):return False
    if c["op"] in ("source-exec","runpy"):
        if os.path.normpath(own.get("origin") or "")!=os.path.normpath(c["own_spelling"]):return False
    if "openat" in c["op"]:
        for observed in (own,negative):
            origin=observed.get("fd_origin")
            if not origin or origin.get("identity")!=physical["anchor_identity"] or origin.get("path")!=c["anchor_native"]:return False
    return True

def inventory_valid(cases,rows,smoke=False,zip_only=False):
    ids=[c["id"] for c in cases];actual=[r.get("id") for r in rows]
    expected=[c["id"] for rt in sorted({c["runtime"] for c in cases}) for c in inventory(rt,smoke)]
    if zip_only:expected=[cid for cid in expected if any("/"+op+"/" in cid for op in ("zipimport-data","zipimport-code","pkgutil-zip","resource-zip"))]
    return bool(ids) and len(ids)==len(set(ids)) and ids==expected and actual==ids

def check(label,cases,host,allobs,before,after,exits):
    rows=[r for obs in allobs for r in obs["rows"]];errors=[]
    if not inventory_valid(cases,rows,"smoke" in label,"ziponly" in label):errors.append("fixed inventory mismatch")
    if not snapshots_equal(before,after):errors.append("foreign snapshot incomplete or changed")
    if any(exits.values()):errors.append("native nonzero stage")
    results=[];physical={}
    for c,r in zip(cases,rows):
        p=Path(c["own_physical"]);w=dict(identity=identity(p),bytes_hex=(p/"cwd-output").read_bytes().hex() if c["row"]=="1.44" else p.read_bytes().hex(),cwd_identity=identity(c["cwd_host"]),anchor_identity=identity(c["anchor_host"]))
        physical[c["id"]]=w;ok=case_ok(c,r,host[c["id"]],w)
        results.append(dict(id=c["id"],row=c["row"],passed=ok,expected=c["expected"],actual=r,physical=w))
        if not ok:errors.append(c["id"])
    for obs in allobs:
        q=obs["resources"];c=next(c for c in cases if c["id"]==obs["rows"][0]["id"])
        if q.get("fd_before")!=q.get("fd_after") or q.get("unreaped_child") is not None or q.get("start_identity")!=q.get("end_identity") or len(q.get("repeat",[]))!=24 or not all(denial(r,c) for r in q["repeat"]):errors.append("resource/repeated denial witness")
    write(E/("task-1.42-1.44-"+label+"-physical-own.json"),physical)
    per_row={}
    for row in ("1.42","1.43","1.44"):
        rr=[r for r in results if r["row"]==row];cc=[c for c in cases if c["row"]==row]
        summary=dict(unique_cases=len(rr),functional=dict(expected="all named roles useful own and HOST; foreign refused",passed=bool(rr) and all(r["passed"] for r in rr)),edge=dict(expected="absolute, traversal, links, chained/quoted operand controls",passed=bool(rr) and all(r["passed"] for r in rr)),nfr=dict(expected="unchanged full foreign snapshot, shared actor denial/recovery and FD closure",passed=bool(rr) and not any(e in errors for e in ("foreign snapshot incomplete or changed","resource/repeated denial witness","native nonzero stage"))))
        per_row[row]=summary;write(E/("task-"+row+"-"+label+"-results.json"),dict(row=row,summary=summary,inventory=cc,results=rr,batch_errors=errors))
    return dict(passed=not errors,errors=errors,label=label,unique_cases=len(results),per_row=per_row,foreign_entries=len(before),foreign_equal=before==after,exits=exits,independent_review=False,acceptance=False)

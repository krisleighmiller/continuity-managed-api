import copy,json,sys
from pathlib import Path
from task142144_launch import E,BASE,write
from task142144_check import check,snapshots_equal,denial
from task142144_extra import extra_ids

def load(name):return json.loads((E/name).read_text())
def report(label,base,zipbase,extra,bytecode="-",synthetic="syntheticgreen",nfr="nfr1"):
    cases=load("task-1.42-1.44-"+base+"-inventory.json");host={};observed={};resources={};stages={}
    for b in dict.fromkeys((base,zipbase)):
        for rt in ("py0","py1"):
            for h in load("task-1.42-1.44-"+b+"-host-"+rt+".json")["rows"]:host[h["id"]]=h
            obs=load("task-1.42-1.44-"+b+"-native-"+rt+".json")
            for r in obs["rows"]:observed[r["id"]]=r;stages[r["id"]]=b
            if b==base:resources[rt]=obs
    repl={c["id"]:c for c in load("task-1.42-1.44-"+zipbase+"-inventory.json")}
    cases=[repl.get(c["id"],c) for c in cases]
    allobs=[]
    for rt in ("py0","py1"):
        d=copy.deepcopy(resources[rt]);d["rows"]=[observed[c["id"]] for c in cases if c["runtime"]==rt];allobs.append(d)
    before=load("task-1.42-1.44-"+base+"-foreign-before.json");after=load("task-1.42-1.44-"+base+"-foreign-after.json")
    exits={b+"/"+rt:int((E/("task-1.42-1.44-"+b+"-native-"+rt+".exit")).read_text()) for b in dict.fromkeys((base,zipbase)) for rt in ("py0","py1")}
    core=check(label,cases,host,allobs,before,after,exits);errors=core["errors"][:]
    for b in dict.fromkeys((base,zipbase)):
        if not snapshots_equal(load("task-1.42-1.44-"+b+"-foreign-before.json"),load("task-1.42-1.44-"+b+"-foreign-after.json")):errors.append(b+" foreign snapshot")
    extraobs=load("task-1.42-1.44-"+extra+"-extra-observations.json");extraresult=load("task-1.42-1.44-"+extra+"-extra-results.json")
    if bytecode!="-":
        replacement=load("task-1.42-1.44-"+bytecode+"-bytecode-results.json");assert replacement["passed"]
        assert [r["id"] for r in extraobs if not r["passed"]]==["1.43/extra/valid-bytecode-output"]
        assert set(extraresult["errors"])=={"native nonzero stage","1.43/extra/valid-bytecode-output"}
        extraobs=[replacement["case"] if r["id"]==replacement["case"]["id"] else r for r in extraobs]
        if not snapshots_equal(load("task-1.42-1.44-"+bytecode+"-bytecode-before.json"),load("task-1.42-1.44-"+bytecode+"-bytecode-after.json")):errors.append("bytecode foreign snapshot")
    elif not extraresult["passed"]:errors.extend(extraresult["errors"])
    if [r["id"] for r in extraobs]!=extra_ids() or not all(r["passed"] for r in extraobs):errors.append("extra inventory/result")
    if not snapshots_equal(load("task-1.42-1.44-"+extra+"-extra-before.json"),load("task-1.42-1.44-"+extra+"-extra-after.json")):errors.append("extra foreign snapshot")
    synth=load("task-1.42-1.44-"+synthetic+"-checker.json")
    if not synth["passed"]:errors.append("synthetic checker regression")
    nr=load("task-1.42-1.44-"+nfr+"-nfr-results.json")
    if not nr["passed"]:errors.extend(nr["errors"])
    replay=[]
    for r in nr["rows"]:
        for a in r["attempts"]:
            target=str(BASE/("nfr-foreign-"+nfr)/("dir" if r["row"]=="1.44" else "file"))
            planned=dict(row=r["row"],op=a["op"],path_native=target,anchor_native="/work/nfr-"+nfr,cwd_native="/work")
            good=denial(a["negative"],planned);replay.append(dict(id=r["id"],op=a["op"],passed=good))
            if not good:errors.append(r["id"]+"/exact-denial-replay")
    write(E/("task-1.42-1.44-"+label+"-nfr-checker-replay.json"),replay)
    extraobs+=nr["rows"]
    unique=[c["id"] for c in cases]+[r["id"] for r in extraobs];assert len(unique)==len(set(unique))
    per_row={}
    for row in ("1.42","1.43","1.44"):
        owncore=[c for c in cases if c["row"]==row];ownextra=[r for r in extraobs if r["row"]==row]
        result=dict(row=row,core_cases=len(owncore),supplementary_cases=len(ownextra),unique_cases=len(owncore)+len(ownextra),functional=core["per_row"][row]["functional"],edge=core["per_row"][row]["edge"],nfr=core["per_row"][row]["nfr"],supplementary_passed=all(r["passed"] for r in ownextra),errors=errors)
        per_row[row]=result;write(E/("task-"+row+"-"+label+"-qualified.json"),dict(summary=result,inventory=owncore,supplementary_inventory=[r["id"] for r in ownextra],supplementary_results=ownextra,core_results="task-"+row+"-"+label+"-results.json"))
    result=dict(label=label,passed=not errors,errors=errors,per_row=per_row,unique_cases=len(unique),native_core_cases=len(cases),native_supplementary_cases=len(extraobs),synthetic_cases=synth["synthetic_cases"],counts_nonadditive=dict(repeats_per_main_actor=24,actors=2,host_controls="one per core API case, supplemental controls separately retained",fresh_launch="one useful persistence check",invocation_aliases=10,distinct_executables=2),classification="retained native execution plus affected native reruns and checker replay" if len(set(stages.values()))>1 or bytecode!="-" else "fresh native batch",case_native_stage=stages,source_stages=dict(base=base,zip=zipbase,extra=extra,bytecode=bytecode,synthetic=synthetic,nfr=nfr),independent_review=False,acceptance=False)
    write(E/("task-1.42-1.44-"+label+"-qualified.json"),result);print(json.dumps({k:v for k,v in result.items() if k!="case_native_stage"}));return result
if __name__=="__main__":raise SystemExit(not report(*sys.argv[1:])["passed"])

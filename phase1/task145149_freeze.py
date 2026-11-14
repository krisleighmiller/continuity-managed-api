import hashlib,json,os,sys
from pathlib import Path
from task145149_launch import ROOT,BASE,E,write
PRODUCT=["hermes_cli/confinement.py","tools/code_execution_tool.py","tools/code_kernel.py","tools/registry.py","tools/environments/local.py"]
ACTORS=["task145149_common.py","task145149_actor.py","task145149_child.py"]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def freeze(label):
    d=json.loads((BASE/"runtime.json").read_text());view=Path(d["view"]);w=Path(d["work"]);files={};viewfiles={};matched={}
    for p in sorted((ROOT/"phase1").glob("task145149*.py")):files[str(p.relative_to(ROOT))]=digest(p)
    for name in ("phase1/task135_common.py","phase1/task145149-human-suite.md","phase1/evidence/task-1.42-1.44-reuse.json"):files[name]=digest(ROOT/name)
    for name in PRODUCT:
        p=ROOT/name
        assert p.is_file(),name
        q=Path(d["installation"])/name;assert q.is_file(),name
        assert p.read_bytes()==q.read_bytes(),"production/view mismatch: "+name
        files[name]=digest(p);viewfiles[str(q)]=digest(q);matched[name]=True
    for name in ACTORS:
        p=ROOT/"phase1"/name;q=w/name;assert p.read_bytes()==q.read_bytes(),"actor/view mismatch "+name
        viewfiles[str(q)]=digest(q)
    for row in ("1.45","1.46","1.47","1.48","1.49"):
        p=E/("task-"+row+"-"+label+"-qualified.json");assert json.loads(p.read_text())["summary"]["errors"]==[];files[str(p.relative_to(ROOT))]=digest(p)
    qualified=E/("task-1.45-1.49-"+label+"-qualified.json");result=json.loads(qualified.read_text());assert result["passed"]
    files[str(qualified.relative_to(ROOT))]=digest(qualified)
    v=view.stat();root=w.stat()
    receipt=dict(label=label,base="660f5bc0d6488abc297a92071d6cc503557529bd",source_files=files,view_files=viewfiles,
                 view_identity=[v.st_dev,v.st_ino],work_identity=[root.st_dev,root.st_ino],view=d["view"],runtime_key=d["key"],
                 ready=(view/".ready").read_text(),production_matched=matched,
                 owned_resources=dict(root=str(BASE),registry=d["registry"],work=d["work"],view=d["view"],profile="proc145149",
                                      temporary_lifetime="retained for independent review; no cleanup/staging/commit by implementer"),
                 model_route=dict(provider="deepseek-v4-pro",model="deepseek-v4-pro",source="session metadata and explicit parent authorization; no provider configuration/credential reads or additional model calls"),
                 qualification=result,acceptance=False,independent_review=False)
    target=E/("task-1.45-1.49-"+label+"-freeze.json");assert not target.exists();write(target,receipt)
    print(json.dumps(dict(freeze=str(target),source_files=len(files),view_files=len(viewfiles),view=d["view"],passed=True)))
    return receipt
def verify(label):
    p=E/("task-1.45-1.49-"+label+"-freeze.json");r=json.loads(p.read_text())
    for name,value in r["source_files"].items():assert digest(ROOT/name)==value,name
    for name,value in r["view_files"].items():assert digest(Path(name))==value,name
    for name,key in ((r["view"],"view_identity"),(r["owned_resources"]["work"],"work_identity")):
        s=Path(name).stat();assert [s.st_dev,s.st_ino]==r[key]
    print("FROZEN-CANDIDATE-MATCH",label);return True
if __name__=="__main__":verify(sys.argv[2]) if sys.argv[1]=="verify" else freeze(sys.argv[1])

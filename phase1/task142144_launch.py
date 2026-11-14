import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/".task142144";E=ROOT/"phase1/evidence"
def write(p,d):p.write_text(json.dumps(d,indent=2)+"\n")
def environment():
    env=dict(os.environ)
    for k in ("PYTHONHOME","PYTHONPATH"):env.pop(k,None)
    for n in ("home","tmp","cache"):(BASE/n).mkdir(parents=True,exist_ok=True)
    env.update(HOME=str(BASE/"home"),TMPDIR=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TEMP=str(BASE/"tmp"),XDG_CACHE_HOME=str(BASE/"cache"),RUFF_CACHE_DIR=str(BASE/"cache/ruff"),PYTHONDONTWRITEBYTECODE="1",HERMES_DISABLE_LAZY_INSTALLS="1")
    return env
def launch(label,stage,command,timeout=300,inherit=None):
    d=json.loads((BASE/"runtime.json").read_text());env=environment();env.update(HERMES_HOME=d["registry"],PYTHONPATH=d["installation"])
    code="from pathlib import Path;from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(d["key"])+";p=c.run_bound(Path("+repr(d["registry"]+"/profiles/python142144")+"),"+repr(command)+",timeout="+str(timeout)+");print(p.stdout,end=\"\");print(p.stderr,end=\"\",file=__import__(\"sys\").stderr);raise SystemExit(p.returncode)"
    if inherit is not None:code="import os;f=os.open("+repr(inherit)+",os.O_RDONLY|os.O_DIRECTORY);os.set_inheritable(f,True);print(\"INHERITED-CONTROL\",f,os.fstat(f).st_ino,flush=True);"+code
    stem=E/("task-1.42-1.44-"+label+"-"+stage);assert not Path(str(stem)+".exit").exists()
    argv=[str(ROOT/".venv/bin/python"),"-c",code]
    with Path(str(stem)+".log").open("w") as out:p=subprocess.run(argv,cwd=BASE,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=timeout+90)
    assert Path(str(stem)+".log").stat().st_size<=2*1024*1024,"bounded synthetic stdout/stderr exceeded"
    Path(str(stem)+".exit").write_text(str(p.returncode)+"\n");write(Path(str(stem)+".command.json"),dict(argv=argv,cwd=str(BASE),exit=p.returncode,command=command))
    return p.returncode

def discover(label):
    d=json.loads((BASE/"runtime.json").read_text());w=Path(d["work"]);(w/"discover142144.py").write_bytes((ROOT/"phase1/task142144_discover.py").read_bytes())
    rc=launch(label,"inventory",["/runtime/venv/bin/python","/work/discover142144.py"],120);assert rc==0
    inv=json.loads((w/"runtime-inventory.json").read_text());assert inv["aliases"] and all(x["exit"]==0 for x in inv["aliases"]),inv
    distinct={}
    for a in inv["aliases"]:distinct.setdefault(tuple(a["identity"]),a)
    inv["runtimes"]=[]
    for i,a in enumerate(distinct.values()):
        host=str(ROOT/".venv/bin/python") if a["path"].startswith("/runtime/") else a["path"]
        inv["runtimes"].append(dict(id="py"+str(i),path=a["path"],host=host,identity=a["identity"],metadata=a["metadata"]))
    write(E/("task-1.42-1.44-"+label+"-runtimes.json"),inv);return inv
if __name__=="__main__":print(json.dumps(discover(sys.argv[1]),indent=2))

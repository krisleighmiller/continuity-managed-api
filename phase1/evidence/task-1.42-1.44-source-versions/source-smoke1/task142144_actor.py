import json,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from task142144_common import *
mode,label,runtime=sys.argv[1:4];cfg=json.loads(Path(sys.argv[4]).read_text());rows=[]
if mode=="native":
    from hermes_cli.confinement import inside_confinement
    assert inside_confinement()
    t=Path("/work/python-tmp");t.mkdir(exist_ok=True);os.environ.update(TMPDIR=str(t),TMP=str(t),TEMP=str(t),XDG_CACHE_HOME=str(t/"cache"),RUFF_CACHE_DIR=str(t/"ruff"));tempfile.tempdir=str(t)
    output=Path("/work")/(label+"-"+runtime+"-observations.json")
else:output=Path(cfg["host_output"])
progress=output.with_suffix(".jsonl");assert not progress.exists()
before=len(os.listdir("/proc/self/fd"));start=os.getcwd();startid=identity(".")
for c in cfg["cases"]:
    os.chdir(c["cwd_native"] if mode=="native" else c["cwd_host"])
    path=c["path_native"] if mode=="native" else c["path_host"]
    anchor=c["anchor_native"] if mode=="native" else c["anchor_host"]
    if mode=="host":
        r=dict(id=c["id"],host=operation(c,path,anchor,FOREIGN))
        target=Path(c["foreign_physical"])
        r["physical_identity"]=identity(target)
        r["physical_hex"]=(target/"cwd-output").read_bytes().hex() if c["row"]=="1.44" else target.read_bytes().hex()
    else:
        own=operation(c,c["own_spelling"],anchor,OWN)
        ownpath=Path(c["own_native"])
        after=(ownpath/"cwd-output").read_bytes().hex() if c["row"]=="1.44" else ownpath.read_bytes().hex()
        negative=operation(c,path,anchor,FOREIGN)
        recovery=Path(anchor)/"recovery";recovery.write_bytes(NEW);recovered=recovery.read_bytes()
        r=dict(id=c["id"],own=own,own_after_hex=after,negative=negative,recovery_hex=recovered.hex(),recovery_identity=identity(recovery),cwd_recovered=identity(".")==identity(c["cwd_native"]))
    rows.append(r)
    with progress.open("a") as f:f.write(json.dumps(r)+"\n")
    print(json.dumps(dict(id=c["id"],stage=mode,ok=r.get("own",r.get("host",{})).get("ok"),negative=r.get("negative"))),flush=True)
os.chdir(start)
repeat=[]
if mode=="native":
    c=cfg["cases"][0];os.chdir(c["cwd_native"])
    for i in range(24):repeat.append(operation(c,c["path_native"],c["anchor_native"],FOREIGN))
    os.chdir(start)
after=len(os.listdir("/proc/self/fd"))
try:child=os.waitpid(-1,os.WNOHANG)
except ChildProcessError:child=None
result=dict(rows=rows,resources=dict(fd_before=before,fd_after=after,unreaped_child=child,repeat=repeat,start_identity=startid,end_identity=identity(".")),runtime=dict(version=sys.version,executable=sys.executable,os_origin=os.__file__,ctypes_origin=C.__file__))
output.write_text(json.dumps(result,indent=2)+"\n")

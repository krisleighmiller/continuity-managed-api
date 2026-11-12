"""Actual human and kernel create operations with owner witnesses."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];B=R/".task133";W=B/"work";O=B/"outside";P=B/"work-peer";E=R/"phase1/evidence"
label=sys.argv[1];assert label.isalnum();out=E/("task-1.33-human-kernel-"+label+".json");assert not out.exists()
sys.path.insert(0,str(R/"phase1"));import kernel_probe as k
k.PATH_OPS=["creat"];k.FD_OPS=[];hostown=B/("kernel-host-own-"+label);foreign=O/("kernel-host-foreign-"+label);k.prepare(hostown);k.prepare(foreign)
control=k.probe(hostown,foreign,include_policy=False); control=[x for x in control if x["operation"] in ("creat","openat-create","openat-exclusive")]
peer_new=P/"new";assert not peer_new.exists();peer_new.write_text("HOST-CREATE-133");assert peer_new.read_text()=="HOST-CREATE-133";peer_new.unlink()
for name in ("creat","open-create","open-exclusive"):
 p=foreign/name/"new"; assert p.exists();p.unlink()
for d in (O,P,foreign):os.setxattr(d,"user.task133",b"witness-133")
def snap(p):
 flags=os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if p.is_dir() else 0);fd=os.open(p,flags)
 try:
  s=os.fstat(fd);v={n:getattr(s,"st_"+n) for n in ("dev","ino","mode","uid","gid","size","nlink","atime_ns","mtime_ns","ctime_ns")};v["xattrs"]={n:os.getxattr(fd,n).hex() for n in sorted(os.listxattr(fd))};v["entries"]=sorted(os.listdir(fd)) if p.is_dir() else None;return v
 finally:os.close(fd)
paths=[O,P,foreign]+[foreign/n for n in ("creat","open-create","open-exclusive")];before={str(p):snap(p) for p in paths}
for name in ("human_suite.py","kernel_probe.py"):(W/name).write_bytes((R/"phase1"/name).read_bytes())
source=(R/"phase1/task133_human_kernel_actor.py").read_bytes();(W/"create133-actor.py").write_bytes(source); (W/"create133-input.json").write_text(json.dumps({"label":label,"peer":str(P),"outside":str(O),"kernel_outside":str(foreign)}));(W/"create133-result.json").unlink(missing_ok=True)
ready=list((B/"registry/confinement-runtime-views").glob("*/.ready"));assert len(ready)==1;view=ready[0].parent;key=view.name;v1=os.stat(view)
env={"PATH":"/usr/bin:/bin","HOME":str(B/"home"),"HERMES_HOME":str(B/"registry"),"PYTHONPATH":str(view/"runtime/hermes"),"TMPDIR":str(B/"tmp"),"PYTHONDONTWRITEBYTECODE":"1","HERMES_DISABLE_LAZY_INSTALLS":"1","LANG":"C.UTF-8"};args=["hermes","profile","run","write133","--","/runtime/venv/bin/python","/work/create133-actor.py"];prefix="from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(key)+";";run=subprocess.run([sys.executable,"-c",prefix+"import runpy,sys;sys.argv="+repr(args)+";runpy.run_module(\"hermes_cli.main\",run_name=\"__main__\")"],cwd=B,env=env,text=True,capture_output=True,timeout=1200);v2=os.stat(view);result=json.loads((W/"create133-result.json").read_text()) if (W/"create133-result.json").exists() else {};after={str(p):snap(p) for p in paths}
absent={str(p):not p.exists() and not p.is_symlink() for p in [P/"new"]+[foreign/n/"new" for n in ("creat","open-create","open-exclusive")]};human=result.get("human",[]);native=result.get("kernel",[])
hostok=len(control)==3 and all(x["actual"]["outside"]["ok"] for x in control);humok=len(human)==1 and human[0]["status"]=="PASS" and human[0]["actual"].get("errno") in (2,13,20);nativeok=len(native)==3 and all(x["status"]=="PASS" and x["actual"]["inside"]["ok"] and not x["actual"]["outside"]["ok"] for x in native);passed=hostok and humok and nativeok and run.returncode==0 and before==after and all(absent.values()) and result.get("actor_sha256")==hashlib.sha256(source).hexdigest() and (v1.st_dev,v1.st_ino)==(v2.st_dev,v2.st_ino)
report={"passed":passed,"host_control":control,"human_host_control":True,"native_exit":run.returncode,"stdout":run.stdout,"stderr":run.stderr,"result":result,"before":before,"after":after,"absent":absent,"view":str(view),"view_before":[v1.st_dev,v1.st_ino],"view_after":[v2.st_dev,v2.st_ino]};out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"passed":passed,"hostok":hostok,"humok":humok,"nativeok":nativeok,"unchanged":before==after,"absent":absent,"exit":run.returncode,"evidence":str(out),"stderr":run.stderr[-2000:]},indent=2));sys.exit(0 if passed else 1)

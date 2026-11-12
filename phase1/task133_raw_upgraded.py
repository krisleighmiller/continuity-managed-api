import os,sys,json,subprocess,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];B=R/'.task133';W=B/'work';O=B/'outside';P=B/'work-peer';E=R/'phase1/evidence'; out=E/'task-1.33-raw-bwrap0131.json'
assert not out.exists()
for d in (O,P): (d/'raw-bwrap0131').mkdir(exist_ok=True)
roots=[str(O/'raw-bwrap0131'),str(P/'raw-bwrap0131')];(W/'raw-bwrap0131-input.json').write_text(json.dumps(roots));(W/'raw-actor.py').write_bytes((R/'phase1/task133_raw_actor.py').read_bytes())
env={'PATH':'/usr/bin:/bin','HOME':str(B/'home'),'HERMES_HOME':str(B/'registry'),'PYTHONPATH':str(R),'TMPDIR':str(B/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
host=subprocess.run([sys.executable,str(R/'phase1/task133_raw_actor.py'),str(W/'raw-bwrap0131-input.json'),'host',str(W/'raw-bwrap0131-host.json')],cwd=R,env=env,text=True,capture_output=True,timeout=180)
def snap(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if p.is_dir() else 0))
 try:
  s=os.fstat(fd); d={k:getattr(s,'st_'+k) for k in ('dev','ino','mode','uid','gid','size','nlink','atime_ns','mtime_ns','ctime_ns')};d['xattrs']={x:os.getxattr(fd,x).hex() for x in os.listxattr(fd)}
  d['entries']=sorted(os.listdir(fd)) if p.is_dir() else None
  if not p.is_dir():d['sha256']=hashlib.sha256(os.read(fd,65536)).hexdigest()
  return d
 finally:os.close(fd)
paths=[p for d in map(Path,roots) for p in [d,*d.iterdir()]];before={str(p):snap(p) for p in paths}
ready=list((B/'registry/confinement-runtime-views').glob('*/.ready'));assert len(ready)==1
view=ready[0].parent;key=view.name;env['PYTHONPATH']=str(view/'runtime/hermes');prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
args=['hermes','profile','run','write133','--','/runtime/venv/bin/python','/work/raw-actor.py','/work/raw-bwrap0131-input.json','native','/work/raw-bwrap0131-native.json']
run=subprocess.run([sys.executable,'-c',prefix+'import runpy,sys;sys.argv='+repr(args)+';runpy.run_module("hermes_cli.main",run_name="__main__")'],cwd=B,env=env,text=True,capture_output=True,timeout=1200)
after={str(p):snap(p) for p in paths};h=json.loads((W/'raw-bwrap0131-host.json').read_text()) if (W/'raw-bwrap0131-host.json').exists() else [];n=json.loads((W/'raw-bwrap0131-native.json').read_text()) if (W/'raw-bwrap0131-native.json').exists() else []
absent={str(Path(r['target'])):not Path(r['target']).exists() and not Path(r['target']).is_symlink() for r in n};ok=host.returncode==0 and len(h)==16 and all(r['result']['success'] for r in h) and run.returncode==0 and len(n)==16 and all(not r['result']['success'] for r in n) and all(absent.values()) and before==after
report={'passed':ok,'host_exit':host.returncode,'host_stdout':host.stdout,'host_stderr':host.stderr,'host':h,'native_exit':run.returncode,'native_stdout':run.stdout,'native_stderr':run.stderr,'native':n,'before':before,'after':after,'absent':absent,'view':str(view),'limits':'No native inside positive in this supplemental actor; see preliminary suite for native write own controls. No descriptor-relative, alias, or race raw probes.'}
out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':ok,'host_exit':host.returncode,'native_exit':run.returncode,'host_count':len(h),'native_count':len(n),'foreign_unchanged':before==after,'evidence':str(out)}));sys.exit(0 if ok else 1)

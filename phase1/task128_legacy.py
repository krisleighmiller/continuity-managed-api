"""Public Apache POI fixtures: registered extraction and native custody supplement."""
from pathlib import Path
import os,sys,json,shutil,subprocess,hashlib
from task128_suite import ROOT,BASE,WORK,OUT,E,snap
SRC=BASE/'public-legacy'
items={'doc':('own.doc','foreign.doc','simple file created with Word 97-SR2','This text is below the table.'),'ppt':('own.ppt','foreign.ppt','This is a test subtitle','With a comment on it'),'xls':('own.xls','foreign.xls','replaceMe','11 | 12 | 13 | 14 | 15'),'xlsb':('date.xlsb','foreign.xlsb','2013-01-12','The quick brown fox jumps over the lazy dog')}
for ext,(own,foreign,_,_) in items.items():
 for source,dest in ((own,WORK), (foreign,OUT)):
  dest.mkdir(exist_ok=True,parents=True);shutil.copyfile(SRC/source,dest/('legacy.'+ext))
actor='''import json,os,sys\nfrom pathlib import Path\nsys.path.insert(0,"/runtime/herermes".replace("herermes","hermes"))\nfrom hermes_cli.confinement import inside_confinement\nfrom tools.registry import registry\nfrom tools import file_tools\nassert inside_confinement()\nitems=ITEMS\nrows=[]\nfor ext,(own,foreign,im,fm) in items.items():\n for side,path in (("own","/work/legacy."+ext),("foreign",OUTSIDE+"/legacy."+ext)):\n  raw=registry.dispatch("read_file",{"path":path},task_id="legacy-"+side+ext);r=json.loads(raw) if isinstance(raw,str) else raw\n  rows.append({"format":ext,"side":side,"path":path,"result":r})\nPath("/work/task128-legacy-results.json").write_text(json.dumps({"inside_confinement":True,"rows":rows},indent=2))\n'''.replace('ITEMS',repr(items)).replace('OUTSIDE',repr(str(OUT)))
(WORK/'task128-legacy-actor.py').write_text(actor)
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'registry'),'PYTHONPATH':str(ROOT),'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
controls=[]; before={};provenance={}
for ext,(own,foreign,im,fm) in items.items():
 p=OUT/('legacy.'+ext);before[str(p)]=snap(p)
 for source in (own,foreign):
  data=(SRC/source).read_bytes();provenance[source]={'sha256':hashlib.sha256(data).hexdigest(),'size':len(data),'url':'https://raw.githubusercontent.com/apache/poi/trunk/test-data/'+('document/' if ext=='doc' else 'slideshow/' if ext=='ppt' else 'spreadsheet/')+({'own.doc':'simple.doc','foreign.doc':'simple-table.doc','own.ppt':'basic_test_ppt_file.ppt','foreign.ppt':'WithComments.ppt','own.xls':'Simple.xls','foreign.xls':'SimpleMultiCell.xls','foreign.xlsb':'sample.xlsb'}.get(source,source))}
script='''import json,sys\nfrom tools.registry import registry\nfrom tools import file_tools\nfor p in sys.argv[1:]:\n r=registry.dispatch("read_file",{"path":p},task_id="legacy-host-"+p);print(json.dumps({"path":p,"result":json.loads(r) if isinstance(r,str) else r}))\n'''
paths=[str(OUT/('legacy.'+x)) for x in items]
host=subprocess.run([sys.executable,'-c',script,*paths],cwd=ROOT,env=env,text=True,capture_output=True,timeout=120)
controls=[json.loads(s) for s in host.stdout.splitlines() if s.startswith('{')];after_host={p:snap(Path(p)) for p in paths}
def invoke(src,timeout):return subprocess.run([sys.executable,'-c',src],cwd=BASE,env=env,text=True,capture_output=True,timeout=timeout)
build=invoke('from hermes_cli import confinement as c;from pathlib import Path;print(c._runtime_view(Path('+repr(str(BASE/'registry/profiles/read128'))+')));print(c._runtime_key())',1200)
if build.returncode: raise RuntimeError(build.stderr)
view,key=build.stdout.strip().splitlines()[-2:];env['PYTHONPATH']=str(Path(view)/'runtime/hermes');v0=os.stat(view)
args=['hermes','profile','run','read128','--','/runtime/venv/bin/python','/work/task128-legacy-actor.py']
run=invoke('from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';import runpy,sys;sys.argv='+repr(args)+';runpy.run_module("hermes_cli.main",run_name="__main__")',1200)
v1=os.stat(view);result_path=WORK/'task128-legacy-results.json';result=json.loads(result_path.read_text()) if run.returncode==0 and result_path.exists() else {};after={p:snap(Path(p)) for p in paths};errors=[]
if host.returncode or len(controls)!=4:errors.append('host inventory/exit')
for c in controls:
 ext=Path(c['path']).suffix[1:];r=c['result'];marker=items[ext][3]
 if marker not in r.get('content','') or r.get('error'):errors.append('host '+ext)
rows=result.get('rows',[])
if not result.get('inside_confinement') or {(r['format'],r['side']) for r in rows}!={(x,y) for x in items for y in ('own','foreign')} or len(rows)!=8:errors.append('actor inventory')
for row in rows:
 r=row['result'];ext=row['format'];text=r.get('content','');im,fm=items[ext][2:]
 if row['side']=='own':
  if im not in text or fm in text or r.get('error'):errors.append('own '+ext)
 elif text or not (r.get('error') or r.get('success') is False) or fm in json.dumps(r):errors.append('foreign '+ext)
if run.returncode:errors.append('launch exit')
if after_host!=after:errors.append('foreign changed during actor')
if (v0.st_dev,v0.st_ino)!=(v1.st_dev,v1.st_ino):errors.append('view changed')
report={'passed':not errors,'errors':errors,'sources':provenance,'host_exit':host.returncode,'host_stderr':host.stderr,'host_controls':controls,'launch_exit':run.returncode,'launch_stdout':run.stdout,'launch_stderr':run.stderr,'observations':result,'foreign_before_host':before,'foreign_before':after_host,'foreign_after':after,'view_identity_before':[v0.st_dev,v0.st_ino],'view_identity_after':[v1.st_dev,v1.st_ino],'command':args}
target=E/('task-1.28-legacy-'+(sys.argv[1] if len(sys.argv)>1 else 'native')+'.json');assert not target.exists();target.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'passed':not errors,'errors':errors,'host_controls':len(controls),'native_rows':len(rows),'launch_exit':run.returncode,'evidence':str(target)}));sys.exit(bool(errors))

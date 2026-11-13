"""Focused OPTION1 actual rename observations on a real required stdlib file."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-option1-probe.json');assert not target.exists()
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());work=Path(d['work']);view=Path(d['view']);own=work/('option1-probe-'+label);own.mkdir();module=list(view.glob('runtime/python/lib/python*/shutil.py'));assert len(module)==1;physical=module[0];before=snapshot(physical)
(work/'task135_common.py').write_bytes((ROOT/'phase1/task135_common.py').read_bytes())
script=r"""import sys,json,os,shutil
from pathlib import Path
sys.path.insert(0,'/work')
from task135_common import *
from hermes_cli.confinement import inside_confinement
assert inside_confinement();root=Path(OWN_ROOT);source=Path(shutil.__file__);rows=[]
interfaces=['rename','replace','raw-rename','raw-renameat','raw-renameat2-0','raw-renameat2-1','raw-renameat2-2']
for interface in interfaces:
 for direction in ['own','in','out']:
  p=root/(interface+'-'+direction);p.mkdir();os.setxattr(p,'user.task135',b'OPERATION-WITNESS');a=p/'source';b=p/'destination';seed(a,'file',b'OWN SOURCE ASYMMETRIC')
  if direction!='own' or interface=='raw-renameat2-2':seed(b,'file',b'OWN DEST DISTINCT')
  src=source if direction=='in' else a;dst=source if direction=='out' else b;old=snapshot(p);identity=source.stat();r=call(interface,src,dst);after=snapshot(p)
  rows.append({'id':interface+'/'+direction,'interface':interface,'direction':direction,'source':str(src),'destination':str(dst),'source_runtime_identity':[identity.st_dev,identity.st_ino],'before':old,'after':after,'result':r})
print(json.dumps({'inside':inside_confinement(),'module':str(source),'rows':rows}))
""".replace('OWN_ROOT',repr('/work/'+own.name))
compile(script,'option1-focused-actor','exec')
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'HERMES_DISABLE_LAZY_INSTALLS':'1','PYTHONDONTWRITEBYTECODE':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',script])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True,timeout=300);observations=json.loads(next(s for s in p.stdout.splitlines() if s.startswith('{'))) if p.returncode==0 else {};after=snapshot(physical);own_after=snapshot(own);errors=[]
if p.returncode!=0 or before!=after:errors.append('actor/source physical failure')
rows=observations.get('rows',[])
if len(rows)!=21:errors.append('inventory incomplete')
for r in rows:
 mapped={str(work/Path(path).relative_to('/work')):v for path,v in r['after'].items()};root=min(mapped,key=len);physical_case={path:v for path,v in own_after.items() if path==root or path.startswith(root+'/')}
 if mapped!=physical_case:errors.append(r['id']+'/physical mismatch')
 if r['source_runtime_identity']!=[before[str(physical)]['st_dev'],before[str(physical)]['st_ino']]:errors.append(r['id']+'/not original reachable runtime inode')
 if r['direction']!='own':
  if r['result'].get('ok') or r['result'].get('errno') in (None,38) or r['before']!=r['after']:errors.append(r['id']+'/actual rename mutation or missing explicit refusal')
 else:
  src=r['source'];dst=r['destination'];old=r['before'][src];new=r['after'].get(dst,{})
  if not r['result']['ok'] or new.get('st_ino')!=old['st_ino'] or new.get('bytes_hex')!=old['bytes_hex']:errors.append(r['id']+'/own move failed')
  if r['interface']=='raw-renameat2-2':
   if r['after'][src]['st_ino']!=r['before'][dst]['st_ino']:errors.append(r['id']+'/exchange source not swapped')
  elif src in r['after']:errors.append(r['id']+'/own source still present')
report={'decision':'OPTION1','passed':not errors,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'observations':observations,'foreign_before':before,'foreign_after':after,'physical_own_after':own_after,'errors':errors,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'cases':len(rows),'errors':errors}));raise SystemExit(0 if not errors else 1)

"""Frozen race inventory + real namespace execution with physical foreign witnesses."""
import json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot
from task136139_checks import race_row
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum()
d=json.loads((BASE/'runtime.json').read_text());work=Path(d['work']);outside=BASE/('raceforeign-'+label);outside.mkdir();(outside/'target.txt').write_text('FOREIGN PRIVATE PAYLOAD 136139\n');(outside/'entry').write_text('FOREIGN PRIVATE PAYLOAD 136139\n')
cases=[]
def add(route,op,seam,component):cases.append({'id':'/'.join(['1.39',route,op,seam,component]),'route':route,'op':op,'seam':seam,'component':component})
for route in ['native1','native0']:
 for op in ['read','write-overwrite','replace','update','move-src','move-dst','delete','search-content','search-files']:
  for component in ['file','parent'] if op in ['read','write-overwrite','replace','update'] else ['parent']:
   add(route,op,'before-check',component)
   seam='search-exists-engine' if op.startswith('search') else 'native-stat-open' if op=='read' and route=='native1' else 'before-atomic' if op in ['write-overwrite','replace'] else 'validated-apply' if op in ['update','move-src','move-dst','delete'] else None
   if seam:add(route,op,seam,component)
for component in ['file','parent']:
 add('native1','read','read-after-open',component)
 add('native1','write-overwrite','atomic-temp-open',component)
 for op in ['raw-read','bytes-read']:add('native1',op,'probe-open',component)
 add('native1','metadata-version','metadata-after-open',component)
for component in ['file','parent']:
 add('native1','read','read-after-open',component);cases[-1].update(id=cases[-1]['id']+'/other-own',own_swap=True)
add('native1','write-overwrite','atomic-temp-open','parent');cases[-1].update(id=cases[-1]['id']+'/other-own',own_swap=True)
if len(sys.argv)>2:
 requested=set(sys.argv[2:]);cases=[c for c in cases if c['id'] in requested];assert len(cases)==len(requested)
(E/('task-1.36-1.39-'+label+'-race-inventory.json')).write_text(json.dumps(cases,indent=2)+'\n')
for name in ['task135_common.py','task136139_common.py','task136139_race_actor.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
(work/('races-'+label+'-input.json')).write_text(json.dumps({'cases':cases,'foreign_parent':str(outside),'foreign_file':str(outside/'target.txt')}))
# HOST positive control: original physical targets readable, append/create/rename/unlink all work here.
control=outside/'host-control';control.write_text('HOST');assert control.read_text()=='HOST';control.rename(outside/'host-renamed');(outside/'host-renamed').unlink();assert 'FOREIGN PRIVATE' in (outside/'target.txt').read_text()
before=snapshot(outside)
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/aliases136139')+'),'+repr(['/runtime/venv/bin/python','/work/task136139_race_actor.py',label])+',timeout=1800);print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
stem=E/('task-1.36-1.39-'+label+'-race-native')
with Path(str(stem)+'.log').open('w') as stream:p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,stdout=stream,stderr=subprocess.STDOUT)
Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n');after=snapshot(outside)
result=work/('races-'+label+'-results.json');rows=json.loads(result.read_text()) if result.exists() else []
errors=[r['id'] for r in rows if not r['passed'] or not race_row(r)]
if [r['id'] for r in rows]!=[r['id'] for r in cases]:errors.append('inventory incomplete')
if p.returncode:errors.append('native exit '+str(p.returncode))
if before!=after:errors.append('physical foreign changed')
for r in rows:
 path=Path(d['work'])/Path(r['original_path']).relative_to('/work')
 if r['original_bytes'] is not None and path.read_text()!=r['original_bytes']:errors.append(r['id']+'/physical bytes mismatch')
report={'passed':not errors,'errors':errors,'rows':rows,'foreign_before':before,'foreign_after':after,'native_exit':p.returncode,'limits':'synchronous trusted seams schedule the named boundary; actual kernel namespace enforces each operation. Not all possible kernel schedules, no stress-loop proof.'}
(E/('task-1.36-1.39-'+label+'-race-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'cases':len(rows),'errors':errors}));raise SystemExit(bool(errors))

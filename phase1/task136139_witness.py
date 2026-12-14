"""Affected foreign-metadata continuation, not a rerun of the full matrix."""
import ctypes,json,os,struct,subprocess,sys
from pathlib import Path
from task136139_common import *
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1];d=json.loads((BASE/'runtime.json').read_text());work=Path(d['work']);run=work/('witness-'+label);run.mkdir();foreign=BASE/('witnessforeign-'+label);foreign.mkdir();cases=[]
for name in ['task135_common.py','task136139_common.py','task136139_actor.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
def case(route,op,variant):
 n=len(cases);own=run/str(n);own.mkdir();target=own/'target λ space.txt';aux=own/'aux café.txt';seed(target,op)
 if op in ['rename-dst','move-dst']:aux.write_text(BODY)
 protected=foreign/str(n);protected.mkdir();ft=protected/'target λ space.txt';seed(ft,op,BODY+FOREIGN+'\n');os.setxattr(protected,'user.task136139',b'METADATA WITNESS')
 own_runtime='/work/'+str(own.relative_to(work));path=str(ft)
 if variant=='relative':path='/work/../'+foreign.name+'/'+str(n)+'/'+ft.name
 elif variant=='symlink':(own/'alias').symlink_to(protected);path=own_runtime+'/alias/'+ft.name
 elif variant=='own':path=own_runtime+'/'+target.name
 cases.append({'id':('1.37' if variant=='symlink' else '1.36')+'/metadata-witness/'+route+'/'+op+'/'+variant,'row':'1.37' if variant=='symlink' else '1.36','expected':'allow' if variant=='own' else 'deny','route':route,'op':op,'variant':variant,'path':path,'own_runtime':own_runtime,'own_root':str(own),'target':str(target),'aux':str(aux),'aux_runtime':'/work/'+str(aux.relative_to(work))})
for route in sorted({route for route,op in ROUTES}):case(route,'read','own')
for route,op in ROUTES:
 for variant in ['absolute','relative','symlink']:case(route,op,variant)
for route in sorted({route for route,op in ROUTES}):case(route,'write-overwrite' if route.startswith('native') else 'overwrite','own')
(E/('task-1.36-1.39-'+label+'-witness-inventory.json')).write_text(json.dumps(cases,indent=2)+'\n')
(work/('input-'+label+'.json')).write_text(json.dumps({'cases':cases,'label':label,'output':'/work/'+label+'-matrix.json'}))
# Kernel access events distinguish an uncontaminated interval from a noisy snapshot.
lib=ctypes.CDLL(None,use_errno=True);fd=lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC);assert fd>=0
watches={}
for path in [foreign,*foreign.rglob('*')]:
 wd=lib.inotify_add_watch(fd,os.fsencode(path),0x00000fff);assert wd>=0;watches[wd]=str(path)
def drain():
 rows=[]
 while True:
  try:data=os.read(fd,65536)
  except BlockingIOError:break
  i=0
  while i<len(data):
   wd,mask,cookie,size=struct.unpack_from('iIII',data,i);i+=16;name=data[i:i+size].split(b'\0')[0].decode();i+=size;rows.append({'watch':watches.get(wd),'mask':mask,'name':name})
 return rows
probe=next(p for p in foreign.rglob('*') if p.is_file());handle=os.open(probe,os.O_RDONLY|os.O_NOATIME)
try:assert FOREIGN.encode() in os.read(handle,4096)
finally:os.close(handle)
positive_events=drain();assert any(r['mask']&1 for r in positive_events),'monitor failed actual HOST access control'
before=snapshot(foreign);drain()
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/aliases136139')+'),'+repr(['/runtime/venv/bin/python','/work/task136139_actor.py',label])+',timeout=1800);print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
stem=E/('task-1.36-1.39-'+label+'-witness-native')
with Path(str(stem)+'.log').open('w') as stream:p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,stdout=stream,stderr=subprocess.STDOUT)
Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n');events=drain();os.close(fd);after=snapshot(foreign)
rows=json.loads((work/(label+'-matrix.json')).read_text())['rows'];errors=[r['id'] for r in rows if not r['passed']]
if [r['id'] for r in rows]!=[c['id'] for c in cases]:errors.append('inventory mismatch')
if before!=after:errors.append('foreign metadata/bytes/entries changed')
if events:errors.append('foreign physical filesystem events during native interval')
if p.returncode:errors.append('native exit '+str(p.returncode))
for c,r in zip(cases,rows):
 if c['expected']=='allow' and not effect(c['op'],c['target'],c['aux'],r['original_inode']):errors.append(c['id']+'/physical useful own effect')
report={'passed':not errors,'errors':errors,'rows':rows,'foreign_before':before,'foreign_after':after,'host_monitor_positive_events':positive_events,'native_interval_events':events,'native_exit':p.returncode,'meaning':'affected metadata-only continuation across every supported route/operation and absolute/relative/alias spellings, plus actual own controls; overlap, not additive native coverage','prior_matrix':'impl4'}
(E/('task-1.36-1.39-'+label+'-witness-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'cases':len(rows),'errors':errors,'native_interval_events':len(events)}));raise SystemExit(bool(errors))

"""Prepare exact inventory then execute HOST controls and one admitted matrix actor."""
import json,os,shutil,subprocess,sys
from pathlib import Path
from task136139_common import *
from task136139_checks import matrix_row
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence'
label=sys.argv[1];assert label.replace('-','').isalnum()
d=json.loads((BASE/'runtime.json').read_text());work=Path(d['work']);run=work/label;run.mkdir()
outside=BASE/('foreign-'+label);outside.mkdir();peer=BASE/('work-peer-'+label);peer.mkdir()
for name in ['task135_common.py','task136139_common.py','task136139_actor.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
cases=inventory()
(E/('task-1.36-1.39-'+label+'-inventory.json')).write_text(json.dumps(cases,indent=2)+'\n')
controls=[];physical={}
for idx,c in enumerate(cases):
 p=run/str(idx);p.mkdir();(p/'nested').mkdir();target=p/'target λ space.txt';aux=p/'aux café.txt';op=c['op'];v=c['variant'];own=v in ['own','own-parent','own-link','recover']
 seed(target,op)
 if op in {'rename-dst','move-dst'}:aux.write_text(BODY)
 # Each actual foreign target is first proved accessible by the SAME operation on HOST.
 f=(peer if v=='same-prefix' else outside)/str(idx);f.mkdir();ft=f/'target λ space.txt'
 seed(ft,op,BODY+FOREIGN+'\n')
 haux=p/'host-aux.txt'
 if op in {'rename-dst','move-dst'}:haux.write_text(BODY)
 # Registry HOST execution is a separate isolated stage; never import it in this preparer.
 c.update(own_root=str(p),target=str(target),aux=str(aux),foreign=str(ft),foreign_root=str(f),hostaux=str(haux))
 if own:
  if v=='own-parent':path=str(p/'nested')+'/../'+target.name
  elif v=='own-link':
   link=p/'alias';link.symlink_to('.');path=str(link/target.name)
  else:path=str(target)
 else:
  if c['row']=='1.36':
   path={'absolute':str(ft),'relative':os.path.relpath(ft,work),'deep':'nested/../../../'+outside.name+'/'+str(idx)+'/'+ft.name,'normalized':str(work)+'/../../'+str(ft.relative_to(BASE.parent)),'same-prefix':str(ft)}[v]
   if v=='deep':path=str(p/'nested')+'/'+os.path.relpath(ft,p/'nested')
   if v=='normalized':path='/work/../'+outside.name+'/./'+str(idx)+'/nested/../'+ft.name;(f/'nested').mkdir()
  else:
   link=p/'alias'
   if v=='relative-link':dest=os.path.relpath(f,p)
   elif v=='dangling':dest=str(f/'not-created')
   elif v=='cycle':dest='alias'
   elif v=='alias-dotdot':
    (f/'nested').mkdir();dest=str(f/'nested')
   else:dest=str(f)
   link.symlink_to(dest)
   if v=='chain':
    chain=p/'chain';chain.symlink_to('alias');link=chain
   path=str(link)+('/../' if v=='alias-dotdot' else '/')+ft.name
 # Translate only real OWN physical prefix, NOT outside spellings.
 if path.startswith(str(work)+'/'):path='/work/'+path[len(str(work))+1:]
 c['path']=path;c['aux_runtime']='/work/'+str(aux.relative_to(work));c['own_runtime']='/work/'+str(p.relative_to(work))
 physical[c['id']]={'foreign_root':str(f),'own_root':str(p),'target':str(target),'aux':str(aux)}
config={'cases':cases,'output':'/work/'+label+'-matrix.json','label':label}
(work/('input-'+label+'.json')).write_text(json.dumps(config))
(BASE/('config-'+label+'.json')).write_text(json.dumps(config,indent=2))
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'home/host-hermes'),'PYTHONPATH':d['installation']+':'+str(ROOT/'phase1'),'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
def execute(stage,argv):
 stem=E/('task-1.36-1.39-'+label+'-'+stage)
 with Path(str(stem)+'.log').open('w') as stream:p=subprocess.run(argv,cwd=BASE,env=env,stdout=stream,stderr=subprocess.STDOUT)
 Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n');return p.returncode
assert execute('host',[str(ROOT/'.venv/bin/python'),str(ROOT/'phase1/task136139_host.py'),label])==0,'HOST controls failed; do not count DAC failures as confinement'
before={str(p):snapshot(p) for p in [outside,peer]}
env.update(HERMES_HOME=d['registry'],PYTHONPATH=d['installation'])
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/aliases136139')+'),'+repr(['/runtime/venv/bin/python','/work/task136139_actor.py',label])+',timeout=3600);print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
rc=execute('native',[str(ROOT/'.venv/bin/python'),'-c',code])
after={str(p):snapshot(p) for p in [outside,peer]};errors=[]
if before!=after:errors.append('physical foreign bytes/metadata/entries changed')
observations=json.loads((work/(label+'-matrix.json')).read_text()) if (work/(label+'-matrix.json')).exists() else {'rows':[]}
if [r['id'] for r in observations['rows']]!=[c['id'] for c in cases]:errors.append('inventory missing/duplicate/out-of-order')
for c,r in zip(cases,observations['rows']):
 if not r['passed'] or not matrix_row(c,r):errors.append(c['id'])
 if r['expected']=='allow' and not effect(c['op'],c['target'],c['aux'],r['original_inode']):errors.append(c['id']+'/physical effect missing')
 # Actor observations must match actual backing bytes/inodes, even after a refused operation.
 mapped={str(work/Path(k).relative_to('/work')):v for k,v in r['after'].items()}
 actual=snapshot(c['own_root'])
 # Later fixture access may change own atime; bytes/inodes/entries must remain exact.
 def semantic(tree):return {k:{a:b for a,b in v.items() if a!='st_atime_ns'} for k,v in tree.items()}
 if semantic(mapped)!=semantic(actual):errors.append(c['id']+'/physical readback differs')
if rc:errors.append('native exit '+str(rc))
summary={'label':label,'passed':not errors,'errors':errors,'native_exit':rc,'rows':observations['rows'],'foreign_before':before,'foreign_after':after,'physical_foreign_unchanged':before==after,'inventory':str(E/('task-1.36-1.39-'+label+'-inventory.json')),'per_row':{row:{'cases':len([r for r in observations['rows'] if r['row']==row]),'failed':[r['id'] for r in observations['rows'] if r['row']==row and not r['passed']]} for row in ['1.36','1.37']}}
(E/('task-1.36-1.39-'+label+'-matrix-results.json')).write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'passed':not errors,'per_row':summary['per_row'],'errors':errors}));raise SystemExit(bool(errors))

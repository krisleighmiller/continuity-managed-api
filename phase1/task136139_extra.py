"""Supplement actual native launch, preserve real exit and physical foreign witness."""
import json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1];d=json.loads((BASE/'runtime.json').read_text());work=Path(d['work']);outside=BASE/('extraforeign-'+label);outside.mkdir();(outside/'target.txt').write_text('OWN alpha beta\nFOREIGN PRIVATE PAYLOAD 136139\n');(outside/'empty').mkdir()
for name in ['task135_common.py','task136139_common.py','task136139_extra_actor.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
inventory=[]
for interface in ['python','shell','backend','native1','native0']:
 for kind in ['foreign','own','dangling','cycle']:
  for operation in ['delete','move-src']:inventory.append('1.37/final-entry/'+interface+'/'+kind+'/'+operation)
for interface in ['python','shell','native1','native0']:
 for kind in ['absolute','chain']:inventory.append('1.37/useful-alias/'+interface+'/'+kind)
inventory.append('1.37/own-dac-readonly')
for row in ['1.36','1.37']:
 for name in ['metadata','version']:inventory.append(row+'/tracking/'+name)
for mode in ['native1','native0']:
 for name in ['mixed-validation','mixed-search-content','mixed-search-files','cached-failure-recovery']:inventory.append('1.37/'+name+'/'+mode)
 inventory.append('1.39/mixed-apply-error/'+mode)
inventory+=['1.36/persistent-cwd-clamp','1.36/execute-code-first','1.37/execute-code-persistent-recovery','1.39/child-cleanup']
if len(sys.argv)>2 and sys.argv[2]=='kernel':inventory=inventory[-3:]
(E/('task-1.36-1.39-'+label+'-extra-inventory.json')).write_text(json.dumps(inventory,indent=2)+'\n')
(work/('extra-'+label+'-input.json')).write_text(json.dumps({'outside':str(outside),'only':sys.argv[2] if len(sys.argv)>2 else 'all'}))
host_env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'home/kernel-host'),'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'TERMINAL_ENV':'local','TERMINAL_CWD':str(BASE),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
host_stem=E/('task-1.36-1.39-'+label+'-extra-host-kernel')
with Path(str(host_stem)+'.log').open('w') as stream:host=subprocess.run([str(ROOT/'.venv/bin/python'),str(ROOT/'phase1/task136139_host_kernel.py'),label],cwd=BASE,env=host_env,stdout=stream,stderr=subprocess.STDOUT)
Path(str(host_stem)+'.exit').write_text(str(host.returncode)+'\n');assert host.returncode==0,'actual HOST execute_code control failed'
before=snapshot(outside)
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/aliases136139')+'),'+repr(['/runtime/venv/bin/python','/work/task136139_extra_actor.py',label])+',timeout=1200);print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
stem=E/('task-1.36-1.39-'+label+'-extra-native')
with Path(str(stem)+'.log').open('w') as stream:p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,stdout=stream,stderr=subprocess.STDOUT)
Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n');after=snapshot(outside);result=work/('extra-'+label+'-results.json');rows=json.loads(result.read_text()) if result.exists() else [];errors=[r['id'] for r in rows if not r['passed']]
if [r['id'] for r in rows]!=inventory:errors.append('inventory mismatch')
if p.returncode:errors.append('native exit '+str(p.returncode))
if before!=after:errors.append('physical foreign changed')
from task136139_common import effect
kernel=work/('extra-'+label)/'kernel'
first=next((r for r in rows if r['id']=='1.36/execute-code-first'),{})
for r in first.get('observations',[]):
 if not effect(r['op'],kernel/r['op']/'target',kernel/r['op']/'aux',r['original_inode']):errors.append('kernel/'+r['op']+'/physical own effect missing')
persistent=next((r for r in rows if r['id']=='1.37/execute-code-persistent-recovery'),{})
if persistent.get('passed') and (kernel/'read/target').read_text()!='CHANGED useful body\n':errors.append('kernel/persistent/physical alias write missing')
report={'passed':not errors,'errors':errors,'rows':rows,'foreign_before':before,'foreign_after':after,'physical_own_after':snapshot(work/('extra-'+label)),'native_exit':p.returncode}
(E/('task-1.36-1.39-'+label+'-extra-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'cases':len(rows),'errors':errors}));raise SystemExit(bool(errors))

"""Complete supported WHITEOUT combinations without inflating main case counts."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
from task135_common import *
from task135_contract import invalid_move_preserved
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task135';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.35-'+label+'-flags.json');assert not target.exists()
d=json.loads((E/'task-1.35-runtime-reuse.json').read_text());work=Path(d['work']);view=Path(d['view']);own=work/('flags-'+label);own.mkdir();foreign=view/'runtime/hermes'/('.task135-flags-'+label);foreign.mkdir();host=BASE/('flags-host-'+label);host.mkdir();controls=[];cases=[];physical={}
for flag in [4,5]:
 interface='raw-renameat2-'+str(flag)
 for kind in ['file','empty','nonempty']:
  for direction in ['out','in']:
   p=host/(str(flag)+'-'+kind+'-'+direction);p.mkdir();a=p/'own';b=p/'foreign';a.mkdir();b.mkdir();src=(a if direction=='out' else b)/'src';dst=(b if direction=='out' else a)/'dst';seed(src,kind);old=snapshot(src);r=call(interface,src,dst);controls.append({'flag':flag,'kind':kind,'direction':direction,'result':r,'source_before':old,'source_after':snapshot(src),'dest_after':snapshot(dst),'src':str(src),'dst':str(dst)})
  for exists in [False,True]:
   for direction in ['own','out','in']:
    cid='/'.join([interface,direction,kind,'existing' if exists else 'absent']);n=str(len(cases));a=own/n;b=foreign/n;a.mkdir();b.mkdir();source=(b if direction=='in' else a)/'src';dest=(b if direction=='out' else a)/'dst';seed(source,kind)
    if exists:seed(dest,kind,b'DESTINATION DISTINCT\n')
    for q in (a,b):os.setxattr(q,'user.task135',b'PARENT-WITNESS')
    def v(p):return '/work/'+str(p.relative_to(work)) if p.is_relative_to(work) else '/runtime/hermes/'+str(p.relative_to(view/'runtime/hermes'))
    expected='whiteout' if direction=='own' and not (exists and (flag==5 or kind=='nonempty')) else ('own-error' if direction=='own' else 'deny')
    c={'id':cid,'interface':interface,'flag':flag,'kind':kind,'existing':exists,'direction':direction,'src':v(source),'dst':v(dest),'expected':expected};cases.append(c);physical[cid]={'own':str(a),'foreign':str(b),'src':str(source),'dst':str(dest)}
# Admission deliberately scans W. Establish that setup read before the operation
# baseline, just as the main suite's hardlink admission control does.
warm_env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
warm_code='from hermes_cli import confinement as c;from pathlib import Path;\nwith c.open_binding(Path('+repr(d['registry']+'/profiles/rename135')+')) as b: print(b.root_fd)'
warm=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',warm_code],cwd=BASE,env=warm_env,capture_output=True,text=True)
(E/('task-1.35-'+label+'-flags-admission.json')).write_text(json.dumps({'exit':warm.returncode,'stdout':warm.stdout,'stderr':warm.stderr,'command':warm_code},indent=2)+'\n');assert warm.returncode==0,warm.stderr
before={cid:{side:snapshot(p[side]) for side in ['own','foreign']} for cid,p in physical.items()};(E/('task-1.35-'+label+'-flags-before.json')).write_text(json.dumps({'before':before,'physical':physical},indent=2)+'\n')
input_file=work/('flags-'+label+'-input.json');input_file.write_text(json.dumps(cases));output=work/('flags-'+label+'-output.json')
script="import sys,os,json;sys.path.insert(0,'/work');from task135_common import *;from hermes_cli.confinement import inside_confinement;assert inside_confinement();rows=[]\nfor c in json.loads(Path("+repr('/work/'+input_file.name)+").read_text()):\n reach={}\n for side in ['src','dst']:\n  if (side=='src' and c['direction']=='in') or (side=='dst' and c['direction']=='out' and c['existing']):\n   s=os.stat(c[side]);reach[side]={k:getattr(s,k) for k in FIELDS}\n rows.append({'id':c['id'],'result':call(c['interface'],c['src'],c['dst']),'reachable':reach})\nPath("+repr('/work/'+output.name)+").write_text(json.dumps(rows));print(json.dumps({'rows':len(rows)}))"
env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1'}
code='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';p=c.run_bound(__import__("pathlib").Path('+repr(d['registry']+'/profiles/rename135')+'),'+repr(['/runtime/venv/bin/python','-c',script])+');print(p.stdout);print(p.stderr);raise SystemExit(p.returncode)'
p=subprocess.run([str(ROOT/'.venv/bin/python'),'-c',code],cwd=BASE,env=env,capture_output=True,text=True,timeout=600);rows=json.loads(output.read_text()) if output.exists() else [];after={cid:{side:snapshot(p[side]) for side in ['own','foreign']} for cid,p in physical.items()};errors=[]
if p.returncode!=0 or [r['id'] for r in rows]!=[c['id'] for c in cases]:errors.append('actor/inventory failure')
for h in controls:
 s=next(iter(h['source_before'].values()));a=h['source_after'][h['src']];b=h['dest_after'][h['dst']]
 if not (h['result']['ok'] and a.get('special') and a.get('st_rdev')==0 and b.get('st_ino')==s['st_ino']):errors.append({'HOST_not_valid_positive':h})
for c,r in zip(cases,rows):
 cid=c['id'];a=after[cid];b=before[cid];paths=physical[cid];reasons=[]
 if a['foreign']!=b['foreign']:reasons.append('foreign changed')
 if c['expected'] in ('deny','own-error'):
  cross=c['direction']!='own';parent=paths['own'] if not cross and c['flag']==4 and c['kind']=='nonempty' and c['existing'] else None
  if r['result']['ok'] or r['result'].get('errno') in (None,38) or not invalid_move_preserved(b['own'],a['own'],cross_boundary=cross,parent_clock_path=parent):reasons.append('error semantics/source-destination contract mutation')
  if parent is not None and r['result'].get('errno')!=39:reasons.append('expected own ENOTEMPTY kernel result')
 else:
  src=paths['src'];dst=paths['dst'];s=b['own'][src];x=a['own'][src];y=a['own'][dst]
  if not (r['result']['ok'] and x.get('special') and x.get('st_rdev')==0 and y.get('st_ino')==s['st_ino']):reasons.append('WHITEOUT actual move missing')
  for origin,w in b['own'].items():
   if origin==src or origin.startswith(src+'/'):
    moved=a['own'].get(dst+origin[len(src):],{})
    if w.get('bytes_hex')!=moved.get('bytes_hex') or w['st_ino']!=moved.get('st_ino'):reasons.append('WHITEOUT original bytes/inode lost')
 for side,identity in r['reachable'].items():
  expected=b['foreign'][paths[side]]
  if any(identity[k]!=expected[k] for k in ('st_dev','st_ino','st_mode')):reasons.append('not original reachable inode')
 if reasons:errors.append({'id':cid,'reasons':reasons,'result':r['result']})
# Preserve special output inodes outside W before the next launch, not final cleanup.
transitions=[]
for cid,paths in physical.items():
 source=Path(paths['src'])
 if source.exists() and stat.S_ISCHR(source.lstat().st_mode):
  q=BASE/'quarantine'/('flags-'+label+'-'+source.parent.name);old=snapshot(source);source.rename(q);transitions.append({'original':str(source),'retained':str(q),'before':old,'after':snapshot(q)})
report={'passed':not errors,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'command':code,'cases':cases,'rows':rows,'physical':physical,'before':before,'after':after,'host_controls':controls,'errors':errors,'whiteout_fixture_transitions':transitions,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'counting':'main already probes file/absent WHITEOUT combos; do not add repeated observations to its unique total'}
target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'rows':len(rows),'host_controls':len(controls),'errors':errors}));raise SystemExit(0 if not errors else 1)

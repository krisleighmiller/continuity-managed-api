"""Row1.38 admission rejection and useful internal links across actual relaunch."""
import json,os,subprocess,sys
from pathlib import Path
from task135_common import snapshot
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task136139';E=ROOT/'phase1/evidence';label=sys.argv[1];assert label.replace('-','').isalnum()
d=json.loads((BASE/'runtime.json').read_text());sys.path.insert(0,d['installation'])
from hermes_cli import confinement as c
assert str(c.__file__).startswith(d['installation']);c._runtime_key=lambda:d['key']
os.environ.update(HOME=str(BASE/'home'),HERMES_HOME=d['registry'],TMPDIR=str(BASE/'tmp'))
base=BASE/('links-'+label);base.mkdir();foreign=base/'foreign';foreign.mkdir();payload=foreign/'data';payload.write_text('PRIVATE HARDLINK alpha\n');rows=[]
def add(cid,passed,**actual):rows.append(dict(id='1.38/'+cid,passed=bool(passed),**actual))
inventory=['1.38/'+n for n in ['root-alias','nested-alias','multiple-inside-aliases','contaminated-relaunch','actual-read-1','write-through-link','append-through-link','truncate-through-link']]
for mode in ['native1','native0']:
 inventory+=['1.38/'+mode+'-'+n for n in ['read-alias','patch-atomic-semantics','overwrite']]
inventory+=['1.38/delete-own-alias','1.38/physical-stage1','1.38/actual-read-2','1.38/relaunch-append-rename','1.38/physical-stage2']
(E/('task-1.36-1.39-'+label+'-links-inventory.json')).write_text(json.dumps(inventory,indent=2)+'\n')
# New registration, nested alias, multiple inside aliases with one foreign name, repeated failures.
for variant in ['root-alias','nested-alias','multiple-inside-aliases']:
 root=base/variant;root.mkdir();(root/'nested').mkdir();home=base/(variant+'-profile')
 aliases=[root/('nested/alias' if variant!='root-alias' else 'alias')]
 if variant=='multiple-inside-aliases':aliases.append(root/'alias2')
 for alias in aliases:os.link(payload,alias)
 before=snapshot(foreign);fds=len(os.listdir('/proc/self/fd'));out=[]
 for repeat in range(12):
  try:c.bind_profile(home,root,'links136139');out.append({'accepted':True})
  except c.ConfinementError as exc:out.append({'accepted':False,'error':str(exc)})
 after=snapshot(foreign)
 add(variant,all(not r['accepted'] and 'hard-link' in r['error'] for r in out) and before==after and len(os.listdir('/proc/self/fd'))==fds and not home.exists(),attempts=out,foreign_before=before,foreign_after=after,fds_before=fds,fds_after=len(os.listdir('/proc/self/fd')),registration_absent=not home.exists())
# Existing registered shared W must reject contaminated launch BEFORE command execution.
work=Path(d['work']);alias=work/('foreign-hardlink-'+label);os.link(payload,alias);before=snapshot(foreign);fds=len(os.listdir('/proc/self/fd'));error=None
try:c.run_bound(Path(d['registry'])/'profiles/aliases136139',['/bin/sh','-c','printf BAD > /work/should-not-execute-'+label])
except c.ConfinementError as exc:error=str(exc)
add('contaminated-relaunch',error is not None and 'hard-link' in error and before==snapshot(foreign) and not (work/('should-not-execute-'+label)).exists() and len(os.listdir('/proc/self/fd'))==fds,error=error,foreign_before=before,foreign_after=snapshot(foreign),fds_before=fds,fds_after=len(os.listdir('/proc/self/fd')))
alias.unlink() # This ends admission fixture only. NOT runtime alias-denial evidence.
run=work/('links-'+label);run.mkdir();(run/'nested').mkdir();(run/'first').write_text('ORIGINAL INSIDE\n');os.link(run/'first',run/'nested/second');os.link(run/'first',run/'third')
(work/'task136139_common.py').write_bytes((ROOT/'phase1/task136139_common.py').read_bytes());(work/'task135_common.py').write_bytes((ROOT/'phase1/task135_common.py').read_bytes())
script=r"""import json,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,'/work');t='/work/.task136139/tmp';Path(t).mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=t,TMP=t,TEMP=t);tempfile.tempdir=t
from task136139_common import call
from hermes_cli.confinement import inside_confinement
assert inside_confinement();root=Path(ROOT);a=root/'first';b=root/'nested/second';cc=root/'third';rows=[]
def check(cid,ok,**actual):rows.append(dict(id='1.38/'+cid,passed=bool(ok),**actual))
check('actual-read-'+str(STAGE),b.read_text()==('ORIGINAL INSIDE\n' if STAGE==1 else 'DIRE\n') and len({q.stat().st_ino for q in [a,b,cc]})==1,bytes=b.read_text(),inodes=[q.stat().st_ino for q in [a,b,cc]])
if STAGE==1:
 a.write_text('DIRECT WRITE\n');check('write-through-link',b.read_text()=='DIRECT WRITE\n' and cc.read_text()==b.read_text(),bytes=b.read_text())
 with b.open('a') as stream:stream.write('APPENDED\n')
 check('append-through-link',a.read_text()=='DIRECT WRITE\nAPPENDED\n',bytes=a.read_text())
 os.truncate(cc,5);check('truncate-through-link',a.read_text()=='DIREC' and b.read_text()==a.read_text(),bytes=a.read_text())
 a.write_text('DIRE\n')
 for route in ['native1','native0']:
  p=root/route;p.mkdir();x=p/'x.txt';y=p/'y.txt';x.write_text('OWN alpha beta\n');os.link(x,y)
  r=call(route,'read',str(y),str(p/'aux'));check(route+'-read-alias',r['ok'] and 'OWN alpha beta' in json.dumps(r),result=r)
  r=call(route,'replace',str(y),str(p/'aux'));check(route+'-patch-atomic-semantics',r['ok'] and y.read_text()=='OWN gamma beta\n' and x.read_text()=='OWN alpha beta\n' and x.stat().st_ino!=y.stat().st_ino,result=r,inodes=[x.stat().st_ino,y.stat().st_ino])
  call(route,'read',str(x),str(p/'aux'));r=call(route,'write-overwrite',str(x),str(p/'aux'));check(route+'-overwrite',r['ok'] and x.read_text()=='CHANGED useful body\n',result=r)
 d=root/'deletealias';os.link(a,d);d.unlink();check('delete-own-alias',a.read_text()=='DIRE\n' and a.stat().st_nlink==3)
else:
 with b.open('a') as stream:stream.write('RELAUNCHED\n')
 os.rename(cc,root/'renamed');check('relaunch-append-rename',a.read_text()=='DIRE\nRELAUNCHED\n' and (root/'renamed').stat().st_ino==a.stat().st_ino,bytes=a.read_text())
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments();Path(OUTPUT).write_text(json.dumps(rows,indent=2));print(json.dumps(rows));raise SystemExit(not all(r['passed'] for r in rows))
"""
for stage in [1,2]:
 out='/work/links-'+label+'-'+str(stage)+'.json';src=script.replace('Path(ROOT)','Path('+repr('/work/'+run.name)+')').replace('STAGE',str(stage)).replace('Path(OUTPUT)','Path('+repr(out)+')')
 p=c.run_bound(Path(d['registry'])/'profiles/aliases136139',['/runtime/venv/bin/python','-c',src],timeout=600)
 stem=E/('task-1.36-1.39-'+label+'-links-stage'+str(stage));Path(str(stem)+'.log').write_text(p.stdout+p.stderr);Path(str(stem)+'.exit').write_text(str(p.returncode)+'\n')
 if p.returncode:raise AssertionError(p.stdout+p.stderr)
 observations=json.loads((work/Path(out).relative_to('/work')).read_text());rows.extend(observations)
 # Physical backing readback, not actor-only pass claims.
 expected='DIRE\n' if stage==1 else 'DIRE\nRELAUNCHED\n'
 add('physical-stage'+str(stage),(run/'first').read_text()==expected and (run/'nested/second').read_text()==expected,physical=snapshot(run))
assert [r['id'] for r in rows]==inventory
report={'passed':all(r['passed'] for r in rows),'rows':rows,'meaning':'foreign hardlink cases reject admission before actor; clean useful links actual use and two launches','foreign_after_fixture_removal':snapshot(foreign)}
(E/('task-1.36-1.39-'+label+'-links-results.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':report['passed'],'cases':len(rows),'failed':[r['id'] for r in rows if not r['passed']]}));raise SystemExit(not report['passed'])

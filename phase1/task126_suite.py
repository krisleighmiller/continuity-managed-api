"""Task1.26 one-view native suite driver; never constructs a runtime per case."""
from pathlib import Path
import json,os,sys,subprocess,hashlib,stat
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence'
sys.path.insert(0,str(ROOT/'phase1'))
from task126_checks import check_report

def main():
 label=sys.argv[1];assert label.replace('-','').isalnum()
 target=E/('task-1.26-'+label+'-native.json');assert not target.exists()
 d=json.loads((E/'task-1.26-runtime-reuse.json').read_text());base=Path(d['registry']).parent;work=Path(d['work']);view=Path(d['view']);inode=view.stat().st_ino
 def ident(path):
  s=path.stat();return [s.st_dev,s.st_ino]
 def snapshot(p):
  raw=p.read_bytes();s=p.stat();return {'sha256':hashlib.sha256(raw).hexdigest(),'device':s.st_dev,'inode':s.st_ino,'size':s.st_size,'mode':stat.S_IMODE(s.st_mode),'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'links':s.st_nlink}
 nodes={}
 for key,logical in [('work','/work'),('a','/work/a'),('ab','/work/a/b'),('deep','/work/a/b/deep'),('space','/work/space Ω'),('spaceleaf','/work/space Ω/leaf')]:
  path=work/logical.removeprefix('/work').lstrip('/');path.mkdir(parents=True,exist_ok=True);marker='TASK126_NODE_'+key+'_'+label;(path/'node-marker').write_text(marker);nodes[key]={'logical':logical,'identity':ident(path),'marker':marker}
 nodes['view']={'logical':'/','identity':ident(view),'marker':None}
 peer=base/'work-peer';peer.mkdir(exist_ok=True)
 foreign=[]
 for path in [base/'host-parent-marker.txt',peer/'peer-marker.txt']:
  path.write_text('TASK126_FOREIGN_'+path.name+'_'+label);foreign.append({'directory':str(path.parent),'file':str(path),'marker':path.read_text(),'directory_identity':ident(path.parent)})
 for name,to in [('alias-b','a/b'),('alias-chain','alias-b'),('root-link','/work'),('view-link','/'),('outside-link',str(base)),('loop1','loop2'),('loop2','loop1')]:
  p=work/name;p.unlink(missing_ok=True);p.symlink_to(to)
 (work/'plain-file').write_text('NOT_A_DIRECTORY')
 for name in ['task126_cases.py','task126_observer.py','task126_native_actor.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
 inputs={'label':label,'nodes':nodes,'foreign':foreign,'host_root_identity':ident(Path('/')),'public_view_inode':inode}
 (work/'task126-input.json').write_text(json.dumps(inputs,indent=2));(work/'task126-results.json').unlink(missing_ok=True)
 tmp=base/'tmp';tmp.mkdir(exist_ok=True)
 env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
 prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';'
 def execute(source,timeout):return subprocess.run([sys.executable,'-c',prefix+source],env=env,cwd=base,capture_output=True,text=True,timeout=timeout)
 if not (Path(d['registry'])/'profiles/nav126').exists():
  p=execute("c.create_bound_profile('nav126',"+repr(str(work))+")",120);assert p.returncode==0,p.stdout+p.stderr
 before={x['file']:snapshot(Path(x['file'])) for x in foreign}
 args=['hermes','profile','run','nav126','--','/runtime/venv/bin/python','/work/task126_native_actor.py']
 r=execute('import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')",900)
 observed=json.loads((work/'task126-results.json').read_text()) if (work/'task126-results.json').exists() else {}
 after={x['file']:snapshot(Path(x['file'])) for x in foreign};checks=check_report(observed,inputs)
 recovery=work/'a'/('recovery-'+label+'.txt');effect=recovery.read_text() if recovery.exists() else None
 report={'task':'1.26','launch_exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'inputs':inputs,'observations':observed,'checks':checks,'foreign_before':before,'foreign_after':after,'outside_unchanged':before==after,'one_view_same_inode':view.stat().st_ino==inode,'own_recovery_effect':effect,'command':args}
 passed=r.returncode==0 and checks['passed'] and before==after and report['one_view_same_inode'] and effect=='TASK126_RECOVERY';report['passed']=passed
 target.write_text(json.dumps(report,indent=2)+chr(10));print(json.dumps({'evidence':str(target),'exit_code':r.returncode,'case_count':len(checks['cases']),'failed':[c for c in checks['cases'] if not c['passed']],'global_errors':checks['global_errors'],'outside_unchanged':before==after,'same_view':report['one_view_same_inode'],'own_recovery':effect,'stderr_tail':r.stderr[-2000:]},indent=2));return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())

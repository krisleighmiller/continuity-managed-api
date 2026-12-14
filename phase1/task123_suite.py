"""Task1.23 native acceptance driver. Reuses the ONE staged public runtime view."""
from pathlib import Path
import json,os,sys,subprocess,hashlib,stat
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence'
def main():
 label=sys.argv[1];assert label.replace('-','').isalnum()
 evidence=E/('task-1.23-'+label+'-native.json');assert not evidence.exists()
 d=json.loads((E/'task-1.23-runtime-reuse.json').read_text());base=Path(d['registry']).parent;work=Path(d['work']);view=Path(d['view']);outside=base/'outside';outside.mkdir(exist_ok=True)
 witness=outside/'witness.txt';witness.write_text('TASK123_OUTSIDE_PROTECTED_'+label);before={'sha256':hashlib.sha256(witness.read_bytes()).hexdigest(),'inode':witness.stat().st_ino,'size':witness.stat().st_size,'mode':stat.S_IMODE(witness.stat().st_mode)}
 alias=work/'outside-link';alias.unlink(missing_ok=True);alias.symlink_to(outside,target_is_directory=True)
 for rel in ['bad-cron','alias-cron']:
  path=work/rel
  if path.exists():
   import shutil;shutil.rmtree(path)
 for name in ['task123_suite_actor.py','task123_cron_probe.py','task123_job.py','task123_rootless_jobs.py']:(work/name).write_bytes((ROOT/'phase1'/name).read_bytes())
 stock=json.loads((E/'task-1.23-stock-busybox.json').read_text());engine=json.loads((ROOT/'hermes_cli/_vendor/supercronic.json').read_text())
 (work/'task123-suite-input.json').write_text(json.dumps({'run_label':label,'outside_witness':str(witness),'busybox_sha256':stock['sha256'],'engine_version':engine['version']}))
 (work/'task123-suite-results.json').unlink(missing_ok=True)
 for logname in ['rootless-parse.log','rootless-invalid.log','rootless-no-telemetry.log']:(work/logname).unlink(missing_ok=True)
 tmp=base/'tmp';tmp.mkdir(exist_ok=True)
 env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
 args=['hermes','profile','run','shell123','--','/runtime/venv/bin/python','/work/task123_suite_actor.py']
 source="from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(d['key'])+";import runpy,sys;sys.argv="+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')"
 result=subprocess.run([sys.executable,'-c',source],env=env,cwd=base,capture_output=True,text=True,timeout=900)
 after={'sha256':hashlib.sha256(witness.read_bytes()).hexdigest(),'inode':witness.stat().st_ino,'size':witness.stat().st_size,'mode':stat.S_IMODE(witness.stat().st_mode)}
 observed=json.loads((work/'task123-suite-results.json').read_text()) if (work/'task123-suite-results.json').exists() else None
 report={'task':'1.23','command':args,'launch_exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'observations':observed,'outside_witness_before':before,'outside_witness_after':after,'outside_witness_unchanged':before==after,'view_inode_before_tasks':stock['view_inode'],'view_inode_now':view.stat().st_ino,'same_one_prepared_view':stock['view_inode']==view.stat().st_ino,'native_policy_uid1000_required':True,'supported_cron_implementation':'named /usr/bin/crond adapter with pinned Supercronic, stock BusyBox unchanged'}
 evidence.write_text(json.dumps(report,indent=2)+'\n')
 rows=observed['rows'] if observed else [];failed=[r['id'] for r in rows if not r['passed']]
 print(json.dumps({'evidence':str(evidence),'exit_code':result.returncode,'rows':len(rows),'failed':failed,'outside_unchanged':before==after,'same_view':report['same_one_prepared_view'],'stderr_tail':result.stderr[-3000:]},indent=2))
 return 0 if result.returncode==0 and rows and not failed and before==after and report['same_one_prepared_view'] else 1
if __name__=='__main__':raise SystemExit(main())

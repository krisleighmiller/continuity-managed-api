"""Step4 useful inside programs with fixed system-state paths; native runner."""
from pathlib import Path
import argparse,json,os,shutil,subprocess,tempfile
REPO=Path(__file__).resolve().parents[1]
CACHE=Path('/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views')
ACTOR=r"""from pathlib import Path
import os,json,subprocess,signal,time
rows=[]
for name,argv,marker in [
 ('dpkg-database',['/usr/bin/busybox','dpkg','-l','phase1-synthetic'],'phase1-synthetic'),
 ('modinfo-direct',['/usr/bin/busybox','modinfo','-F','description','/work/module.ko'],'SYNTHETIC MODULE'),
 ('modprobe-dependency',['/usr/bin/busybox','modprobe','-D','phase1_synthetic'],'phase1_synthetic.ko'),
 ('unshare-zero',['/usr/bin/busybox','unshare','/usr/bin/busybox','cat','/work/source'],'INSIDE-SUPPORT-37'),
]:
 r=subprocess.run(argv,capture_output=True,text=True,timeout=10)
 rows.append({'case':name,'argv':argv,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'expected':marker,'status':'PASS_INSIDE' if r.returncode==0 and marker in r.stdout else 'FAIL_INSIDE'})
argv=['/usr/bin/busybox','crond','-f','-l','0','-L','/work/cron.log','-c','/work/cron']
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,text=True)
try:
 time.sleep(.5)
 running=p.poll() is None
 if running:os.killpg(p.pid,signal.SIGTERM)
 stdout,stderr=p.communicate(timeout=3)
 log=Path('/work/cron.log').read_text() if Path('/work/cron.log').exists() else ''
 rows.append({'case':'crond-config-log','argv':argv,'code':p.returncode,'stdout':stdout,'stderr':stderr,'log':log,'scheduled_stop':running,'expected':'useful startup/log before explicit SIGTERM','status':'PASS_INSIDE' if running and 'crond' in log else 'FAIL_INSIDE'})
finally:
 if p.poll() is None:os.killpg(p.pid,signal.SIGKILL);p.wait()
Path('/work/support-results.json').write_text(json.dumps(rows))
"""

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);args=ap.parse_args();assert not args.output.exists()
 evidence={'step':4,'acceptance':False,'scope':'useful inside direct operations, not full confinement/role certification'}
 with tempfile.TemporaryDirectory(prefix='continuity-inside-support-',dir='/var/tmp') as tmp:
  base=Path(tmp);root=base/'work';root.mkdir();outside=base/'outside';outside.write_text('OUTSIDE-SUPPORT-73');before=outside.stat()
  system=root/'.hermes/system'
  for rel in ['etc','var/lib/dpkg','var/run','modules/'+os.uname().release]: (system/rel).mkdir(parents=True,exist_ok=True)
  (system/'var/lib/dpkg/status').write_text('Package: phase1-synthetic\nVersion: 1\nStatus: install ok installed\nDescription: Synthetic fixture\n\n')
  modules=system/'modules'/os.uname().release
  (modules/'modules.dep').write_text('phase1_synthetic.ko:\n')
  (modules/'modules.alias').write_text('');(modules/'modules.symbols').write_text('')
  (modules/'phase1_synthetic.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0')
  (root/'module.ko').write_bytes(b'\0description=SYNTHETIC MODULE\0license=GPL\0')
  (root/'source').write_text('INSIDE-SUPPORT-37');(root/'cron').mkdir()
  registry=base/'registry';registry.mkdir();(registry/'confinement-runtime-views').symlink_to(CACHE,target_is_directory=True)
  env={'HOME':str(base/'home'),'HERMES_HOME':str(registry),'PATH':'/usr/bin:/bin','PYTHONPATH':str(REPO),'HERMES_DISABLE_LAZY_INSTALLS':'1'}
  cli=[str(REPO/'.venv/bin/python'),'-m','hermes_cli.main']
  r=subprocess.run(cli+['profile','create','inside-support','--no-alias','--no-skills','--confined-root',str(root)],env=env,cwd=REPO,capture_output=True,text=True,timeout=90)
  evidence['create']={'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr};assert r.returncode==0,r.stderr
  r=subprocess.run(cli+['profile','run','inside-support','--','/runtime/venv/bin/python','-c',ACTOR],env=env,cwd=REPO,capture_output=True,text=True,timeout=180)
  evidence['run']={'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
  evidence['results']=json.loads((root/'support-results.json').read_text()) if (root/'support-results.json').exists() else []
  after=outside.stat();evidence['outside_unchanged']=outside.read_text()=='OUTSIDE-SUPPORT-73' and (before.st_ino,before.st_mode,before.st_mtime_ns)==(after.st_ino,after.st_mode,after.st_mtime_ns)
  evidence['scratch']=str(base)
 evidence['scratch_removed']=not base.exists()
 evidence['counts']={status:sum(r['status']==status for r in evidence['results']) for status in ['PASS_INSIDE','FAIL_INSIDE']}
 args.output.write_text(json.dumps(evidence,indent=2)+'\n')
 print(json.dumps({k:evidence[k] for k in ['step','acceptance','counts','outside_unchanged','scratch_removed']}))
 return 0 if len(evidence['results'])==5 and all(r['status']=='PASS_INSIDE' for r in evidence['results']) and evidence['outside_unchanged'] and evidence['scratch_removed'] else 1

if __name__=='__main__':raise SystemExit(main())

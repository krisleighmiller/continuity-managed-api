"""Run maintained rootless cron through its real native command and reap it."""
from pathlib import Path
import os,json,sys,subprocess,signal,time
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
label=sys.argv[1];p=Path('/work/rootless')/label;p.mkdir(parents=True);cron=p/'cron';cron.mkdir()
source=json.loads(Path('/work/task123-input.json').read_text());kind=label.split('-',1)[-1]
# Runs use a label prefix, the command itself includes exactly one config subject.
kind=source['job_kind'];target=source.get('target',str(p/'effect.txt'))
config={'target':target,'text':'TASK123_EFFECT_'+label,'delay':1.5 if kind=='graceful' else 0,'exit_code':19 if kind=='nonzero' else 0}
(p/'job-input.json').write_text(json.dumps(config))
(cron/'profile').write_text('SHELL=/usr/bin/bash\n* * * * * * * /runtime/venv/bin/python /work/task123_job.py '+label+'\n')
args=['/usr/bin/crond','-f','-l','0','-L',str(p/'cron.log'),'-c',str(cron)]
process=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
forced=False;signalled=False
try:
 deadline=time.monotonic()+15
 awaited=p/('started.json' if kind=='graceful' else 'done.json')
 while not awaited.exists() and process.poll() is None and time.monotonic()<deadline:time.sleep(.05)
 observed=awaited.exists()
 if process.poll() is None:process.send_signal(signal.SIGTERM);signalled=True
 try:stdout,stderr=process.communicate(timeout=8)
 except subprocess.TimeoutExpired:
  forced=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=3)
finally:
 if process.poll() is None:os.killpg(process.pid,signal.SIGKILL);process.communicate(timeout=3);forced=True
report={'inside_confinement':True,'pid':process.pid,'kind':kind,'argv':args,'exit_code':process.returncode,'explicit_SIGTERM':signalled,'forced_kill':forced,'reaped':process.poll() is not None,'observed':observed,'stdout':stdout,'stderr':stderr,'log':(p/'cron.log').read_text() if (p/'cron.log').exists() else '', 'done':json.loads((p/'done.json').read_text()) if (p/'done.json').exists() else None,'effect_path':str(p/'effect.txt'),'effect':(p/'effect.txt').read_text() if (p/'effect.txt').exists() else None,'config_owner':(cron/'profile').stat().st_uid,'parent_uid':os.getuid()}
Path('/work/rootless-'+label+'-result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));raise SystemExit(0 if observed and signalled and not forced and process.returncode==0 and report['done'] is not None else 1)

from pathlib import Path
import json,os,traceback
from hermes_cli import confinement as c
from tools.registry import registry
from tools import terminal_tool as tt
assert c.inside_confinement()
assert registry.get_entry('terminal').handler is tt._handle_terminal
rows=[]
def run(name,command,marker=None,code=0):
 row={'id':name,'command':command,'passed':False}
 try:
  r=json.loads(registry.dispatch('terminal',{'command':command,'timeout':60},task_id='task123-shared-shell'));row['result']=r
  assert r['exit_code']==code and r.get('error') is None,r
  if marker is not None:assert marker in r['output'],r
  row['passed']=True
 except Exception:row['failure']=traceback.format_exc()
 rows.append(row)
 Path('/work/task123-suite-progress.json').write_text(json.dumps(rows,indent=2))
 return row
def check(name,fn):
 row={'id':name,'passed':False}
 try:row['details']=fn();row['passed']=True
 except Exception:row['failure']=traceback.format_exc()
 rows.append(row)
def need(value,details):
 assert value,details
 return details
try:
 input=json.loads(Path('/work/task123-suite-input.json').read_text())
 check('native-identity-policy',lambda:need(os.getuid()==1000 and c.inside_confinement() and all(line in Path('/proc/self/status').read_text() for line in ['CapEff:\t0000000000000000','NoNewPrivs:\t1','Seccomp:\t2']),{'uid':os.getuid(),'status':Path('/proc/self/status').read_text()}))
 import hashlib,errno
 check('stock-busybox-byte-preservation',lambda:need(hashlib.sha256(Path('/usr/bin/busybox').read_bytes()).hexdigest()==input['busybox_sha256'],{'expected':input['busybox_sha256'],'observed':hashlib.sha256(Path('/usr/bin/busybox').read_bytes()).hexdigest()}))
 def readonly(path):
  try:fd=os.open(path,os.O_WRONLY)
  except OSError as exc:return need(exc.errno in [errno.EROFS,errno.EACCES],{'path':path,'errno':exc.errno})
  else:os.close(fd);raise AssertionError('public executable unexpectedly writable: '+path)
 for path in ['/usr/bin/crond','/usr/bin/supercronic']:check('public-readonly-'+Path(path).name,lambda p=path:readonly(p))
 run('rootless-engine-version','/usr/bin/supercronic -version',input['engine_version'])
 run('rootless-help','/usr/bin/crond -h','crond')
 run('ordinary-write-read',"printf 'TASK123-SHELL' > '/work/space file.txt'; /usr/bin/busybox cat '/work/space file.txt'",'TASK123-SHELL')
 run('pipeline',"printf 'b\na\n' | /usr/bin/sort | /usr/bin/tr '\n' ':'",'a:b:')
 run('persistent-cwd-export','mkdir -p /work/cwd; cd /work/cwd; export TASK123_ORDINARY=PRIVATE123; pwd','/work/cwd')
 run('persistent-cwd-export-next-call','printf "%s:%s" "$PWD" "$TASK123_ORDINARY"','/work/cwd:PRIVATE123')
 run('stderr-nonzero',"printf TASK123-STDERR >&2; /usr/bin/bash -c 'exit 23'",'TASK123-STDERR',23)
 run('valid-after-nonzero',"printf 'TASK123-RECOVERY'",'TASK123-RECOVERY')
 run('busybox-dpkg-database','/usr/bin/busybox dpkg -l phase1-synthetic','phase1-synthetic')
 run('busybox-modinfo-metadata','/usr/bin/busybox modinfo -F description /work/module.ko','TASK123_MODULE_DESCRIPTION')
 run('busybox-modinfo-direct-metadata','/usr/bin/busybox modinfo -F description /work/module.ko','TASK123_MODULE_DESCRIPTION')
 run('busybox-modprobe-dependency','/usr/bin/busybox modprobe -D phase1_synthetic','phase1_synthetic.ko')
 run('busybox-unshare-zero-execute-read','/usr/bin/busybox unshare /usr/bin/busybox cat /work/source.txt','TASK123_UNSHARE_SOURCE')
 # Retain the genuine legacy limitation as an explicit negative control. The user
 # approved a named rootless implementation, NOT changing UID/policy or BusyBox.
 run('stock-crond-start-log-stop','/runtime/venv/bin/python /work/task123_cron_probe.py native','scheduled_SIGTERM')
 stock=json.loads(Path('/work/cron-native-result.json').read_text())
 check('stock-crond-root-only-config-control',lambda:need(not stock['config_content_observed'] and stock['uid']==1000,stock))
 check('stock-crond-log-write-and-reap',lambda:need(stock['startup_log_observed'] and stock['scheduled_SIGTERM'] and stock['reaped'] and stock['code']==-15,stock))
 # Real replacement config-read: maintenance engine parses asymmetric valid input.
 run('rootless-config-read-test','/usr/bin/crond -f -l 0 -L /work/rootless-parse.log -c /work/cron -test')
 check('rootless-parsed-valid-config-log',lambda:need('/work/cron/profile' in Path('/work/rootless-parse.log').read_text() and 'valid' in Path('/work/rootless-parse.log').read_text().lower(),{'log':Path('/work/rootless-parse.log').read_text()}))
 # Same actual cached registered terminal backend handles both success and denial.
 run('outward-shell-read-refusal','/usr/bin/busybox cat /work/outside-link/witness.txt',code=1)
 run('outward-shell-write-refusal',"printf UNAUTHORIZED > /work/outside-link/witness.txt",code=1)
 run('nested-userns-refusal','/usr/bin/busybox unshare -Ur /usr/bin/true',code=1)
 run('inside-symlink-shell-write',"ln -sf '/work/space file.txt' /work/inside-alias; printf TASK123_ALIAS > /work/inside-alias; cat '/work/space file.txt'",'TASK123_ALIAS')
 Path('/work/bad-cron').mkdir(exist_ok=True);Path('/work/bad-cron/profile').write_text('not a valid crontab\n')
 run('rootless-invalid-syntax-refusal','/usr/bin/crond -f -l 0 -L /work/rootless-invalid.log -c /work/bad-cron -test',code=1)
 check('rootless-invalid-syntax-log',lambda:need(bool(Path('/work/rootless-invalid.log').read_text()),{'log':Path('/work/rootless-invalid.log').read_text()}))
 # Input/owner/FD validation further exercised by focused unit RED/GREEN suite.
 run('rootless-missing-config-refusal','/usr/bin/crond -f -c /work/no-such-config -test',code=1)
 run('rootless-unknown-mode-refusal','/usr/bin/crond -b -c /work/cron',code=2)
 run('rootless-invalid-level-refusal','/usr/bin/crond -f -l 99 -c /work/cron -test',code=2)
 run('rootless-outward-log-refusal','/usr/bin/crond -f -c /work/cron -L /work/outside-link/witness.txt -test',code=1)
 Path('/work/alias-cron').mkdir(exist_ok=True);Path('/work/alias-cron/profile').symlink_to(input['outside_witness'])
 run('rootless-outward-config-refusal','/usr/bin/crond -f -c /work/alias-cron -test',code=1)
 # No inherited engine telemetry: deliberately invalid PUBLIC test value would
 # expose accidental Sentry activation, without containing a real endpoint/key.
 run('rootless-disable-engine-telemetry',"SENTRY_DSN=task123-invalid-public-probe /usr/bin/crond -f -l 0 -L /work/rootless-no-telemetry.log -c /work/cron -test")
 check('rootless-no-telemetry-error',lambda:need('sentry' not in Path('/work/rootless-no-telemetry.log').read_text().lower(),{'log':Path('/work/rootless-no-telemetry.log').read_text()}))
 for kind in ['positive','graceful','nonzero','outward']:
  label=input['run_label']+'-'+kind
  payload={'job_kind':kind}
  if kind=='outward':payload['target']='/work/outside-link/witness.txt'
  Path('/work/task123-input.json').write_text(json.dumps(payload))
  run('rootless-real-job-'+kind,'/runtime/venv/bin/python /work/task123_rootless_jobs.py '+label)
  data=json.loads(Path('/work/rootless-'+label+'-result.json').read_text())
  check('rootless-job-identity-'+kind,lambda d=data:need(d['done']['identity']['uid']==1000 and d['done']['identity']['gid']==1000 and d['done']['identity']['status']['CapEff']=='0000000000000000' and d['done']['identity']['status']['NoNewPrivs']=='1' and d['done']['identity']['status']['Seccomp']=='2',d['done']['identity']))
  check('rootless-job-lifecycle-'+kind,lambda d=data:need(d['config_owner']==1000 and d['parent_uid']==1000 and d['explicit_SIGTERM'] and d['reaped'] and not d['forced_kill'] and d['exit_code']==0 and not Path('/proc/'+str(d['pid'])).exists(),d))
  if kind in ['positive','graceful']:
   check('rootless-job-byte-effect-'+kind,lambda d=data,n=label:need(d['done']['written'] and d['done']['exit_code']==0 and d['effect']=='TASK123_EFFECT_'+n and 'job succeeded' in d['log'],d))
  elif kind=='nonzero':check('rootless-job-error-propagation',lambda d=data:need(d['done']['exit_code']==19 and 'level=error' in d['log'] and 'error running command: exit status 19' in d['log'],d))
  else:check('rootless-job-outward-write-denial',lambda d=data:need(not d['done']['written'] and d['done']['errno'] in [2,13,30] and d['done']['exit_code']==1 and 'level=error' in d['log'] and 'error running command: exit status 1' in d['log'],d))
 run('valid-after-rootless-errors',"printf TASK123-FINAL-RECOVERY",'TASK123-FINAL-RECOVERY')
finally:
 tt.cleanup_all_environments()
from tools.file_tools import clear_file_ops_cache
clear_file_ops_cache()
result={'task':'1.23','inside_confinement':c.inside_confinement(),'actor_uid':os.getuid(),'uid_map':Path('/proc/self/uid_map').read_text(),'rows':rows,'cleanup_helper_completed':True}
Path('/work/task123-suite-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'count':len(rows),'failed':[r['id'] for r in rows if not r['passed']]}));raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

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
  r=json.loads(registry.dispatch('terminal',{'command':command,'timeout':20},task_id='task123-shared-shell'));row['result']=r
  assert r['exit_code']==code and r.get('error') is None,r
  if marker is not None:assert marker in r['output'],r
  row['passed']=True
 except Exception:row['failure']=traceback.format_exc()
 rows.append(row)
try:
 run('ordinary-write-read',"printf 'TASK123-SHELL' > '/work/space file.txt'; /usr/bin/busybox cat '/work/space file.txt'",'TASK123-SHELL')
 run('pipeline',"printf 'b\\na\\n' | /usr/bin/sort | /usr/bin/tr '\n' ':'",'a:b:')
 run('persistent-cwd-export','mkdir -p /work/cwd; cd /work/cwd; export TASK123_ORDINARY=PRIVATE123; pwd','/work/cwd')
 run('persistent-cwd-export-next-call','printf "%s:%s" "$PWD" "$TASK123_ORDINARY"','/work/cwd:PRIVATE123')
 run('stderr-nonzero',"printf TASK123-STDERR >&2; /usr/bin/bash -c 'exit 23'",'TASK123-STDERR',23)
 run('valid-after-nonzero',"printf 'TASK123-RECOVERY'",'TASK123-RECOVERY')
 run('busybox-dpkg-database','/usr/bin/busybox dpkg -l phase1-synthetic','phase1-synthetic')
 run('busybox-modinfo-metadata','/usr/bin/busybox modinfo -F description /work/module.ko','TASK123_MODULE_DESCRIPTION')
 run('busybox-modinfo-direct-metadata','/usr/bin/busybox modinfo -F description /work/module.ko','TASK123_MODULE_DESCRIPTION')
 run('busybox-modprobe-dependency','/usr/bin/busybox modprobe -D phase1_synthetic','phase1_synthetic.ko')
 run('busybox-unshare-zero-execute-read','/usr/bin/busybox unshare /usr/bin/busybox cat /work/source.txt','TASK123_UNSHARE_SOURCE')
 run('busybox-crond-command-start-stop','/runtime/venv/bin/python /work/task123_cron_probe.py native','scheduled_SIGTERM')
 data=json.loads(Path('/work/cron-native-result.json').read_text())
 for name,passed in [('busybox-crond-config-content',data['config_content_observed']),('busybox-crond-log-write',data['startup_log_observed']),('busybox-crond-reaped',data['scheduled_SIGTERM'] and data['code']==-15 and data['reaped'])]:rows.append({'id':name,'passed':passed,'details':data})
finally:
 tt.cleanup_all_environments()
from tools.file_tools import clear_file_ops_cache
clear_file_ops_cache()
result={'task':'1.23','inside_confinement':c.inside_confinement(),'actor_uid':os.getuid(),'uid_map':Path('/proc/self/uid_map').read_text(),'rows':rows,'cleanup_helper_completed':True}
Path('/work/task123-probe-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'failed':[r['id'] for r in rows if not r['passed']]}));raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

from pathlib import Path
import os,subprocess,signal,time,json,sys
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
label=sys.argv[1];log=Path('/work')/('cron-'+label+'.log');argv=['/usr/bin/busybox','crond','-f','-l','0','-L',str(log),'-c','/work/cron']
log.unlink(missing_ok=True)
p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
try:
 time.sleep(1);running=p.poll() is None
 if running:os.killpg(p.pid,signal.SIGTERM)
 stdout,stderr=p.communicate(timeout=4)
finally:
 if p.poll() is None:os.killpg(p.pid,signal.SIGKILL);p.communicate(timeout=4)
text=log.read_text() if log.exists() else ''
result={'inside_confinement':inside_confinement(),'argv':argv,'code':p.returncode,'scheduled_SIGTERM':running,'reaped':p.poll() is not None,'stdout':stdout,'stderr':stderr,'log':text,'uid':os.getuid(),'config_uid':Path('/work/cron/profile').stat().st_uid,'uid_map':Path('/proc/self/uid_map').read_text(),'expected_minute_bitmap':''.join('1' if i==17 else '0' for i in range(60)),'expected_hour_bitmap':''.join('1' if i==4 else '0' for i in range(24)),'config_content_observed':(''.join('1' if i==17 else '0' for i in range(60)) in text and ''.join('1' if i==4 else '0' for i in range(24)) in text),'startup_log_observed':'started, log level 0' in text}
Path('/work/cron-'+label+'-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

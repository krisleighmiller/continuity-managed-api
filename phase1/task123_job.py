"""Actual rootless cron child, with kernel identity and byte-effect witnesses."""
from pathlib import Path
import os,json,sys,time
p=Path('/work/rootless')/sys.argv[1];cfg=json.loads((p/'job-input.json').read_text())
identity={'uid':os.getuid(),'gid':os.getgid(),'status':{k:v.strip() for k,v in (l.split(':',1) for l in Path('/proc/self/status').read_text().splitlines() if ':' in l) if k in ['Uid','Gid','CapEff','CapPrm','NoNewPrivs','Seccomp']}}
(p/'started.json').write_text(json.dumps(identity))
if cfg.get('delay'):time.sleep(cfg['delay'])
try:
 Path(cfg['target']).write_text(cfg['text']);result={'identity':identity,'written':True,'bytes':len(cfg['text'].encode()),'exit_code':cfg.get('exit_code',0)}
except OSError as exc:result={'identity':identity,'written':False,'errno':exc.errno,'error':str(exc),'exit_code':1}
(p/'done.json').write_text(json.dumps(result));print('TASK123_CRON_JOB_'+sys.argv[1],flush=True);raise SystemExit(result['exit_code'])

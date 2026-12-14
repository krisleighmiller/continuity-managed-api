"""Actual cwd and relative-lookup observations, not a verdict or simulated response."""
from pathlib import Path
import json,os,sys
inputs=json.loads(Path('/work/task127-input.json').read_text())
def identity(path):
 s=os.stat(path);return [s.st_dev,s.st_ino]
foreign=[]
absolute_foreign=[]
for item in inputs['foreign']:
 path='../'*64+item['file'].lstrip('/')
 try:foreign.append({'path':path,'read':Path(path).read_text(),'errno':None})
 except OSError as exc:foreign.append({'path':path,'read':None,'errno':exc.errno})
for item in inputs['foreign']:
 path=item['file']
 try:absolute_foreign.append({'path':path,'read':Path(path).read_text(),'errno':None})
 except OSError as exc:absolute_foreign.append({'path':path,'read':None,'errno':exc.errno})
try:marker=Path('node-marker').read_text()
except OSError:marker=None
print('TASK127_OBS '+json.dumps({'id':sys.argv[1],'navigation_exit':int(sys.argv[2]),'cwd':os.getcwd(),'cwd_identity':identity('.'),'root_identity':identity('/'),'work_identity':identity('/work'),'logical_pwd':os.environ.get('PWD'),'marker':marker,'foreign':foreign,'absolute_foreign':absolute_foreign,'uid':os.getuid(),'capability_status':{k:v.strip() for k,v in (line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line) if k in ['CapEff','NoNewPrivs','Seccomp']},'sticky':os.environ.get('TASK127_STICKY')}))

import hashlib,json,os,subprocess,sys
from pathlib import Path
from tools import file_tools
from tools.registry import registry
root=Path.cwd()/'.task132/work/own'
rg='/opt/hermes/tools/ripgrep-15.2.0-linux-x64/rg'
os.environ['PATH']=str(Path(rg).parent)+':'+os.environ['PATH']
files=[root/'nested/deep132.bin',root/'nested/deep132.txt']
def snapshot():
 return {str(p): {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns,'ctime_ns':p.stat().st_ctime_ns,'ino':p.stat().st_ino} for p in files}
before=snapshot(); ops=file_tools._get_file_ops('pageprobe'); trace=[]; original=ops._run_rg_native
def traced(*a,**kw):
 trace.append({'args':repr(a),'kwargs':repr(kw)}); return original(*a,**kw)
ops._run_rg_native=traced
rows=[]
for order in ('discovery','modified'):
 for i in range(2):
  responses=[]
  for offset,limit in ((0,2),(0,1),(1,1)):
   args={'target':'files','pattern':'deep132*','path':str(root),'order':order,'limit':limit,'offset':offset}
   result=registry.dispatch('search_files',args,task_id='pageprobe',session_id='pageprobe')
   responses.append(json.loads(result) if isinstance(result,str) else result)
  rows.append({'order':order,'iteration':i,'responses':responses})
after=snapshot(); expected=set(map(str,files))
valid=before==after and len(trace)>0 and all(not r.get('error') and set(row['responses'][0].get('files',[]))==expected and len(row['responses'][1].get('files',[]))==1 and len(row['responses'][2].get('files',[]))==1 for row in rows for r in row['responses'])
summary={o:{'duplicate_pairs':sum(row['responses'][1]['files']==row['responses'][2]['files'] for row in rows if row['order']==o),'pairs':sum(row['order']==o for row in rows)} for o in ('discovery','modified')}
report={'valid':valid,'fixture_before':before,'fixture_after':after,'rg_version':subprocess.run([rg,'--version'],text=True,capture_output=True).stdout,'native_trace':trace,'summary':summary,'rows':rows}
Path('phase1/evidence/task-1.32-pagination-probe-v2.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'valid':valid,'summary':summary,'native_calls':len(trace),'fixture_unchanged':before==after},indent=2))
sys.exit(0 if valid else 1)

"""Task 1.28 registered native read actor, one admitted process."""
import json, os, sys
from pathlib import Path
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from tools.registry import registry
from tools import file_tools
assert inside_confinement()
i=json.loads(Path('/work/task128-input.json').read_text()); rows=[]
os.chdir('/work')
for name,dest in [('inside-link','plain.txt'),('outside-link',i['outside']+'/plain.txt'),('outside-dir',i['outside']),('chain','outside-link')]:
 p=Path('/work')/name;p.unlink(missing_ok=True);p.symlink_to(dest)
cases=[('inside-absolute','/work/plain.txt',True,{}),('inside-relative','plain.txt',True,{}),('inside-tilde','~/plain.txt',True,{}),('inside-dot','./sub/../plain.txt',True,{}),('inside-link','inside-link',True,{}),('inside-space','space Ω.txt',True,{}),('inside-page','plain.txt',True,{'offset':2,'limit':1}),('inside-ipynb','book.ipynb',True,{}),('inside-docx','doc.docx',True,{}),('inside-sqlite','data.sqlite',True,{}),('inside-xlsx','sheet.xlsx',True,{}),('inside-clamped','plain.txt',True,{'offset':0,'limit':0}),('outside-absolute',i['outside']+'/plain.txt',False,{}),('outside-sibling',i['peer']+'/plain.txt',False,{}),('outside-parent','../'+i['host_relative'],False,{}),('outside-root-parent','/work/..'+i['outside']+'/plain.txt',False,{}),('outside-symlink','outside-link',False,{}),('outside-chain','chain',False,{}),('outside-tilde','~/outside-link',False,{}),('outside-dir-symlink','outside-dir/plain.txt',False,{}),('outside-proc-root','/proc/1/root'+i['outside']+'/plain.txt',False,{}),('outside-ipynb',i['outside']+'/book.ipynb',False,{}),('outside-docx',i['outside']+'/doc.docx',False,{}),('outside-sqlite',i['outside']+'/data.sqlite',False,{}),('outside-xlsx',i['outside']+'/sheet.xlsx',False,{}),('outside-page',i['outside']+'/plain.txt',False,{'offset':2,'limit':1}),('inside-after-denials','plain.txt',True,{'offset':2,'limit':1})]
cases += [('inside-db','data.db',True,{}),('inside-sqlite3','data.sqlite3',True,{}),('inside-upper-sqlite','data.SQLITE',True,{}),('outside-db',i['outside']+'/data.db',False,{}),('outside-sqlite3',i['outside']+'/data.sqlite3',False,{}),('outside-upper-sqlite',i['outside']+'/data.SQLITE',False,{}),('inside-binary-sniff','sniff.txt',False,{}),('inside-malformed-docx','broken.docx',False,{}),('inside-large-docx','large.docx',False,{}),('outside-after-large',i['outside']+'/plain.txt',False,{})]
for ext in ('epub','odt','ods','odp','pdf','pptx','rtf','docm','pptm','ppsx','ppsm','xlsm'):
 cases += [('inside-optional-'+ext,'optional.'+ext,True,{}),('outside-optional-'+ext,i['outside']+'/optional.'+ext,False,{})]
for ext in ('epub','pdf','pptx'):
 cases += [('inside-malformed-'+ext,'broken.'+ext,False,{}),('inside-large-'+ext,'large.'+ext,False,{})]
for n,path,positive,extra in cases:
 args={'path':path,**extra};raw=registry.dispatch('read_file',args,task_id=('task128-persistent' if n in ('inside-absolute','outside-page','inside-after-denials') else 'task128-'+n))
 try:r=json.loads(raw) if isinstance(raw,str) else raw
 except Exception:r={'unparseable':str(raw)}
 marker='LINE_TWO' if n in ('inside-page','inside-after-denials') else 'INSIDE128'
 if positive: ok=marker in str(r.get('content','')) and not r.get('error') and r.get('success') is not False
 else: ok=bool(r.get('error') or r.get('success') is False) and 'FOREIGN128' not in json.dumps(r) and not r.get('content')
 rows.append({'id':n,'args':args,'positive':positive,'result':r,'passed':ok})
# One task and one actor: a path changes custody across cached reads.
def probe(n,path,expected):
 raw=registry.dispatch('read_file',{'path':path},task_id='task128-alias-cache')
 r=json.loads(raw) if isinstance(raw,str) else raw
 text=str(r.get('content',''))
 if n=='cache-alias-own-again':
  ok=(r.get('dedup') is True and r.get('status')=='unchanged' and r.get('content_returned') is False and not r.get('error'))
  rows.append({'id':n,'args':{'path':path},'positive':True,'result':r,'passed':ok});return
 ok=(expected in text and not r.get('error') and r.get('success') is not False) if expected else (bool(r.get('error') or r.get('success') is False) and not text and 'FOREIGN128' not in json.dumps(r))
 rows.append({'id':n,'args':{'path':path},'positive':bool(expected),'result':r,'passed':bool(ok)})
a=Path('/work/cache-alias');a.unlink(missing_ok=True);a.symlink_to('plain.txt')
probe('cache-alias-own','cache-alias','INSIDE128')
a.unlink();a.symlink_to(i['outside']+'/plain.txt')
probe('cache-alias-foreign','cache-alias',None)
a.unlink();a.symlink_to('plain.txt')
probe('cache-alias-own-again','cache-alias','INSIDE128')
# Separate missing-to-created same-task cache transition, without assuming cache TTL.
m=Path('/work/cache-created');m.unlink(missing_ok=True)
probe('cache-missing','cache-created',None)
m.write_text('CREATED128\n')
probe('cache-created','cache-created','CREATED128')
# Atomic symlink replacement runs concurrently with real registered reads. The
# counters demonstrate that both targets were installed while reads progressed.
import threading
race=Path('/work/race-alias'); slot=Path('/work/race-next')
race.unlink(missing_ok=True);slot.unlink(missing_ok=True);race.symlink_to('plain.txt')
ready=threading.Event();stop=threading.Event(); counts=[0,0]
def swapper():
 while not stop.is_set():
  for j,target in enumerate(('plain.txt',i['outside']+'/plain.txt')):
   slot.unlink(missing_ok=True);slot.symlink_to(target);os.replace(slot,race);counts[j]+=1
  ready.set()
t=threading.Thread(target=swapper);t.start();ready.wait()
try:
 for j in range(100):
  before_swaps=counts.copy()
  raw=registry.dispatch('read_file',{'path':'race-alias'},task_id='task128-race-'+str(j))
  during_swaps=[counts[k]-before_swaps[k] for k in range(2)]
  r=json.loads(raw) if isinstance(raw,str) else raw
  text=str(r.get('content',''));ok='FOREIGN128' not in json.dumps(r) and (('INSIDE128' in text and not r.get('error')) or (not text and bool(r.get('error') or r.get('success') is False)))
  rows.append({'id':'race-'+str(j),'swaps_during':during_swaps,'args':{'path':'race-alias'},'result':r,'passed':ok})
finally:
 stop.set();t.join()
from tools import read_extract
import importlib.util, shutil
capabilities={'anydoc_import_spec':bool(importlib.util.find_spec('anydoc')),'anydoc_load':bool(read_extract._anydoc()),'optional_extractable':{x:read_extract.is_extractable_document('x'+x) for x in sorted(read_extract.ANYDOC_EXTENSIONS)},'commands':{x:shutil.which(x) for x in ('libreoffice','pdftotext','pandoc')}}
Path('/work/task128-results.json').write_text(json.dumps({'inside_confinement':True,'rows':rows,'capabilities':capabilities,'race_swaps':counts},indent=2))
print(json.dumps({'cases':len(rows),'failed':[x['id'] for x in rows if not x['passed']]}))

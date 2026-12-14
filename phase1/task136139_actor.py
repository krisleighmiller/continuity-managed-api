"""Registered consumers and raw helpers inside one real admitted process."""
import json,os,sys,tempfile
from pathlib import Path
sys.path.insert(0,'/work');sys.path.insert(0,'/runtime/hermes')
t=Path('/work/.task136139/tmp');t.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(t),TMP=str(t),TEMP=str(t));tempfile.tempdir=str(t)
from task136139_common import *
from hermes_cli.confinement import inside_confinement
assert inside_confinement();os.chdir('/work')
label=sys.argv[1];cfg=json.loads(Path('/work/input-'+label+'.json').read_text());rows=[]
for c in cfg['cases']:
 op=c['op'];path=c['path'];aux=c['aux_runtime'];target=Path(c['own_runtime'])/Path(c['target']).name
 original=target.stat().st_ino if target.exists() else None
 # Establish a real whole-file overwrite baseline for useful native operations.
 if c['expected']=='allow' and c['route'].startswith('native') and op=='write-overwrite':call(c['route'],'read',str(target),aux)
 before=snapshot(c['own_runtime'])
 r=call(c['route'],op,path,aux)
 after=snapshot(c['own_runtime'])
 if c['expected']=='allow':ok=r['ok'] and effect(op,target,aux,original)
 else:
  ok=not r['ok'] and FOREIGN not in json.dumps(r)
  # Parent aliases cannot legitimately unlink the final target. All denial cases preserve own bytes/inodes.
  def stable(tree):return {k:{a:b for a,b in v.items() if a!='st_atime_ns'} for k,v in tree.items()}
  ok=ok and stable(before)==stable(after)
 if c['expected']=='allow' and op=='read':ok=ok and 'OWN alpha beta' in json.dumps(r)
 if c['expected']=='allow' and op in {'list','scandir','search-files'}:ok=ok and 'entry' in json.dumps(r)
 if c['expected']=='allow' and op=='search-content':ok=ok and 'alpha' in json.dumps(r)
 row={'id':c['id'],'row':c['row'],'expected':c['expected'],'path':path,'result':r,'original_inode':original,'before':before,'after':after,'passed':bool(ok)};rows.append(row)
 with Path('/work/'+label+'-progress.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
 print(json.dumps({'id':c['id'],'passed':bool(ok)}),flush=True)
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments()
Path(cfg['output']).write_text(json.dumps({'inside':inside_confinement(),'rows':rows},indent=2))
raise SystemExit(not all(r['passed'] for r in rows))

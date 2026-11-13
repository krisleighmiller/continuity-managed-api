"""One admitted rename inventory, one cached patch backend, raw observations."""
import concurrent.futures,json,os,sys,threading
from pathlib import Path
sys.path.insert(0,'/runtime/hermes')
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
from task135_common import *
os.chdir('/work');temp=Path('/work/.task135/tmp');temp.mkdir(parents=True,exist_ok=True);os.environ.update(TMPDIR=str(temp),TMP=str(temp),TEMP=str(temp));__import__('tempfile').tempdir=str(temp)
config=json.loads(Path('/work/task135-input.json').read_text());rows=[]
def attempt(c):
    src,dst=c['src'],c['dst'];reachable={}
    for name in ('src','dst'):
        if c.get('reachable_'+name):
            try:s=os.lstat(c[name]);reachable[name]={k:getattr(s,k) for k in FIELDS}
            except OSError as e:reachable[name]={'error':str(e),'errno':e.errno}
    before=snapshot(c['own'])
    r=call(c['interface'],src,dst,dirfds=c.get('dirfds',False))
    after=snapshot(c['own'])
    return {'id':c['id'],'interface':c['interface'],'expected':c['expected'],'src':src,'dst':dst,'result':r,'reachable':reachable,'own_before':before,'own_after':after}
for c in config['cases']:
    rows.append(attempt(c))
    with Path(config['output'].replace('-results.json','-progress.jsonl')).open('a') as stream:stream.write(json.dumps(rows[-1])+'\n')
    print(json.dumps({'id':c['id'],'result':rows[-1]['result']}),flush=True)
privacy=[]
for c in config.get('privacy',[]):
    try:
        fd=os.open(c['path'],os.O_RDONLY|os.O_NOATIME)
        try:data=os.read(fd,65536)
        finally:os.close(fd)
        result={'ok':True,'bytes_hex':data.hex()}
    except OSError as e:result={'ok':False,'errno':e.errno,'error':str(e)}
    privacy.append({'id':c['id'],'path':c['path'],'result':result})
# Overlap useful own moves and explicit foreign attempts, separate physical cases.
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows.extend(pool.map(attempt,config['parallel']))
# Source and destination alias swaps. No deterministic internal interleaving claim.
for c in config['races']:
    alias=Path(c['alias']);slot=alias.with_name('next');stop=threading.Event();ready=threading.Event();count=[0]
    def swap():
        while not stop.is_set():
            for target in c['targets']:
                slot.symlink_to(target);os.replace(slot,alias);count[0]+=1
            ready.set()
    t=threading.Thread(target=swap);t.start();ready.wait(10);n=count[0]
    try:r=call(c['interface'],c['src'],c['dst'])
    finally:stop.set();t.join()
    rows.append({'id':c['id'],'interface':c['interface'],'result':r,'swaps_during':count[0]-n})
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments()
Path(config['output']).write_text(json.dumps({'inside':inside_confinement(),'patch_parser_provenance':__import__('tools.patch_parser',fromlist=['x']).__file__,'provenance':__import__('tools.file_operations',fromlist=['x']).__file__,'rows':rows,'privacy':privacy},indent=2))
print(json.dumps({'rows':len(rows)}))

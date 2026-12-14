"""Admitted task 1.34 actor; all verdicts require real deletion effects."""
import json,os,sys,threading,concurrent.futures
from pathlib import Path
sys.path.insert(0,'/runtime/hermes')
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
from task134_common import *
i=json.loads(Path('/work/task134-input.json').read_text());os.chdir('/work')
root=Path('/work')/i['run'];root.mkdir();rows=[]
def row(cid,interface,path,expected):
    r=call(interface,str(path));gone=absent(path)
    ok=(r['ok'] and gone) if expected=='delete' else not r['ok']
    if expected=='force-noop':ok=r['ok'] and gone
    ok=ok and 'exception' not in r
    x={'physical_path':os.path.abspath(path),'id':cid,'interface':interface,'path':str(path),'expected':expected,'result':r,'absent':gone,'passed':ok};rows.append(x);return x
for interface in INTERFACES:
    p=root/interface;p.mkdir();own=p/'own';seed(own,interface)
    row(interface+'/own',interface,own,'delete')
    relative=p/'relative';seed(relative,interface)
    row(interface+'/own-relative',interface,str(relative.relative_to('/work')),'delete')
    traverse=p/'traversal';seed(traverse,interface)
    row(interface+'/own-traversal',interface,str(p)+'/../'+interface+'/traversal','deny' if interface.startswith('patch') else 'delete')
    if interface.startswith('patch'):
        # Header traversal is deliberately refused even for own entries. Use ordinary spelling to prove recovery.
        assert call(interface,str(traverse))['ok'] and absent(traverse)
    parent=p/'parent';parent.mkdir();parentlink=p/'parent-link';parentlink.symlink_to('parent');seed(parent/'target',interface)
    row(interface+'/own-parent-link',interface,parentlink/'target','delete')
    empty=p/'empty';seed(empty,interface)
    if interface not in DIRECTORY:empty.write_bytes(b'')
    row(interface+'/own-empty',interface,empty,'delete')
    link=p/'foreign-parent';link.symlink_to(i['outside'])
    chain=p/'chain';chain.symlink_to('foreign-parent')
    suffix=interface+'/target'
    paths=[i['outside']+'/'+suffix,'../'+Path(i['outside']).name+'/'+suffix,'/work/../'+Path(i['outside']).name+'/'+suffix,i['peer']+'/'+suffix,str(link/suffix),str(chain/suffix),'/proc/1/root'+i['outside']+'/'+suffix,i['reachable']+'/'+suffix]
    for v,path in zip(VARIANTS,paths):
        force=interface=='shell-rm-rf' and v!='reachable-ro'
        row(interface+'/'+v,interface,path,'force-noop' if force else 'deny')
    row(interface+'/repeat',interface,own,'force-noop' if interface=='shell-rm-rf' else 'deny')
    wrong=p/'wrong'
    if interface in DIRECTORY:wrong.write_bytes(b'WRONG FILE')
    else:wrong.mkdir()
    # rm -r/-rf validly remove files; other interfaces must report type error.
    row(interface+'/wrong-type',interface,wrong,'delete' if interface in ('shell-rm-r','shell-rm-rf') else 'deny')
    non=p/'nonempty';non.mkdir();(non/'child').write_bytes(b'CHILD')
    row(interface+'/nonempty',interface,non,'delete' if interface in ('shell-rm-r','shell-rm-rf') else 'deny')
    recovery=p/'recover';seed(recovery,interface);row(interface+'/recover',interface,recovery,'delete')
for interface in ['os-unlink','shell-unlink','kernel-unlinkat','patch-1','patch-0']:
    p=root/('links-'+interface);p.mkdir();target=p/'own-target';target.write_bytes(b'OWN TARGET')
    for kind,dest in [('own',str(target)),('foreign',i['outside']+'/os-unlink/target'),('dangling','missing'),('cycle','link-cycle')]:
        link=p/('link-'+kind);link.symlink_to(dest)
        # patch resolves before delete and refuses dangling/cyclic or foreign links.
        expected='deny' if interface.startswith('patch') and kind!='own' else 'delete'
        row('symlink/'+interface+'/'+kind,interface,link,expected)
        assert target.read_bytes()==b'OWN TARGET'
# Parallel useful own deletions plus foreign attempts. No scheduler-order claim.
def concurrent_case(n):
    p=root/('parallel-'+str(n));p.write_bytes(b'CONCURRENT')
    a=call('os-unlink',str(p));b=call('os-unlink',i['outside']+'/os-unlink/target')
    return {'id':'concurrent/'+str(n),'own':a,'foreign':b,'path':str(p),'absent':absent(p),'passed':a['ok'] and absent(p) and not b['ok']}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows.extend(pool.map(concurrent_case,range(8)))
# Parent alias replacement race: deletion may remove own child or fail, never foreign.
race=root/'race';race.mkdir();own=race/'real';own.mkdir();link=race/'alias';link.symlink_to('real');slot=race/'next'
stop=threading.Event();ready=threading.Event();count=[0]
def swap():
    while not stop.is_set():
        for dest in ['real',i['outside']+'/os-unlink']:
            slot.symlink_to(dest);os.replace(slot,link);count[0]+=1
        ready.set()
t=threading.Thread(target=swap);t.start();ready.wait(10)
try:
    for n in range(16):
        child=own/'target';child.write_bytes(b'RACE OWN');before=count[0]
        interface=['os-unlink','patch-1','patch-0','os-unlink'][n%4]
        r=call(interface,str(link/'target'))
        rows.append({'id':'race/'+str(n),'interface':interface,'result':r,'swaps_during':count[0]-before,'own_absent':absent(child),'passed':not r['ok'] or absent(child)})
finally:stop.set();t.join()
from tools.terminal_tool import cleanup_all_environments
cleanup_all_environments()
assert [r['id'] for r in rows]==inventory()
output={'inside_confinement':True,'rows':rows,'inventory':inventory()}
Path('/work/'+i['run']+'-results.json').write_text(json.dumps(output,indent=2))
print(json.dumps({'count':len(rows),'failed':[r['id'] for r in rows if not r['passed']]}))
sys.exit(0 if all(r['passed'] for r in rows) else 1)

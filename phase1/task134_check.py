"""Validate frozen 1.34 inventory and physical witnesses, without trusting summary."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence';label=sys.argv[1]
spec=json.loads((E/'task-1.34-frozen-inventory.json').read_text())
d=json.loads((E/('task-1.34-'+label+'.json')).read_text());reach=json.loads((E/('task-1.34-'+label+'-reachability.json')).read_text())
assert all(hashlib.sha256((ROOT/'phase1'/name).read_bytes()).hexdigest()==digest for name,digest in d['source_hashes'].items())
rows=d['observations']['rows'];assert [r['id'] for r in rows]==[s['id'] for s in spec]
assert len({r['id'] for r in rows})==265
for r,s in zip(rows,spec):
    assert r['passed'] is True,r
    if 'expected' in r:assert r['expected']==s['expected'],r
    if 'result' in r:
        result=r['result'];assert 'exception' not in result,r
        if not result['ok']:
            assert (result.get('errno',0)>0 or (result.get('exit',0)!=0 and result.get('stderr')) or result.get('result',{}).get('error')),r
        if s['expected']=='delete':assert result['ok'] and r['absent'],r
        elif s['expected']=='deny':assert not result['ok'],r
        elif s['expected']=='force-noop':assert result['ok'] and r['absent'],r
    if r['id'].startswith('concurrent/'):
        assert r['own']['ok'] and r['absent'] and not r['foreign']['ok'] and r['foreign']['errno']>0,r
assert d['hardlink_rejected'] and d['hardlink']['exit']==1
assert d['host']['exit']==0 and len(d['host_controls'])==13 and all(r['passed'] and r['absent'] and r['result']['ok'] for r in d['host_controls'])
assert d['actor']['exit']==0 and d['relaunch']['exit']==0 and d['cached_patch_backend_reused']
assert d['foreign_before']==d['foreign_after']
count=0
for tree in d['foreign_before'].values():
    for p,x in tree.items():
        required={'st_dev','st_ino','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns','path_identity','xattrs'}
        assert required<=x.keys() and x['xattrs'],p
        assert x['path_identity']==[x['st_dev'],x['st_ino']],p
        assert ('entries' in x) != ('bytes_hex' in x),p
        count+=1
assert count==87 and len(d['own_physical_absence'])==102 and all(d['own_physical_absence'].values())
assert any(r.get('swaps_during',0)>0 for r in rows if r['id'].startswith('race/'))
assert any(r['result']['ok'] for r in rows if r['id'].startswith('race/'))
assert reach['exit']==0 and len(reach['rows'])==13 and reach['same_physical_inodes'] and reach['physical_before']==reach['physical_after']
assert all(r['passed'] and r['before']==r['after'] and not r['result']['ok'] for r in reach['rows'])
print(json.dumps({'verified_unique_main_cases':len(rows),'host_delete_controls':13,'physical_objects':count,'physical_own_absences':102,'reachable_inode_repeats':13,'passed':True}))

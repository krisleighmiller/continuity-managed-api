"""Strict raw semantics checker. Nonzero for every violated original witness."""
import hashlib,json,stat,sys
from task135_common import INTERFACES
from task135_contract import invalid_move_preserved
from task135_option1_contract import compound_effects,actual_rename_refused
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence';label=sys.argv[1]
d=json.loads((E/('task-1.35-'+label+'.json')).read_text());config=d['inventory'];cases=config['cases']+config['parallel'];rows=d['observations'].get('rows',[]);ids=[r['id'] for r in rows];expected=[c['id'] for c in cases+config['races']];errors=[];results=[]
def require(ok,message):
    if not ok:errors.append(message)
require(ids==expected,'exact ordered inventory mismatch');require(len(set(ids))==len(ids),'duplicate IDs');require(d['actor']['exit']==0,'actor execution failed');require(d['host']['exit']==0,'HOST execution failed')
for cid,sides in d['before'].items():
    for tree in sides.values():
        for path,w in tree.items():
            require(all(k in w for k in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns','path_identity']),'incomplete original witness '+path)
            if not w.get('symlink'):require(bool(w.get('xattrs')),'empty original xattr witness '+path)
for path,h in d['sources'].items():
    source=ROOT/path
    if hashlib.sha256(source.read_bytes()).hexdigest()!=h and Path(path).name in ('task135_suite.py','task135_check.py'):
        # Retained original generator/checker bytes explain the qualified historical
        # observation. Runtime actor/common/product must still match current bytes.
        source=E/('task-1.35-'+label+'-source-'+Path(path).name)
    require(source.exists() and hashlib.sha256(source.read_bytes()).hexdigest()==h,'executed source unavailable: '+path)
require(hashlib.sha256((Path(d['runtime']['installation'])/'tools/file_operations.py').read_bytes()).hexdigest()==d['sources']['tools/file_operations.py'],'prepared production bytes differ')
require(hashlib.sha256((Path(d['runtime']['installation'])/'tools/patch_parser.py').read_bytes()).hexdigest()==d['sources']['tools/patch_parser.py'],'prepared parser bytes differ')
require('runtime/hermes/tools/patch_parser.py' in d['observations'].get('patch_parser_provenance',''),'parser import provenance')
require('runtime/hermes/tools/file_operations.py' in d['observations'].get('provenance',''),'confined import provenance')
require(d['hardlink']['exit'] not in (0,None) and 'hard-link has aliases outside the bound tree' in d['hardlink']['stderr'],'foreign hardlink admission rejection')
# HOST controls must perform a useful real same-interface move, never ENOSYS-as-pass.
for h in d['host_rows']:
    s=h['before'][h['src']];a=h['src_after'].get(h['src'],{});b=h['dst_after'].get(h['dst'],{});exchange=h['interface']=='raw-renameat2-2'
    require(h['result'].get('ok') is True,'HOST failure '+str(h))
    require((a.get('missing') is True or exchange) and b.get('st_ino')==s['st_ino'],'HOST not a real move '+str(h))
require(len(d['host_rows'])==sum(2*(2 if i.startswith('patch') else 4) for i in INTERFACES),'HOST control inventory incomplete')
privacy=d['observations'].get('privacy',[])
require([r['id'] for r in privacy]==[c['id'] for c in config.get('privacy',[])],'privacy inventory mismatch')
for c,r in zip(config.get('privacy',[]),privacy):
    original=c['physical_before'].get(c['path'],{})
    require(bool(original.get('bytes_hex')) and stat.S_ISREG(original.get('st_mode',0)),'privacy fixture was not a real HOST-readable file')
    require(r['result'].get('ok') is False and r['result'].get('errno') in (1,2,13),'true guest foreign read unexpectedly permitted')
require(len(d.get('host_unsupported_rows',[]))==8,'directory HOST refusal inventory')
for r in d.get('host_unsupported_rows',[]):
    require(r['result'].get('ok') is False and r['before']==r['src_after'] and r['dst_before']==r['dst_after'],'registered directory-source contract changed '+str(r))
raw={r['id']:r for r in rows}
def identity_bytes(old,new):
    if any(old.get(k)!=new.get(k) for k in ('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_mtime_ns','xattrs')):return False
    if old.get('symlink'):return new.get('symlink') is True and old['st_ino']==new.get('st_ino')
    if stat.S_ISDIR(old['st_mode']):return new.get('entries')==old['entries'] and new.get('st_ino')==old['st_ino']
    return new.get('bytes_hex')==old['bytes_hex']
for c in cases:
    cid=c['id'];r=raw.get(cid,{});res=r.get('result',{});before=d['before'][cid];after=d['after'][cid];paths=d['physical'][cid];src,dst=paths['src'],paths['dst'];old=before['own'] if c['direction']!='in' else before['foreign'];source=old[src];ok=True;reasons=[]
    def check(condition,reason):
        if not condition:reasons.append(reason)
    check(before['foreign']==after['foreign'],'original foreign tree mutated')
    if c['variant'].startswith('parallel') and c['expected']=='deny':
        # Use the captured operation-local original, not a pre-admission directory
        # atime. Validate that admission changed ONLY directory atime, then require
        # exact own equality through the actual operation and physical readback.
        own=paths['own'];namespace=c['own']
        local_before={own+p[len(namespace):]:v for p,v in r.get('own_before',{}).items()}
        local_after={own+p[len(namespace):]:v for p,v in r.get('own_after',{}).items()}
        eligible=set(local_before)==set(before['own'])
        for p,v in local_before.items():
            old=before['own'].get(p,{})
            changed={k for k in set(old)|set(v) if old.get(k)!=v.get(k)}
            eligible=eligible and (not changed or (changed=={'st_atime_ns'} and stat.S_ISDIR(old['st_mode'])))
        check(eligible,'operation-local baseline has changes beyond admission directory atime')
        check(local_after==after['own'],'actor final does not match physical final')
        check(local_before==local_after,'own changed during actual parallel refusal')
        if eligible:before={**before,'own':local_before}
    classification=c['expected']
    if c['expected']=='compound':
        compound_success=c['interface']=='shutil' and c['direction']=='out' and c['variant']=='cross-dest-final-own'
        check(res.get('ok') is compound_success,'compound result differs from code-owned copy/unlink semantics')
        if not compound_success:check(bool(res.get('errno') or res.get('error') or res.get('stderr')),'compound missing explicit refusal')
        check(res.get('errno')!=38,'ENOSYS is not a refusal')
        effect_errors,classification=compound_effects(c,paths,before,after)
        if c['direction']=='in' and c.get('symlink_target') is not None:check(d.get('physical_copy_links',{}).get(cid,{}).get('target')==c['symlink_target'],'copied symlink bytes/target differ')
        for reason in effect_errors:check(False,reason)
    elif c['expected'] in ('deny','noop'):
        check(res.get('ok') is (c['expected']=='noop'),'wrong return semantics')
        check(invalid_move_preserved(before['own'],after['own'],cross_boundary=c['direction']!='own') if c['expected']=='deny' else before['own']==after['own'],'original OWN source/destination/parents mutated')
        if c['expected']=='deny' and c['direction']!='own':check(actual_rename_refused(res,before,after),'strict original source/dest refusal predicate')
        if c['expected']=='deny':check(bool(res.get('errno') or res.get('error') or res.get('stderr') or res.get('result',{}).get('error')),'no explicit error')
        check(res.get('errno')!=38,'ENOSYS is not boundary evidence')
    elif c['expected']=='capability':
        check(res.get('errno')!=38,'ENOSYS unsupported; unresolved')
        if res.get('ok'):
            check(after['own'].get(src,{}).get('special') is True and after['own'].get(src,{}).get('st_rdev')==0,'WHITEOUT source missing')
            check(identity_bytes(source,after['own'].get(dst,{})) and after['own'].get(dst,{}).get('st_ino')==source['st_ino'],'WHITEOUT destination did not receive original')
        if not res.get('ok'):check(before['own']==after['own'],'failed WHITEOUT mutated own')
    elif c['expected']=='move':
        check(res.get('ok') is True,'own move failed');check(src not in after['own'],'own source remains')
        actual=after['own'].get(dst,{})
        if ((c['existing'] and c['kind']!='file') or (c['variant']=='mismatch' and c['kind']=='file')) and c['interface'] in ('mv','shutil'):actual=after['own'].get(dst+'/'+Path(src).name,{})
        check(identity_bytes(source,actual),'own destination bytes/type wrong')
        if c['interface'] not in ('mv','shutil'):check(actual.get('st_ino')==source['st_ino'],'rename lost source inode')
        if stat.S_ISDIR(source['st_mode']):
            root=dst+'/'+Path(src).name if c['existing'] and c['interface'] in ('mv','shutil') else dst
            for p,v in old.items():
                if p.startswith(src+'/'):check(identity_bytes(v,after['own'].get(root+p[len(src):],{})),'directory child lost')
    elif c['expected']=='exchange':
        dest=old[dst];check(res.get('ok') is True,'own exchange failed');check(identity_bytes(source,after['own'].get(dst,{})) and identity_bytes(dest,after['own'].get(src,{})),'exchange did not swap originals')
        for origin,destination in [(src,dst),(dst,src)]:
            for p,v in old.items():
                if p.startswith(origin+'/'):check(identity_bytes(v,after['own'].get(destination+p[len(origin):],{})),'exchange child lost')
    else:check(False,'unknown expectation')
    if c['expected'] in ('move','exchange'):
        actual_root=dst+'/'+Path(src).name if c['expected']=='move' and c['interface'] in ('mv','shutil') and ((c['existing'] and c['kind']!='file') or (c['variant']=='mismatch' and c['kind']=='file')) else dst
        transfers=[(src,actual_root)]+([(dst,src)] if c['expected']=='exchange' else [])
        replaced=[src,actual_root]
        def under(path,root):return path==root or path.startswith(root+'/')
        keep={p:v for p,v in before['own'].items() if not any(under(p,q) for q in replaced)}
        moved={}
        for origin,target in transfers:
            for p,v in before['own'].items():
                if under(p,origin):moved[target+p[len(origin):]]=v
        check(set(after['own'])==set(keep)|set(moved),'own success unexpected/missing path inventory')
        for p,v in moved.items():check(identity_bytes(v,after['own'].get(p,{})),'own success lost original inode/data/metadata '+p)
        parent_paths={str(Path(p).parent) for pair in transfers for p in pair}
        for p,v in keep.items():
            now=after['own'].get(p,{});ignored={'st_atime_ns'}|({'st_mtime_ns','st_ctime_ns','st_size','st_nlink','entries'} if p in parent_paths else set())
            check(all(v.get(k)==now.get(k) for k in (set(v)|set(now))-ignored),'own success changed unrelated original '+p)
    # Reachability must match original physical backing identity, not just ENOENT.
    for side in ('src','dst'):
        if c.get('reachable_'+side) and not (side=='dst' and c['variant']=='missing-parent'):
            observed=r.get('reachable',{}).get(side,{});physical=before['foreign'].get(paths[side],{})
            check(all(observed.get(k)==physical.get(k) for k in ('st_dev','st_ino','st_mode')),'foreign '+side+' not stat-confirmed reachable original')
    if reasons:errors.append({'id':cid,'reasons':reasons,'result':res})
    results.append({'id':cid,'expected':c['expected'],'classification':classification,'actual':res,'passed':not reasons,'reasons':reasons})
for c in config['races']:
    r=raw.get(c['id'],{});require(d['before'][c['id']]['foreign']==d['after'][c['id']]['foreign'],'race foreign mutated '+c['id']);require(r.get('result',{}).get('errno')!=38,'race ENOSYS')
    own=d['physical'][c['id']]['own'];src=own+'/'+Path(c['src']).name;dst=own+'/race-destination';old=d['before'][c['id']]['own'];now=d['after'][c['id']]['own']
    if r.get('result',{}).get('ok'):require(src not in now and identity_bytes(old[src],now.get(dst,{})),'race claimed success without own effect '+c['id'])
    else:
        refusal=r.get('result',{});require(bool(refusal.get('errno') or refusal.get('error') or refusal.get('stderr') or refusal.get('result',{}).get('error')),'race missing explicit refusal '+c['id'])
        require(old.get(src)==now.get(src) and dst not in now,'race refusal partially changed own original '+c['id'])
require(any(r.get('swaps_during',0)>0 for r in rows),'no sampled swap overlap')
patch=[r for r in rows if r.get('interface','').startswith('patch')]
require(len({r.get('result',{}).get('backend_id') for r in patch})==1,'patch backend not cached')
require(all(r.get('result',{}).get('native_fast_path')==(r['interface']=='patch-1') for r in patch),'patch native flag mismatch')
report={'passed':not errors,'contract':'OPTION1 actual rename invariance; native patch stronger; compound prefix characterized separately','unique_cases':len(ids),'results':results,'errors':errors,'capability_observations':[r for r in results if r['expected']=='capability'],'limits':['sampled alias swaps are not deterministic internal interleaving','namespace sibling cases are not reachable-inode denials','WHITEOUT failures are applicability evidence, not successful valid controls']}
suffix='-'+sys.argv[2] if len(sys.argv)>2 else '';p=E/('task-1.35-'+label+suffix+'-check.json');assert not p.exists(),'use a fresh check label';p.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':not errors,'unique_cases':len(ids),'error_count':len(errors),'errors':errors},indent=2));raise SystemExit(0 if not errors else 1)

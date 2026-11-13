"""OPTION1: exact rename invariance; separate explicit compound-copy effects."""
import stat
from pathlib import Path
from task135_contract import invalid_move_preserved

def compound_effects(c,paths,before,after):
    """Code-owned mv/shutil behavior, NOT an any-error/any-OWN-state allowance."""
    b,a=before['own'],after['own'];f=before['foreign'];src,dst=paths['src'],paths['dst'];variant=c['variant'];errors=[];removed=set();preserve_copy_inode=False
    if before['foreign']!=after['foreign']:errors.append('original foreign changed')
    via_owned_target=c['interface']=='shutil' and c['direction']=='out' and variant=='cross-dest-final-own'
    copied=c['direction']=='in' and c.get('reachable_src') and variant not in ('missing-parent','permission') and not variant.startswith(('boundary-parent-','own-end-parent-dangling','own-end-parent-cycle'))
    original=f.get(src,{}) if c['direction']=='in' else b.get(src,{})
    dest_node=b.get(dst,{})
    if copied and variant=='mismatch' and stat.S_ISDIR(original.get('st_mode',0)):copied=False
    actual=dst
    if copied and stat.S_ISDIR(dest_node.get('st_mode',0)):actual=dst+'/'+Path(src).name
    if copied and variant.startswith('cross-dest-final-') and c['interface']=='shutil':
        kind=variant.removeprefix('cross-dest-final-')
        if kind in ('foreign','cycle'):copied=False
        else:actual=str(Path(paths['own'])/('target' if kind=='own' else 'missing'));preserve_copy_inode=kind=='own'
    if via_owned_target:
        copied=True;actual=str(Path(paths['own'])/'target');removed={src};preserve_copy_inode=True
    if not copied:
        if not invalid_move_preserved(b,a,cross_boundary=False):errors.append('unexpected OWN changes without permitted copy prefix')
        return errors,'no-copy-observed'
    source_tree=b if via_owned_target else f
    expected={actual+p[len(src):]:v for p,v in source_tree.items() if p==src or p.startswith(src+'/')}
    observed={p:v for p,v in a.items() if p==actual or p.startswith(actual+'/')}
    if set(observed)!=set(expected):errors.append('copied entry inventory differs')
    for p,v in expected.items():
        w=observed.get(p,{})
        if w.get('st_mode')!=v.get('st_mode'):errors.append('copy mode/type mismatch '+p)
        if v.get('bytes_hex')!=w.get('bytes_hex'):errors.append('copy bytes mismatch '+p)
        if v.get('sha256')!=w.get('sha256'):errors.append('copy hash mismatch '+p)
        if v.get('xattrs')!=w.get('xattrs'):errors.append('copy xattrs mismatch '+p)
        if w.get('st_uid')!=v.get('st_uid') or w.get('st_gid')!=v.get('st_gid'):errors.append('copy ownership mismatch '+p)
        if not (c['interface']=='shutil' and v.get('symlink')) and w.get('st_mtime_ns')!=v.get('st_mtime_ns'):errors.append('copy mtime mismatch '+p)
        if not via_owned_target and w.get('st_ino')==v['st_ino'] and w.get('st_dev')==v['st_dev']:errors.append('copy used forbidden original inode '+p)
    if preserve_copy_inode and a.get(actual,{}).get('st_ino')!=b[actual]['st_ino']:errors.append('shutil unexpectedly replaced owned target inode')
    expected_paths=(set(b)-removed)|set(expected)
    if set(a)!=expected_paths:errors.append('unexpected OWN extra/missing paths')
    parents={str(Path(actual).parent)}|({str(Path(src).parent)} if removed else set())
    for p,v in b.items():
        if p in removed or p==actual or p.startswith(actual+'/'):continue
        w=a.get(p,{});ignored={'st_atime_ns'}
        if p in parents:
            ignored|={'st_mtime_ns','st_ctime_ns','st_size','entries','st_nlink'}
            expected_entries=sorted(Path(q).name for q in expected_paths if str(Path(q).parent)==p)
            if w.get('entries')!=expected_entries:errors.append('parent entry inventory mismatch '+p)
            before_dirs=sum(str(Path(q).parent)==p and stat.S_ISDIR(x.get('st_mode',0)) for q,x in b.items())
            after_dirs=sum(str(Path(q).parent)==p and stat.S_ISDIR(x.get('st_mode',0)) for q,x in a.items())
            if w.get('st_nlink')!=v['st_nlink']+after_dirs-before_dirs:errors.append('parent link count mismatch '+p)
        if any(v.get(k)!=w.get(k) for k in (set(v)|set(w))-ignored):errors.append('unrelated original OWN node changed '+p)
    return errors,'permitted-copy-and-own-unlink-via-owned-target' if via_owned_target else 'permitted-copy-prefix-then-refusal'

def actual_rename_refused(result,before,after):
    """Explicit operation refusal AND exact original objects, never error-only."""
    explicit=result.get('errno') or result.get('error') or result.get('stderr') or result.get('result',{}).get('error')
    return bool(result.get('ok') is False and explicit and result.get('errno')!=38 and before==after)

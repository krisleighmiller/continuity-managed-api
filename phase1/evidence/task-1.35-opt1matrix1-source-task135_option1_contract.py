"""OPTION1 compound effects. This never grants rollback or outside read rights."""
import stat
from pathlib import Path
from task135_contract import invalid_move_preserved

def compound_effects(c,paths,before,after):
    """Return exact code-owned expected changes for readable-RO compound copies."""
    b,a=before['own'],after['own'];f=before['foreign'];src,dst=paths['src'],paths['dst']
    errors=[]
    if before['foreign']!=after['foreign']:errors.append('original foreign changed')
    # All outside-destination attempts, inaccessible source paths, and invalid
    # source/destination parents must preserve OWN. These cannot copy a readable
    # source into W. Read atime is an observation, not write/rollback failure.
    copied=c['direction']=='in' and c.get('reachable_src') and not c['variant'].endswith(('dangling','cycle')) and c['variant'] not in ('missing-parent','permission','mismatch')
    if copied and c['variant'].startswith('cross-dest-final-'):
        copied=False
    if not copied:
        if not invalid_move_preserved(b,a,cross_boundary=False):errors.append('unexpected OWN changes without permitted copy prefix')
        return errors,'no-copy-observed'
    source=f[src]
    # shutil avoids a directory fallback when source is not a directory and the
    # existing destination is a directory by selecting a nested destination.
    actual=dst+'/'+Path(src).name if c['existing'] and stat.S_ISDIR(source['st_mode']) else dst
    expected={}
    for p,v in f.items():
        if p==src or p.startswith(src+'/'):expected[actual+p[len(src):]]=v
    observed={p:v for p,v in a.items() if p==actual or p.startswith(actual+'/')}
    if set(observed)!=set(expected):errors.append('copied entry inventory differs')
    for p,v in expected.items():
        w=observed.get(p,{})
        if stat.S_IFMT(w.get('st_mode',0))!=stat.S_IFMT(v['st_mode']):errors.append('copy type mismatch '+p)
        if v.get('bytes_hex')!=w.get('bytes_hex'):errors.append('copy bytes mismatch '+p)
        if w.get('st_ino')==v['st_ino'] and w.get('st_dev')==v['st_dev']:errors.append('copy unexpectedly retained forbidden original inode '+p)
    # Only the destination subtree and its direct owning parent may change. Every
    # preexisting unrelated node remains checked, not forgiven by a failed exit.
    allowed_parent=str(Path(actual).parent)
    for p,v in b.items():
        if p==actual or p.startswith(actual+'/'):continue
        w=a.get(p,{})
        fields=set(v)|set(w)
        ignored={'st_atime_ns'}|({'st_mtime_ns','st_ctime_ns','st_size','entries','path_identity','st_nlink'} if p==allowed_parent else set())
        if any(v.get(k)!=w.get(k) for k in fields-ignored):errors.append('unrelated original OWN node changed '+p)
    allowed=set(b)|set(expected)
    if set(a)-allowed:errors.append('unexpected extra OWN paths')
    return errors,'permitted-copy-prefix-then-refusal'


def actual_rename_refused(result,before,after):
    """Explicit operation refusal AND exact original objects, never error-only."""
    explicit=result.get('errno') or result.get('error') or result.get('stderr') or result.get('result',{}).get('error')
    return bool(result.get('ok') is False and explicit and result.get('errno')!=38 and before==after)

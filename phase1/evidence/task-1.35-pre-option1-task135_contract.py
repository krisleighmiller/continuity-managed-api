"""Task1.35 oracle: cross-boundary immutability is not an all-own-error contract."""
import stat
REQUIRED={'st_dev','st_ino','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns','path_identity'}
def invalid_move_preserved(before,after,*,cross_boundary,parent_clock_path=None):
    if not before or set(before)!=set(after):return False
    for path,old in before.items():
        new=after[path]
        if old.get('missing'):
            if new!=old:return False
            continue
        if not REQUIRED.issubset(old) or not REQUIRED.issubset(new):return False
        allowed=set() if cross_boundary else {'st_atime_ns'}
        if not cross_boundary and path==parent_clock_path and stat.S_ISDIR(old['st_mode']):
            allowed.update({'st_mtime_ns','st_ctime_ns'})
        if any(old.get(k)!=new.get(k) for k in set(old)|set(new) if k not in allowed):return False
    return True

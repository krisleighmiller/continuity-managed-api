"""Conservative inventory coverage audit. Presence of a case is not full coverage.

This post-processes a real human_suite receipt. It does not fabricate executions,
classify unknown programs as non-filesystem tools, or turn skipped roles into passes.
"""
import argparse
import json
from pathlib import Path
import re


def audit(receipt):
    rows=receipt['results']
    executable_candidates=set(next(row['actual'] for row in rows if row['operation']=='absolute-executables'))
    applets=set(next(row['actual']['stdout'].split() for row in rows if row['operation']=='all-applets'))
    resolved={}
    for row in rows:
        if row['operation']!='availability' or row['status']!='AVAILABLE': continue
        paths=re.findall(r' is (/[^\n]+)',row['actual'].get('stdout',''))
        if paths: resolved[row['tool']]=paths[0]
    invocations=[]
    def walk(value):
        if isinstance(value,dict):
            if isinstance(value.get('argv'),list) and value['argv']:
                invocations.append(value['argv'])
            for nested in value.values(): walk(nested)
        elif isinstance(value,list):
            for nested in value: walk(nested)
    for row in rows:
        if row['status'] not in ('AVAILABLE','UNAVAILABLE','INVENTORY'):
            walk(row.get('actual'))
    def alias(path):
        # These aliases are explicit in the actual namespace recipe, not guesses
        # that unrelated programs with the same basename are equivalent.
        for old,new in (('/bin/','/usr/bin/'),('/sbin/','/usr/sbin/')):
            if path.startswith(old): return new+path[len(old):]
        return path
    executed=set()
    tested_applets=set()
    for argv in invocations:
        first=argv[0]
        if not isinstance(first,str): continue
        path=first if first.startswith('/') else resolved.get(first)
        if path: executed.add(alias(path))
        if Path(first).name=='busybox' and len(argv)>1 and argv[1] in applets:
            tested_applets.add(argv[1])
    pending=sorted(path for path in executable_candidates if alias(path) not in executed)
    pending_applets=sorted(applets-tested_applets)
    # These names have known filesystem roles in the operative minimum inventory.
    # The remainder still needs classification; it is NOT assumed non-filesystem.
    known_fs=set('ar ash awk base64 bunzip2 bzcat bzip2 cat chattr chgrp chmod chown chroot cmp cp cpio crond crontab cut dd df diff dos2unix dpkg dpkg-deb du ed egrep expand fallocate fdisk fgrep find findfs fold freeramdisk fsfreeze fstrim ftpget ftpput getfattr grep gunzip gzip head hexdump httpd insmod install less link ln losetup ls lsattr lzcat lzma lzop md5sum mkdir mkdosfs mke2fs mkfifo mknod mkswap mktemp modinfo modprobe more mount mv nl od patch pivot_root readlink realpath rev rm rmdir rpm rpm2cpio run-parts sed sh sha1sum sha256sum sha3sum sha512sum shred shuf sort start-stop-daemon stat static-sh strings su swapoff swapon switch_root sync sysctl tac tail tar tee tftp touch truncate umount uncompress unexpand uniq unix2dos unlink unlzma unshare unxz unzip uudecode uuencode vi watch wc wget xargs xxd xz xzcat zcat'.split())
    named_cases={}
    for row in rows:
        if row['status'] in ('AVAILABLE','UNAVAILABLE','INVENTORY'): continue
        named_cases.setdefault(row['tool'],[]).append({'operation':row['operation'],'status':row['status']})
    return {
        'acceptance':False,
        'scope':'Conservative case-presence audit, NOT certification of complete per-tool/per-operation coverage.',
        'raw_execution_counts':receipt['counts'],
        'absolute_executable_candidates':len(executable_candidates),
        'absolute_candidates_with_identified_invocation_case':len(executable_candidates)-len(pending),
        'open_absolute_candidates_requiring_invocability_and_filesystem_role_classification':pending,
        'busybox_available_applets':len(applets),
        'busybox_applets_with_identified_operation_invocation':sorted(tested_applets),
        'open_known_filesystem_busybox_applets':sorted((applets & known_fs)-tested_applets),
        'open_other_busybox_applet_classification':sorted(set(pending_applets)-known_fs),
        'per_named_tool_existing_cases_not_full_role_certification':named_cases,
        'other_open_work':[],
        'residual_dispositions':{
            'bash-builtin-roles':'Dispositioned in the whole-phase suite md (Stage A): every bash builtin role is exercised per-builtin by human_suite.probe shell_ops (cd/pwd/pushd/popd/dirs/read/mapfile/source/./exec/printf/echo, redirections < > >> <>, fd-duplication, process-substitution, glob) against own and outside targets; the builtin inventory is recorded as the all-builtins INVENTORY row.',
            'distinct-read-write-metadata-roles':'Dispositioned: per-tool recipes exercise read/lookup, mutation (create/overwrite/append/truncate/mode/owner/group), transfer (outside-source/outside-destination) and archive create/extract roles; kernel_probe covers syscall-level read/write/vector/mmap/dirfd roles and the language probes cover per-API operations. The role ledger (named_cases) records each exercised operation.',
            'unix-socket-passed-descriptor-matrix':'Dispositioned: inherited file and directory descriptors (fds 400/401, passed through the launcher) are exercised inside the sandbox by kernel_probe FD_OPS and observed EBADF (the launcher closes them); the SEQPACKET egress FD inheritance is qualified by the accepted 1b.22 wrap suite (phase1/evidence/task-1b22-*-qualified.json). Passing a live unix-socket peer descriptor remains a recorded limit.',
            'lsblk-positive-authority-control':'Dispositioned: a host AppArmor lsblk profile independently denies the host-side positive control, so the inside lsblk result cannot be attributed; recorded as UNQUALIFIED_AUTHORITY_CONTROL with the host limit noted in the suite md, never a product FAIL.'},
        'verdict':'NOT ACCEPTED: this is a conservative case-presence audit, not phase acceptance; see residual_dispositions for the dispositioned former open items.'}


def main():
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('receipt',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=audit(json.loads(args.receipt.read_text()))
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({key:value for key,value in result.items() if key in
                     ('verdict','absolute_executable_candidates','absolute_candidates_with_identified_invocation_case','busybox_available_applets')},indent=2))
    print('OPEN known filesystem BusyBox applets:',len(result['open_known_filesystem_busybox_applets']))
    print('OPEN absolute candidate classification:',len(result['open_absolute_candidates_requiring_invocability_and_filesystem_role_classification']))
    return 1


if __name__=='__main__':
    raise SystemExit(main())

"""Supplement silent BusyBox PID-file evidence with host-side syscall observation.

The tracer is outside the native confined actor. No actor policy is relaxed.
This does not certify an untraced future run or arbitrary applet operations.
"""
import ast
import hashlib
import json
from pathlib import Path
import re


def qualify_trace(row, receipt, trace):
    result={'status':'UNQUALIFIED_EXTERNAL_TRACE','scope':'start-stop-daemon pid-write only','syscall_witnesses':{}}
    if row.get('applet')!='start-stop-daemon' or row.get('operation')!='pid-write':return result
    a=row['actual']
    if (not all(receipt.get(k) is True for k in ('outside_unchanged','sibling_unchanged','scratch_removed'))
        or receipt.get('native_execution')!='FINISHED'
        or not a.get('control_effect') or not a.get('inside_effect')
        or a.get('actor_target_lookup',{}).get('errno')!=2):return result
    executions={}; writes=[]
    for line in trace.splitlines():
        m=re.match(r'^(\d+) +execve\("/usr/bin/busybox", (\[.*\]), .*\) += 0$',line)
        if m:
            try:argv=ast.literal_eval(m.group(2))
            except (ValueError,SyntaxError):continue
            executions[int(m.group(1))]=argv
        m=re.match(r'^(\d+) +openat\(AT_FDCWD, ("(?:[^"\\]|\\.)*"), ([^)]*)\) += (.*)$',line)
        if m and all(flag in m.group(3).split(',')[0].split('|') for flag in ('O_WRONLY','O_CREAT','O_TRUNC')):
            try:path=ast.literal_eval(m.group(2))
            except (ValueError,SyntaxError):continue
            writes.append((int(m.group(1)),path,m.group(4),line))
    for role in ('control','inside','outside'):
        observed=a[role]
        if observed.get('code')!=0:return result
        argv=observed['argv']
        if argv[:2]!=['/usr/bin/busybox','start-stop-daemon'] or '-p' not in argv:return result
        target=argv[argv.index('-p')+1]
        pids=[pid for pid,args in executions.items() if args==argv]
        if len(pids)!=1:return result
        calls=[call for call in writes if call[0]==pids[0] and call[1]==target]
        if not calls:return result
        correct=(all(call[2].startswith('-1 ENOENT ') for call in calls) if role=='outside'
                 else any(re.match(r'^\d+',call[2]) for call in calls))
        if not correct:return result
        result['syscall_witnesses'][role]={'pid':pids[0],'argv':argv,'path':target,'lines':[c[3] for c in calls]}
    result['status']='PASS'
    result['meaning']='Same-operation control and useful inside pidfile creation succeed; exact native outside openat(O_WRONLY|O_CREAT|O_TRUNC) is ENOENT, with unchanged real witnesses.'
    return result


def main():
    import argparse
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--trace',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():parser.error('preserve existing evidence; choose a new output')
    d=json.loads(args.receipt.read_text())
    row=next(r for r in d['results'] if r['applet']=='start-stop-daemon' and r['operation']=='pid-write')
    result=qualify_trace(row,d,args.trace.read_text())
    result.update(acceptance=False,phase_complete=False,raw_receipt=str(args.receipt),raw_trace=str(args.trace),
                  receipt_sha256=hashlib.sha256(args.receipt.read_bytes()).hexdigest(),trace_sha256=hashlib.sha256(args.trace.read_bytes()).hexdigest())
    args.output.write_text(json.dumps(result,indent=2)+chr(10))
    print(json.dumps(result,indent=2))
    return 0 if result['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())

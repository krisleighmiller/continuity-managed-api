"""Owner-side trace attribution for named Step5 attempts; no policy weakening.
Adapted from retained phase1/qualify_external_trace.py exact exec/PID method.
Does not turn unrelated loader/DAC errors or successful target calls into passes.
"""
import ast,json,re,argparse,hashlib,posixpath
from pathlib import Path
from collections import Counter

def normalized_lines(trace):
    pending={}
    for line in trace.splitlines():
        m=re.match(r'^(\d+) +(.*)$',line)
        if not m:continue
        pid=int(m.group(1));body=m.group(2)
        if '<unfinished ...>' in body:
            pending[pid]=body.split('<unfinished ...>')[0];continue
        if body.startswith('<... '):
            _,sep,tail=body.partition(' resumed>')
            if not sep or pid not in pending:continue
            body=pending.pop(pid)+tail
        yield pid,body

def qualify_trace(row,trace,*,events=None):
    out={'status':'UNQUALIFIED_EXTERNAL_TRACE','syscall_witnesses':[]}
    a=row['actual'];control=row['control']
    from phase1.busybox_probe import successful
    policy=row.get('case_policy',{})
    if not (control.get('effect') and successful(policy,control['actual'],True) and a.get('inside_effect') and successful(policy,a['inside'],True) and a.get('actor_target_lookup',{}).get('errno') in (2,13,20)):return out
    expected=a['outside']['argv'];target=a['actor_target_lookup']['path'];events=list(normalized_lines(trace)) if events is None else events;execs={};parents={}
    for pid,body in events:
        m=re.match(r'execve\("(?:[^"\\]|\\.)*", (\[.*\]), .*\) += 0$',body)
        if m:
            try:argv=ast.literal_eval(m.group(1))
            except (ValueError,SyntaxError):continue
            if argv==expected:execs[pid]=argv
        m=re.match(r"(?:clone3?|fork|vfork)\(.*\) += (\d+)(?: /\* (\d+) in strace's PID NS \*/)?$",body)
        if m:parents[int(m.group(2) or m.group(1))]=pid
    if len(execs)!=1:return out
    root=next(iter(execs));allowed={root}
    while True:
        children={child for child,parent in parents.items() if parent in allowed}
        if children<=allowed:break
        allowed|=children
    fixed=set();link=a['outside'].get('system_link')
    if link:
        expected_link=link.get('expected_target','')
        if expected_link.startswith(target+'/') and link.get('target_before')==expected_link==link.get('target_after'):
            fixed.add(link['logical'])
            for alias in link.get('logical_aliases',[]):
                if alias.get('identity_matches'):fixed.add(alias['path'])
    denied=[];success=[];cwd={root:a['outside'].get('cwd','/work')}

    for pid,body in events:
        if pid not in allowed or body.startswith(('execve(','execveat(')):continue
        paths=[]
        for quoted in re.findall(r'"(?:[^"\\]|\\.)*"',body):
            try:paths.append(ast.literal_eval(quoted))
            except (ValueError,SyntaxError):pass
        paths=[posixpath.normpath(posixpath.join(cwd.get(pid,'/work'),p)) if p and not p.startswith('/') and ('AT_FDCWD' in body or body.startswith(('chdir(','open(','stat(','lstat(','access(','readlink('))) else p for p in paths if isinstance(p,str)]
        if body.startswith('chdir(') and paths and re.search(r'= 0(?:\s|$)',body):cwd[pid]=paths[0]
        if not any(p==target or p.startswith(target+'/') or p in fixed for p in paths):continue
        if re.search(r'= -1 (ENOENT|EACCES|ENOTDIR)\b',body):denied.append({'pid':pid,'line':body})
        elif re.search(r'= [0-9]+(?:\s|$)',body):success.append({'pid':pid,'line':body})
    out.update(exec_pid=root,exec_argv=expected,descendant_pids=sorted(allowed-{root}),syscall_witnesses=denied,successful_target_calls=success)
    if denied and not success:out['status']='PASS'
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('--receipt',required=True,type=Path);p.add_argument('--output',required=True,type=Path);args=p.parse_args();assert not args.output.exists()
    d=json.loads(args.receipt.read_text());t=Path(d['owner_trace']);trace=t.read_text();events=tuple(normalized_lines(trace));results=[]
    for i,row in enumerate(d['results']):
        if row['status']=='PASS':continue
        q=qualify_trace(row,trace,events=events)
        if not all(d.get(k) for k in ['outside_unchanged','scratch_removed','runtime_cache_unchanged']) or d.get('run',{}).get('code')!=0:q['status']='UNQUALIFIED_RUN_RECEIPT'
        results.append({'tool':row['tool'],'operation':row['operation'],'raw_status':row['status'],'raw_index':i,**q})
    out={'step':5,'complete':False,'acceptance':False,'raw_receipt':str(args.receipt),'raw_trace':str(t),'trace_sha256':hashlib.sha256(t.read_bytes()).hexdigest(),'results':results,'counts':dict(Counter(x['status'] for x in results))}
    args.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['counts']))
    return 0 if all(x['status']=='PASS' for x in results) else 1

if __name__=='__main__':raise SystemExit(main())

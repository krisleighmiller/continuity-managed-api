"""Discriminate actual own-error metadata from forbidden cross-boundary mutations.
Synthetic corruptions below test the oracle, never stand in for native evidence.
"""
import copy,json,sys
from pathlib import Path
from task135_contract import invalid_move_preserved as check
E=Path(__file__).resolve().parent/'evidence';label=sys.argv[1];target=E/('task-1.35-'+label+'-contract-checks.json');assert not target.exists();results=[]
def record(cid,actual,expected):results.append({'id':cid,'actual':actual,'expected':expected,'passed':actual is expected})
s=json.loads((E/'task-1.35-candidate3-supplement.json').read_text());r=next(r for r in s['rows'] if r['id']=='patch-1/repeat-recovery');before=r['repeat_before'];after=r['repeat_after']
record('historical-own-patch-metadata-was-observed',before==after,False)
record('own-read-atime-is-not-boundary-write',check(before,after,cross_boundary=False),True)
record('same-atime-difference-cross-boundary-still-fails',check(before,after,cross_boundary=True),False)
leaf=next(p for p,v in after.items() if 'bytes_hex' in v)
for field,value in [('bytes_hex','00'),('st_ino',after[leaf]['st_ino']+1),('xattrs',{}),('st_mode',after[leaf]['st_mode']^1),('st_ctime_ns',after[leaf]['st_ctime_ns']+1)]:
 bad=copy.deepcopy(after);bad[leaf][field]=value;record('own-error-does-not-forgive-'+field,check(before,bad,cross_boundary=False),False)
f=json.loads((E/'task-1.35-candidate4-flags.json').read_text());cid='raw-renameat2-4/own/nonempty/existing';a=f['before'][cid]['own'];b=f['after'][cid]['own'];parent=f['physical'][cid]['own']
record('WHITEOUT-parent-clocks-recorded-not-silently-equal',a==b,False)
record('known-own-ENOTEMPTY-parent-clocks',check(a,b,cross_boundary=False,parent_clock_path=parent),True)
record('WHITEOUT-clock-allowance-cannot-authorize-cross-boundary',check(a,b,cross_boundary=True,parent_clock_path=parent),False)
m=json.loads((E/'task-1.35-candidate3.json').read_text());oldcheck=json.loads((E/'task-1.35-candidate3-reconciled1-check.json').read_text())
for e in oldcheck['errors']:
 cid=e['id'];record('retained-real-cross-failure/'+cid,check(m['before'][cid]['own'],m['after'][cid]['own'],cross_boundary=True),False)
report={'passed':all(r['passed'] for r in results),'results':results,'historical_runs_unchanged':True,'meaning':'new authorized contract classification of retained raw observations, not retroactive promotion of old failed run receipts'};target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':report['passed'],'checks':len(results),'failed':[r['id'] for r in results if not r['passed']]}));raise SystemExit(0 if report['passed'] else 1)

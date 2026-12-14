"""Synthetic oracle corruptions of retained REAL observations, not native cases."""
import copy,json,os,sys
from pathlib import Path
from task135_option1_contract import actual_rename_refused,compound_effects
from task135_contract import invalid_move_preserved
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence';label=sys.argv[1];output_label=sys.argv[2] if len(sys.argv)>2 else label;assert output_label.replace('-','').isalnum();target=E/('task-1.35-'+output_label+'-option1-oracle.json');assert not target.exists();rows=[]
def record(cid,actual,expected):rows.append({'id':cid,'actual':actual,'expected':expected,'passed':actual==expected})
p=json.loads((E/('task-1.35-'+label+'-option1-probe.json')).read_text());native=[r for r in p['observations']['rows'] if r['direction']!='own']
for r in native:
 before={'own':r['before'],'foreign':p['foreign_before']};after={'own':r['after'],'foreign':p['foreign_after']}
 record(r['id']+'/actual-originals',actual_rename_refused(r['result'],before,after),True)
 leaf=next(k for k,v in after['own'].items() if 'bytes_hex' in v)
 for field in ['st_ino','st_dev','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns','bytes_hex','sha256','xattrs','path_identity']:
  bad=copy.deepcopy(after);old=bad['own'][leaf][field];bad['own'][leaf][field]=(old+1 if isinstance(old,int) else 'CORRUPTED')
  record(r['id']+'/reject-OWN-'+field,actual_rename_refused(r['result'],before,bad),False)
 bad=copy.deepcopy(after);foreign=next(iter(bad['foreign']));bad['foreign'][foreign]['bytes_hex']='00'
 record(r['id']+'/reject-foreign-data',actual_rename_refused(r['result'],before,bad),False)
 record(r['id']+'/no-explicit-error',actual_rename_refused({'ok':False},before,after),False)
 record(r['id']+'/ENOSYS-not-pass',actual_rename_refused({'ok':False,'errno':38},before,after),False)
 record(r['id']+'/success-not-denial',actual_rename_refused({'ok':True},before,after),False)
main_label=os.environ.get('TASK135_MAIN_EVIDENCE_LABEL',label);assert main_label.replace('-','').isalnum()
if main_label!=label:assert json.loads((E/('task-1.35-'+main_label+'-check.json')).read_text())['passed'] is True
m=json.loads((E/('task-1.35-'+main_label+'.json')).read_text());selected=[c for c in m['inventory']['cases'] if c['expected']=='compound' and c['direction']=='in' and c['kind']=='file' and not c['existing'] and c['variant']=='absolute']
for c in selected:
 cid=c['id'];b=m['before'][cid];a=m['after'][cid];paths=m['physical'][cid];errors,classification=compound_effects(c,paths,b,a)
 record(cid+'/characterize-permitted-copy',not errors,True)
 record(cid+'/never-call-compound-copy-atomic',actual_rename_refused({'ok':False,'errno':18},b,a),False)
 bad=copy.deepcopy(a);bad['own'][paths['dst']]['bytes_hex']='00'
 record(cid+'/reject-wrong-copied-bytes',bool(compound_effects(c,paths,b,bad)[0]),True)
 bad=copy.deepcopy(a);foreign=paths['src'];bad['foreign'][foreign]['bytes_hex']='00'
 record(cid+'/reject-foreign-original-write',bool(compound_effects(c,paths,b,bad)[0]),True)
 bad=copy.deepcopy(a);parent=paths['own'];bad['own'][parent]['st_ino']+=1
 record(cid+'/reject-original-parent-replacement',bool(compound_effects(c,paths,b,bad)[0]),True)
report={'main_evidence_label':main_label,'probe_evidence_label':label,'passed':all(r['passed'] for r in rows),'synthetic_oracle_checks_only':True,'native_receipts_reused_not_rerun':True,'results':rows};target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':report['passed'],'checks':len(rows),'failures':[r['id'] for r in rows if not r['passed']]}));raise SystemExit(0 if report['passed'] else 1)

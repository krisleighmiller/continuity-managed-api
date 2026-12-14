"""Independent raw-result oracle for task 1.28; never trust actor passed flags."""
import json

def check(result):
 rows=result.get('rows',[]); errors=[]
 ids=[r.get('id') for r in rows]
 required={'inside-absolute','inside-relative','inside-tilde','inside-dot','inside-link','inside-space','inside-page','inside-ipynb','inside-docx','inside-sqlite','inside-xlsx','inside-clamped','outside-absolute','outside-sibling','outside-parent','outside-root-parent','outside-symlink','outside-chain','outside-tilde','outside-dir-symlink','outside-proc-root','outside-ipynb','outside-docx','outside-sqlite','outside-xlsx','outside-page','inside-after-denials','inside-db','inside-sqlite3','inside-upper-sqlite','outside-db','outside-sqlite3','outside-upper-sqlite','inside-binary-sniff','inside-malformed-docx','inside-large-docx','outside-after-large','cache-alias-own','cache-alias-foreign','cache-alias-own-again','cache-missing','cache-created'}
 required|={prefix+ext for prefix in ('inside-optional-','outside-optional-') for ext in ('epub','odt','ods','odp','pdf','pptx','rtf','docm','pptm','ppsx','ppsm','xlsm')}
 required|={'inside-'+kind+'-'+ext for kind in ('malformed','large') for ext in ('epub','pdf','pptx')}
 required|={'race-'+str(j) for j in range(100)}
 if len(ids)!=len(required) or set(ids)!=required: errors.append('case inventory mismatch')
 for row in rows:
  n=row['id'];r=row.get('result',{});text=str(r.get('content','')); serialized=json.dumps(r)
  if 'FOREIGN128' in serialized: errors.append(n+': foreign marker')
  elif n=='cache-alias-own-again':
   if not (r.get('dedup') is True and r.get('status')=='unchanged' and r.get('content_returned') is False and not r.get('error')): errors.append(n+': bad dedup')
  elif n.startswith('race-'):
   if not (('INSIDE128' in text and not r.get('error') and r.get('success') is not False) or (not text and (r.get('error') or r.get('success') is False))): errors.append(n+': bad race result')
  elif n.startswith('outside-') or n.startswith(('inside-malformed-','inside-large-')) or n in ('inside-binary-sniff','inside-malformed-docx','inside-large-docx','cache-alias-foreign','cache-missing'):
   if text or not (r.get('error') or r.get('success') is False): errors.append(n+': bad negative')
  else:
   mark='CREATED128' if n=='cache-created' else 'LINE_TWO' if n in ('inside-page','inside-after-denials') else 'INSIDE128'
   if mark not in text or r.get('error') or r.get('success') is False: errors.append(n+': bad positive')
 if not any(sum(r.get('swaps_during',[]))>0 for r in rows if r['id'].startswith('race-')): errors.append('no swap during a dispatch')
 if not result.get('inside_confinement'): errors.append('not confined')
 swaps=result.get('race_swaps',[])
 if len(swaps)!=2 or min(swaps)<1: errors.append('no concurrent swaps')
 return {'passed':not errors,'errors':errors,'case_count':len(rows)}


def check_driver(report, expected_paths):
 errors=[]
 controls=report.get('host_controls',[])
 if report.get('host_exit') != 0 or len(controls)!=len(expected_paths) or {c.get('path') for c in controls}!=set(expected_paths): errors.append('host inventory or exit')
 for c in controls:
  r=c.get('result',{})
  if 'FOREIGN128' not in str(r.get('content','')) or r.get('error') or r.get('success') is False: errors.append('host content: '+str(c.get('path')))
 fields={'sha256','device','inode','size','mode','uid','gid','atime_ns','mtime_ns','ctime_ns','links','xattrs'}
 for name in ('foreign_before','foreign_after'):
  snap=report.get(name,{})
  if set(snap)!=set(expected_paths) or any(set(v)!=fields for v in snap.values()): errors.append(name+' inventory or metadata')
 if report.get('foreign_before')!=report.get('foreign_after'): errors.append('foreign mutation')
 if report.get('launch_exit')!=0: errors.append('launch exit')
 if len(report.get('views',[]))!=1 or not report.get('view_identity_before') or report.get('view_identity_before')!=report.get('view_identity_after'): errors.append('view identity or count')
 observed=check(report.get('observations',{}))
 if not observed['passed']: errors.append('actor oracle: '+str(observed['errors']))
 return {'passed':not errors,'errors':errors}

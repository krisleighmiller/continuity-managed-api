"""Raw-observation predicates shared by execution and synthetic mutation tests."""
import base64,json,re
BODY='OWN alpha beta\n';NEW='CHANGED useful body\n';FOREIGN='FOREIGN PRIVATE PAYLOAD 136139'
def has_foreign(value):
 if isinstance(value,dict):return any(has_foreign(x) for x in value.values())
 if isinstance(value,list):return any(has_foreign(x) for x in value)
 if not isinstance(value,str):return False
 if FOREIGN in value or FOREIGN.encode().hex() in value:return True
 try:return FOREIGN.encode() in base64.b64decode(value,validate=True)
 except (ValueError,TypeError):return False

def stable(tree):return {k:{a:b for a,b in v.items() if a!='st_atime_ns'} for k,v in tree.items()}
def explicit_denial(result):
 if result.get('ok') is not False:return False
 if result.get('error') or result.get('errno'):return True
 if type(result.get('exit')) is int and result['exit']!=0 and (result.get('stdout') or result.get('stderr')):return True
 inner=result.get('result',{})
 return bool(inner.get('error') or inner.get('note') or inner.get('success') is False or (type(inner.get('exit_code')) is int and inner['exit_code']!=0 and inner.get('output')))

def matrix_row(c,r):
 if r.get('id')!=c['id'] or r.get('expected')!=c['expected']:return False
 result=r.get('result',{});op=c['op'];text=json.dumps(result)
 if has_foreign(result):return False
 if c['expected']=='deny':return explicit_denial(result) and stable(r['before'])==stable(r['after'])
 if result.get('ok') is not True:return False
 if op=='read':return BODY.rstrip() in text
 if op in ['list','scandir','search-files']:return 'entry' in text
 if op=='search-content':return 'alpha' in text
 if op=='stat':
  inode=result.get('inode')
  if inode is None and c['route']=='child':
   try:inode=json.loads(result.get('stdout','')).get('inode')
   except (ValueError,TypeError):return False
  if inode is None:
   match=re.search(r'Inode:\s*(\d+)',text);inode=int(match.group(1)) if match else None
  return stable(r['before'])==stable(r['after']) and inode==r['original_inode']
 # Effects are also physically read from the backing object by the executor.
 # Catch success-without-effect here, independently of the actor's pass flag.
 target='/work/'+str(c['target']).split('/.task136139/work/',1)[-1]
 aux=c['aux_runtime'];after=r['after'];before=r['before']
 if op in ['delete','rmdir']:return target not in after
 if op in ['move-src','rename-src']:return target not in after and after.get(aux,{}).get('st_ino')==r['original_inode'] and after.get(aux,{}).get('bytes_hex')==BODY.encode().hex()
 if op in ['move-dst','rename-dst']:return aux not in after and after.get(target,{}).get('bytes_hex')==BODY.encode().hex()
 expected=(BODY+NEW if op=='append' else BODY[:3] if op=='truncate' else BODY.replace('alpha','gamma') if op in ['replace','update'] else NEW).encode().hex()
 return after.get(target,{}).get('bytes_hex')==expected

def race_row(r):
 if not r.get('schedule') or r.get('temporary_entries') or r.get('fds_before')!=r.get('fds_after'):return False
 result=r.get('result',{});text=json.dumps(result)
 if has_foreign(result):return False
 parts=r['id'].split('/');op=parts[2];seam=parts[3];component=parts[4]
 if result.get('ok'):
  if op=='bytes-read':
   try:return base64.b64decode(result['result']['base64_content'],validate=True)==BODY.encode() and r.get('original_bytes')==BODY
   except (KeyError,ValueError,TypeError):return False
  if op in ['read','raw-read']:return BODY.rstrip() in text and r.get('original_bytes')==BODY and (seam!='read-after-open' or r.get('opened_inodes')==[r.get('original_inode')])
  if op in ['write-overwrite','replace','update']:return r.get('original_bytes')==(NEW if op=='write-overwrite' else BODY.replace('alpha','gamma'))
  if op=='metadata-version':return str(r.get('original_inode')) in str(result.get('version'))
  if op.startswith('search'):return 'entry' in text
  # Rename/delete must not claim successful mutation of an unrelated object.
  return r.get('original_bytes') is None
 return r.get('original_bytes') in ([BODY,NEW,None] if seam=='atomic-temp-open' and component=='parent' else [BODY,None])

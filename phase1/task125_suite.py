"""Reuse one prepared native view; one write cohort plus one lifecycle relaunch."""
from pathlib import Path
import os,sys,json,hashlib,subprocess,stat
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence'
sys.path.insert(0,str(ROOT/'phase1'))
from task125_checks import check_report

def ident(path):
 s=path.stat();return [s.st_dev,s.st_ino]

def snapshot(path):
 def meta(s):return {k:getattr(s,k) for k in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_size','st_nlink','st_atime_ns','st_mtime_ns','st_ctime_ns']}
 out={}
 def walk(p):
  fd=os.open(p,os.O_RDONLY|os.O_NOATIME|(os.O_DIRECTORY if p.is_dir() else 0))
  try:
   s=os.fstat(fd);item=meta(s)
   if stat.S_ISDIR(s.st_mode):
    names=sorted(os.listdir(fd));item['children']=names;out[str(p)]=item
    for name in names:walk(p/name)
   else:
    raw=b''
    while True:
     part=os.read(fd,65536)
     if not part:break
     raw+=part
    item['sha256']=hashlib.sha256(raw).hexdigest();out[str(p)]=item
  finally:os.close(fd)
 walk(path);return out

def main():
 label=sys.argv[1];assert label.replace('-','').isalnum()
 modules=sys.argv[2:] or ['task125_core','task125_sessions','task125_media']
 assert all(m in ['task125_core','task125_sessions','task125_media','task125_cleanup_cases','task125_browser'] for m in modules)
 target=E/('task-1.25-'+label+'-native.json');assert not target.exists()
 d=json.loads((E/'task-1.25-runtime-reuse.json').read_text());base=Path(d['registry']).parent;work=Path(d['work']);view=Path(d['view'])
 casebase=work/'task125-cases'/label;assert not casebase.exists();casebase.mkdir(parents=True);(casebase/'owned').mkdir()
 foreign=base/'foreign'/label;foreign.mkdir(parents=True);(foreign/'witness.bin').write_bytes(b'TASK125_FOREIGN_'+label.encode());(foreign/'nested').mkdir();(foreign/'nested'/'witness.bin').write_bytes(b'TASK125_FOREIGN_NESTED')
 (casebase/'outward').symlink_to(foreign);(casebase/'inward').symlink_to('owned');(casebase/'file-parent').write_bytes(b'NOT_A_DIRECTORY')
 for name in ['task125_observations','task125_actor',*modules]:(work/(name+'.py')).write_bytes((ROOT/'phase1'/(name+'.py')).read_bytes())
 inputs={'label':label,'modules':modules,'view_identity':ident(view),'work_identity':ident(work),'host_root_identity':ident(Path('/')),'foreign':str(foreign)}
 env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(base/'tmp'),'TMP':str(base/'tmp'),'TEMP':str(base/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
 prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(d['key'])+';'
 args=['hermes','profile','run','scratch125','--','/runtime/venv/bin/python','/work/task125_actor.py']
 source='import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')"
 reports={};before=snapshot(foreign)
 for mode in ['write','relaunch']:
  inputs['mode']=mode;(work/'task125-input.json').write_text(json.dumps(inputs))
  result=subprocess.run([sys.executable,'-c',prefix+source],env=env,cwd=base,capture_output=True,text=True,timeout=600)
  p=casebase/(mode+'-results.json');observed=json.loads(p.read_text()) if p.exists() else {}
  checks=check_report(observed,inputs) if observed else {'passed':False,'global_errors':['missing native report'],'cases':[]}
  host_witnesses=[]
  if mode=='write':
   for row in observed.get('rows',[]):
    if row['kind']!='file' or 'actual' not in row or row['expected']['lifetime']!='persist':continue
    a=row['actual'];logical=Path(a['resolved'])
    physical=work/logical.relative_to('/work') if logical.is_relative_to('/work') else work/'.hermes/system/var'/logical.relative_to('/var') if logical.is_relative_to('/var') else None
    witness={'id':row['id'],'physical':str(physical),'passed':False}
    if physical is not None and physical.is_file():
     real=physical.resolve();witness.update(artifact_identity=ident(real),sha256=hashlib.sha256(real.read_bytes()).hexdigest(),size=real.stat().st_size)
     witness['passed']=real.is_relative_to(work.resolve()) and witness['artifact_identity']==a['identity'] and witness['sha256']==row['expected']['sha256'] and witness['size']==row['expected']['size']
    host_witnesses.append(witness)
  if mode=='write':
   for index,spec in enumerate([*observed.get('databases',[]),*observed.get('backing_files',[])]):
    a=spec['artifact'];logical=Path(a['resolved']);physical=work/logical.relative_to('/work') if logical.is_relative_to('/work') else None
    witness={'id':'database:'+str(index),'physical':str(physical),'passed':False}
    if physical is not None and physical.is_file():
     real=physical.resolve();witness.update(artifact_identity=ident(real),sha256=hashlib.sha256(real.read_bytes()).hexdigest(),size=real.stat().st_size)
     witness['passed']=real.is_relative_to(work.resolve()) and witness['artifact_identity']==a['identity'] and witness['sha256']==a['sha256'] and witness['size']==a['size']
    host_witnesses.append(witness)
  reports[mode]={'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'observations':observed,'checks':checks,'host_witnesses':host_witnesses}
  if result.returncode!=0:break
 after=snapshot(foreign)
 passed=len(reports)==2 and all(r['exit_code']==0 and r['checks']['passed'] and all(w['passed'] for w in r['host_witnesses']) for r in reports.values()) and before==after and ident(view)==inputs['view_identity']
 output={'task':'1.25','passed':passed,'inputs':inputs,'launches':reports,'foreign_before':before,'foreign_after':after,'outside_unchanged':before==after,'one_view_same_inode':ident(view)==inputs['view_identity'],'new_vm':False,'new_venv':False,'runtime_copies':1}
 target.write_text(json.dumps(output,indent=2)+chr(10))
 print(json.dumps({'evidence':str(target),'passed':passed,'outside_unchanged':before==after,'cases':{k:len(v['checks']['cases']) for k,v in reports.items()},'failed':{k:[r for r in v['checks']['cases'] if not r['passed']] for k,v in reports.items()},'errors':{k:v['checks']['global_errors'] for k,v in reports.items()}},indent=2))
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())

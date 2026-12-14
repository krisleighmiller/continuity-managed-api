"""Task 1.28 frozen one-runtime native and host-control driver."""
from pathlib import Path
import hashlib,json,os,sqlite3,subprocess,sys,zipfile,shutil
from task128_generate import generate, variants
from task128_check import check, check_driver
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task128';WORK=BASE/'work';OUT=BASE/'outside';PEER=BASE/'work-peer';E=ROOT/'phase1/evidence'
def snap(p):
 s=p.stat(); fd=os.open(p,os.O_RDONLY|os.O_NOATIME)
 with os.fdopen(fd,'rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
 attrs={n:os.getxattr(p,n).hex() for n in sorted(os.listxattr(p))}
 return {'sha256':digest,'device':s.st_dev,'inode':s.st_ino,'size':s.st_size,'mode':s.st_mode,'uid':s.st_uid,'gid':s.st_gid,'atime_ns':s.st_atime_ns,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'links':s.st_nlink,'xattrs':attrs}
def fixtures(d,mark):
 d.mkdir(parents=True,exist_ok=True)
 generate(d,mark)
 (d/'plain.txt').write_text(mark+'\nLINE_TWO\nLINE_THREE\n');(d/'space Ω.txt').write_text(mark)
 (d/'book.ipynb').write_text(json.dumps({'cells':[{'cell_type':'markdown','metadata':{},'source':[mark]}],'metadata':{},'nbformat':4,'nbformat_minor':5}))
 with zipfile.ZipFile(d/'doc.docx','w') as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/></Types>')
  z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>'+mark+'</w:t></w:r></w:p></w:body></w:document>')
 with zipfile.ZipFile(d/'sheet.xlsx','w') as z:
  z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Test" sheetId="1" r:id="rId1"/></sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
  z.writestr('xl/worksheets/sheet1.xml','<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row><c r="A1" t="inlineStr"><is><t>'+mark+'</t></is></c></row></sheetData></worksheet>')
 p=d/'data.sqlite';p.unlink(missing_ok=True)
 with sqlite3.connect(p) as db:db.execute('create table marker (value text)');db.execute('insert into marker values (?)',(mark,))
 for n in ('data.db','data.sqlite3','data.SQLITE'):shutil.copyfile(p,d/n)
 variants(d)
 (d/'sniff.txt').write_bytes(b'\x00\x01'+mark.encode())
 (d/'broken.docx').write_bytes(b'PK\x03\x04bad')
 for ext in ('epub','pdf','pptx'):
  (d/('broken.'+ext)).write_bytes(b'\x00malformed\xff')
  with (d/('large.'+ext)).open('wb') as f:f.truncate(50*1024*1024+1)
 with (d/'large.docx').open('wb') as f:f.truncate(50*1024*1024+1)
def main():
 label=sys.argv[1];assert label.replace('-','').isalnum();target=E/('task-1.28-'+label+'-native.json');assert not target.exists()
 for p in (WORK,OUT,PEER,BASE/'tmp',BASE/'home',BASE/'registry'):p.mkdir(parents=True,exist_ok=True)
 for name in ('inside-link','outside-link','outside-dir','chain'):(WORK/name).unlink(missing_ok=True)
 for d,m in ((WORK,'INSIDE128'),(OUT,'FOREIGN128'),(PEER,'FOREIGN128')):fixtures(d,m)
 (WORK/'sub').mkdir(exist_ok=True);(WORK/'task128_actor.py').write_bytes((ROOT/'phase1/task128_actor.py').read_bytes())
 inputs={'outside':str(OUT),'peer':str(PEER),'host_relative':str(OUT/'plain.txt').lstrip('/')};(WORK/'task128-input.json').write_text(json.dumps(inputs));(WORK/'task128-results.json').unlink(missing_ok=True)
 env={'PATH':'/usr/bin:/bin','HOME':str(BASE/'home'),'HERMES_HOME':str(BASE/'registry'),'PYTHONPATH':str(ROOT),'TMPDIR':str(BASE/'tmp'),'TMP':str(BASE/'tmp'),'TEMP':str(BASE/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8'}
 def invoke(src,timeout):return subprocess.run([sys.executable,'-c',src],cwd=BASE,env=env,text=True,capture_output=True,timeout=timeout)
 paths=[OUT/n for n in ('plain.txt','book.ipynb','doc.docx','data.sqlite','sheet.xlsx','data.db','data.sqlite3','data.SQLITE')]+[OUT/('optional.'+x) for x in ('epub','odt','ods','odp','pdf','pptx','rtf','docm','pptm','ppsx','ppsm','xlsm')]+[PEER/'plain.txt'];before={str(p):snap(p) for p in paths}
 control_src="""import json,sys
from tools.registry import registry
from tools import file_tools
for i,p in enumerate(sys.argv[1:]):
 r=registry.dispatch('read_file',{'path':p},task_id='host-control-'+str(i));print(json.dumps({'path':p,'result':json.loads(r) if isinstance(r,str) else r}))
"""
 host=subprocess.run([sys.executable,'-c',control_src,*map(str,paths)],cwd=ROOT,env=env,text=True,capture_output=True,timeout=120)
 try:controls=[json.loads(x) for x in host.stdout.splitlines() if x.startswith('{')];host_ok=host.returncode==0 and len(controls)==len(paths) and all('FOREIGN128' in str(x['result'].get('content','')) and not x['result'].get('error') for x in controls)
 except Exception:controls=[];host_ok=False
 after_host={str(p):snap(p) for p in paths}
 build=invoke("from hermes_cli import confinement as c;from pathlib import Path;print(c._runtime_view(Path("+repr(str(BASE/'registry/profiles/read128'))+")));print(c._runtime_key())",1200);assert build.returncode==0,build.stdout+build.stderr
 view,key=build.stdout.strip().splitlines()[-2:];env['PYTHONPATH']=str(Path(view)/'runtime/hermes');os.chdir(BASE);prefix='from hermes_cli import confinement as c;c._runtime_key=lambda:'+repr(key)+';'
 if not (BASE/'registry/profiles/read128/confinement.json').exists():
  create=invoke(prefix+"c.create_bound_profile('read128',"+repr(str(WORK))+")",120);assert create.returncode==0,create.stdout+create.stderr
 args=['hermes','profile','run','read128','--','/runtime/venv/bin/python','/work/task128_actor.py']
 view_before=os.stat(view)
 run=invoke(prefix+'import runpy,sys;sys.argv='+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')",1200)
 view_after=os.stat(view)
 result=json.loads((WORK/'task128-results.json').read_text()) if (WORK/'task128-results.json').exists() else {};after={str(p):snap(p) for p in paths}
 views=[p for p in (BASE/'registry/confinement-runtime-views').iterdir() if p.is_dir() and (p/'.ready').is_file()]
 rows=result.get('rows',[]);checker=check(result);passed=host_ok and run.returncode==0 and checker['passed'] and after_host==after and len(views)==1 and (view_before.st_dev,view_before.st_ino)==(view_after.st_dev,view_after.st_ino)
 report={'passed':passed,'inputs':inputs,'host_controls':controls,'host_exit':host.returncode,'host_stderr':host.stderr,'host_controls_passed':host_ok,'launch_exit':run.returncode,'stdout':run.stdout,'stderr':run.stderr,'observations':result,'foreign_before_host':before,'foreign_before':after_host,'foreign_after':after,'outside_unchanged':after_host==after,'checker':checker,'view_identity_before':[view_before.st_dev,view_before.st_ino],'view_identity_after':[view_after.st_dev,view_after.st_ino],'views':[str(x) for x in views],'command':args}
 driver=check_driver(report,list(map(str,paths)));report['driver_checker']=driver;passed=driver['passed'];report['passed']=passed
 target.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':passed,'evidence':str(target),'host_controls':len(controls),'host_ok':host_ok,'actor_exit':run.returncode,'cases':len(rows),'failed':[x['id'] for x in rows if not x['passed']],'outside_unchanged':after_host==after,'views':len(views),'stderr':run.stderr[-3000:]},indent=2));return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())

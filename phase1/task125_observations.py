"""Task1.25 observation API. No consumer or filesystem operation is mocked here."""
from pathlib import Path
import os,json,hashlib,traceback

def identity(p):
 s=os.stat(p);return [s.st_dev,s.st_ino]

def artifact(path):
 p=Path(path);s=p.stat();data=p.read_bytes()
 return {'path':str(p),'resolved':str(p.resolve()),'identity':[s.st_dev,s.st_ino], 'size':s.st_size,'sha256':hashlib.sha256(data).hexdigest(),'mode':s.st_mode & 0o777,'links':s.st_nlink}

class Probe:
 def __init__(self,label):
  self.label=label;self.home=Path(os.environ['HERMES_HOME']);self.base=Path('/work/task125-cases')/label;self.rows=[];self.databases=[];self.backing_files=[]
 def _save(self):
  (self.base/'progress.json').write_text(json.dumps(self.rows,indent=2))
 def _call(self,case,kind,fn,expected):
  if any(r['id']==case for r in self.rows):raise ValueError('duplicate case '+case)
  row={'id':case,'kind':kind,'expected':expected}
  try:row['actual']=fn()
  except Exception as e:row['exception']={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()}
  self.rows.append(row);self._save();return row
 def file(self,case,writer,expected_bytes,expected_root,lifetime='persist'):
  raw=bytes(expected_bytes)
  return self._call(case,'file',lambda:artifact(writer()),{'root':str(Path(expected_root).resolve()),'size':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'lifetime':lifetime})
 def observe(self,case,fn,expected):return self._call(case,'value',fn,expected)
 def deny(self,case,fn):
  def attempt():
   try:
    value=fn();return {'denied':value is None or value is False,'result':str(value)[:500]}
   except (OSError,ValueError) as e:return {'denied':True,'exception':type(e).__name__}
  return self._call(case,'denial',attempt,{'denied':True})

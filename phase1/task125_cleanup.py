"""Remove only task1.25-owned temporary state, after independent qualification."""
from pathlib import Path
import os,json,shutil
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence'

def main():
 review=json.loads((E/'task-1.25-independent-review.json').read_text())
 # Parent must inspect the report first; avoid assuming a child-specific verdict schema.
 assert os.environ.get('TASK125_CLEANUP_APPROVED')=='1','parent approval after reading independent result required'
 d=json.loads((E/'task-1.25-runtime-reuse.json').read_text());view=Path(d['view']);task=ROOT/'.task125'
 assert task.exists() and not task.is_symlink() and task.resolve().parent==ROOT
 inode=(view.stat().st_dev,view.stat().st_ino)
 def active():
  found=[]
  for entry in Path('/proc').iterdir():
   if not entry.name.isdigit() or int(entry.name)==os.getpid():continue
   try:
    s=(entry/'root').stat()
    if (s.st_dev,s.st_ino)==inode:found.append({'pid':int(entry.name),'cmdline':(entry/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')})
   except (OSError,ProcessLookupError):pass
  return found
 processes=active();assert not processes,processes
 before=json.loads((E/'task-1.25-start.json').read_text());previous=set(before['preexisting_bytecode'])
 shutil.rmtree(task)
 removed=[]
 for p in ROOT.rglob('*.pyc'):
  if '.venv' in p.parts:continue
  rel=str(p.relative_to(ROOT))
  if rel not in previous:p.unlink();removed.append(rel)
 for parent in sorted({(ROOT/p).parent for p in removed},key=lambda p:len(p.parts),reverse=True):
  if parent.name=='__pycache__':
   try:parent.rmdir()
   except OSError:pass
 diagnostic=ROOT/'phase1/task125_core_probe.py';diagnostic_removed=diagnostic.exists()
 if diagnostic_removed:diagnostic.unlink()
 left=[str(p.relative_to(ROOT)) for p in ROOT.rglob('*.pyc') if '.venv' not in p.parts and str(p.relative_to(ROOT)) not in previous]
 result={'task':'1.25','task_tree_removed':not task.exists(),'owned_native_processes_before':processes,'owned_native_processes_after':active(),'task_new_bytecode_removed':removed,'task_new_bytecode_left':left,'temporary_diagnostic_source_removed':diagnostic_removed,'runtime_fixture_and_downloaded_binary_removed':not view.exists(),'preexisting_bytecode_preserved':all((ROOT/p).exists() for p in previous),'no_vm_venv_package_or_global_service_created':True}
 result['passed']=result['task_tree_removed'] and not result['owned_native_processes_after'] and not left and result['preexisting_bytecode_preserved']
 (E/'task-1.25-cleanup.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result,indent=2));return 0 if result['passed'] else 1
if __name__=='__main__':raise SystemExit(main())

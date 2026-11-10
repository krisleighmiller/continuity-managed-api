"""Refresh the one manager-owned public view after a measured native source edit."""
from pathlib import Path
import argparse,fcntl,hashlib,json,subprocess,os
from hermes_cli import confinement as c
CACHE=Path('/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views')
def main():
 p=argparse.ArgumentParser();p.add_argument('--receipt',type=Path,required=True);args=p.parse_args();assert not args.receipt.exists()
 with (CACHE/'.build.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  assert 'bwrap' not in subprocess.check_output(['ps','-eo','comm'],text=True).splitlines(),'active runtime use'
  views=[p for p in CACHE.iterdir() if p.is_dir() and not p.is_symlink() and (p/'.ready').is_file()]
  assert len(views)==1,views
  view=views[0];oldkey=view.name;inode=view.stat().st_ino;ready=json.loads((view/'.ready').read_text());changes=[];count=0
  for source,rel in c._runtime_sources():
   target=view/'runtime/hermes'/rel;assert target.is_file(),rel;count+=1
   if target.read_bytes()!=source.read_bytes():changes.append(rel)
  assert changes==['hermes_cli/confinement.py'],changes
  target=view/'runtime/hermes/hermes_cli/confinement.py';target.chmod(0o644);target.write_bytes(Path('hermes_cli/confinement.py').read_bytes());target.chmod(0o444)
  aliases=[]
  # Only metadata links to already-materialized public directories; no new
  # runtime, package install, byte copying, private target or host directory bind.
  for source,name in c._runtime_files():
   if not source.is_symlink() or not source.is_dir():continue
   link=os.readlink(source)
   target_name=os.path.normpath(link if link.startswith('/') else os.path.join(os.path.dirname(name),link))
   if not target_name.startswith('/usr/'):continue
   target=view/target_name.lstrip('/');alias=view/name.lstrip('/')
   if target.is_dir() and not alias.exists() and not alias.is_symlink():
    alias.parent.mkdir(parents=True,exist_ok=True);alias.symlink_to(target_name)
    aliases.append({'alias':name,'target':target_name,'source_link':link,'source':str(source),'basis':'package-owned directory link; public target bytes already in this one view'})
  key=c._runtime_key();dest=CACHE/key;assert dest!=view and not dest.exists()
  # Destination is an empty mountpoint, not host kernel-module data.
  (view/'usr/lib/modules').mkdir(parents=True,exist_ok=True)
  ready.update(key=key,recipe='source-content-v2',migration_from=oldkey)
  (view/'.ready').write_text(json.dumps(ready)+'\n');view.rename(dest)
  result={'previous_key':oldkey,'key':key,'view':str(dest),'same_view_inode':inode,'application_sources_compared':count,'changed_sources':changes,'public_directory_aliases_added':aliases,'rebuilt_or_installed_runtime':False,'old_receipts_historical':True}
  args.receipt.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()

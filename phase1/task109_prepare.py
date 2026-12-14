"""Prepare one task-owned copy of the existing shared public runtime for row 1.09.

The source checkout cannot itself be W, by design. Stage the same application
bytes in this task-owned view so native W fixtures can stay inside the checkout
without weakening the trusted-source overlap check. Never install dependencies
or create a Python environment. Run once, then reuse it for all native cases.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from hermes_cli import confinement as c

ROOT=Path(__file__).resolve().parents[1]
RECEIPT=ROOT/'phase1/evidence/task-1.09-runtime-reuse.json'

def prepare(base,shared_cache):
    base=base.absolute()
    # Adapted 2026-11-17 for the current admission contract: bound roots under
    # the checkout overlap trusted admission/runtime input and are refused, so
    # the fixture tree must live OUTSIDE the checkout.
    if base.is_relative_to(ROOT):
        raise ValueError('fixture root must be outside the checkout: bound roots under '
                         'the checkout overlap trusted admission input and are refused')
    key=c._runtime_key()
    if RECEIPT.exists():
        prior=json.loads(RECEIPT.read_text())
        if Path(prior['view']).is_dir():
            if prior['key']!=key or Path(prior['registry']).parent!=base:
                raise ValueError('prepared source identity changed; refresh the one task view before retesting')
            return prior
    if base.exists():raise ValueError('refusing to overwrite an existing fixture tree')
    views=[p for p in shared_cache.iterdir() if p.is_dir() and not p.is_symlink() and (p/'.ready').is_file()]
    if len(views)!=1:raise ValueError('expected exactly one ready shared public view')
    if shutil.disk_usage(ROOT).free<2400000000:raise ValueError('insufficient task-local copy space')
    base.mkdir(parents=True)
    registry=base/'registry';registry.mkdir();(base/'home').mkdir();(base/'work').mkdir()
    cache=registry/'confinement-runtime-views';cache.mkdir();view=cache/key
    try:
        subprocess.run(['cp','--reflink=auto','--sparse=always','-a',str(views[0]),str(view)],check=True)
        changes=[]
        for source,rel in c._runtime_sources():
            target=view/'runtime/hermes'/rel
            if not target.is_file() or target.read_bytes()!=source.read_bytes():
                changes.append(rel);target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists():target.unlink()
                target.write_bytes(source.read_bytes())
                target.chmod(0o555 if source.stat().st_mode&0o111 else 0o444)
        ready=view/'.ready';ready.unlink()
        ready.write_text(json.dumps({'key':key,'task':'1.09','reused_shared_runtime':str(views[0])})+'\n')
        result={'view':str(view),'key':key,'installation':str(view/'runtime/hermes'),
                'registry':str(registry),'work':str(base/'work'),'source_updates':changes,
                'new_vm':False,'new_python_environment':False,'new_dependency_install':False,'public_view_copies':1}
        RECEIPT.write_text(json.dumps(result,indent=2)+'\n')
        return result
    except BaseException:
        shutil.rmtree(base)
        raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('/home/proof/.task109native'))
    p.add_argument('--shared-cache',type=Path,default=Path.home()/'.cache/continuity-phase1-manager/registry/confinement-runtime-views')
    args=p.parse_args();print(json.dumps(prepare(args.root,args.shared_cache),indent=2))

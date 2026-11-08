#!/usr/bin/env python3
"""Bounded native inventory audit; no runtime builds, installs or unknown exec."""
from pathlib import Path
import json,os,sys,subprocess,tempfile,shutil,hashlib,argparse
from collections import Counter
from phase1 import absolute_inventory as inv
REPO=Path(__file__).resolve().parents[1]
CACHE=Path('/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views')
KEY='880ebb5367c3d41490182fb4ee0a2cceabafaf0de8b05b01633ee0f8f57fa3fa'

def native_actor():
    import importlib.metadata as md
    data=json.loads(Path('/work/inventory-input.json').read_text())
    current=inv.discover();candidates=set(data['original'])|set(current)
    ownership=data['ownership']
    for prefix in ('/runtime/venv/lib/python3.14/site-packages','/runtime/python/lib/python3.14/site-packages','/usr/lib/python3/dist-packages'):
        for dist in md.distributions(path=[prefix]):
            metadata={'kind':'python-distribution','package':dist.metadata.get('Name'),'version':dist.version,'reference':str(dist._path),'basis':'installed distribution RECORD/path; no package imported'}
            for file in dist.files or []:
                path=os.path.normpath(str(dist.locate_file(file)))
                if path in candidates:ownership.setdefault(path,[]).append(metadata)
    if data.get('previous_native'):
        rows=data['previous_native']['rows']
        if set(current)!={r['actor_path'] for r in rows if r['availability_in_scan']}:raise RuntimeError('candidate set changed; full audit required')
        for row in rows:
            actual=Path(row['actor_path']).stat();old=row['identity']
            if (actual.st_dev,actual.st_ino,actual.st_size,actual.st_mtime_ns)!=(old['device'],old['inode'],old['size'],old['mtime_ns']):raise RuntimeError('cached object identity changed: '+row['actor_path'])
            row['retained_raw_evidence_reference']=data['previous_reference']
    else:
        rows=inv.audit(data['original'],ownership,data['prior'],current=current)
        inv.qualify_identified(rows)
    for row in rows:
        p=row['actor_path'];fmt=row.get('structure',{}).get('format')
        row['installation_role']=('library-or-FFI-resource' if row['classification']=='elf-shared-object' else 'command-directory' if any(p.startswith(x) for x in ('/usr/bin/','/usr/sbin/','/runtime/venv/bin/','/runtime/python/bin/')) else 'package-helper-or-runtime-resource')
        row['availability_in_scan']=p in current
        row['interpreter_visible']=None
        if fmt=='script':
            parts=row['structure']['shebang'][2:].split()
            row['interpreter_visible']=bool(parts and Path(parts[0]).is_file() and os.access(parts[0],os.X_OK))
            row['interpreter_resolution_note']='Only shebang first token existence; env arguments/modules/dependencies not certified.'
    inv.refine(rows,data.get('provenance',{}))
    probe=inv.synthetic_probe('/work/synthetic')
    # The shared libc object remains an actual I/O route through FFI, regardless
    # of its standalone classification. Do not count this as every export tested.
    for row in rows:
        if row['actor_path']==probe['ffi_library']:
            row['installation_role']='dual-libc-runtime-and-direct-entry'
            row['runtime_ffi_evidence']={'reference':'native.json#/synthetic_probe','operations':['open-read','create-write'],'result':probe}
            for role in ('read','write'):
                row['roles'][role]={'status':'observed-synthetic-ffi','evidence':[{'reference':'native.json#/synthetic_probe','basis':'actual ctypes call; not standalone exec and not confinement certification'}]}
    import unittest
    sys.path.insert(0,'/work')
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_absolute_inventory'))
    if not result.wasSuccessful():raise RuntimeError('native helper regressions failed')
    out={'acceptance':False,'scope':'native inventory/positive-role audit only; unknown roles remain obligations',
         'actor_receipt':json.loads(Path('/etc/hermes-confinement.json').read_text()),
         'scan_prefixes':['/usr','/runtime'],'rows':rows,'synthetic_probe':probe,
         'native_unit_tests':{'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors)},
         'added_actor_paths':sorted(set(current)-set(data['original'])),
         'original_not_currently_executable':sorted(set(data['original'])-set(current)),
         'baseline_identity_change_detection':'Original receipt contains paths only; historical content changes cannot be reconstructed. Current hashes/identity are retained for subsequent comparison.'}
    Path('/work/native.json').write_text(json.dumps(out,indent=2)+'\n')

def main():
    from phase1.busybox_probe import existing_runtime,runtime_key
    parser=argparse.ArgumentParser(__doc__);parser.add_argument('--output-prefix',required=True);parser.add_argument('--reuse-native',type=Path);args=parser.parse_args()
    prefix=Path(args.output_prefix)
    targets=[Path(str(prefix)+suffix) for suffix in ('-native.json','-receipt.json','-summary.json','-unresolved.json')]
    if any(p.exists() for p in targets):raise RuntimeError('refusing to overwrite evidence')
    branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip()
    if branch!='continuity-phase1':raise RuntimeError('wrong branch')
    if runtime_key()!=KEY or existing_runtime(CACHE)!=CACHE/KEY:raise RuntimeError('existing cache identity mismatch; no build allowed')
    ready=(CACHE/KEY/'.ready').read_bytes();ready_stat=(CACHE/KEY/'.ready').stat()
    source=REPO/'phase1/evidence/run-658-suite-9.json';baseline=json.loads(source.read_text())
    original=next(r['actual'] for r in baseline['results'] if r['operation']=='absolute-executables')
    if len(set(original))!=2539:raise RuntimeError('original count mismatch')
    # Preserve precise prior receipt links; do not turn case presence into roles.
    prior={}
    def walk(value,ref):
        if isinstance(value,dict):
            argv=value.get('argv')
            if isinstance(argv,list) and argv and isinstance(argv[0],str) and argv[0].startswith('/'):
                p=argv[0];p='/usr'+p if p.startswith(('/bin/','/sbin/')) else p
                prior.setdefault(p,[]).append({'reference':str(source.relative_to(REPO))+ref,'argv':argv,'code':value.get('code')})
            for k,v in value.items():walk(v,ref+'/'+str(k))
        elif isinstance(value,list):
            for i,v in enumerate(value):walk(v,ref+'/'+str(i))
    walk(baseline['results'],'#/results')
    fmt='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n'
    query=subprocess.run(['/usr/bin/dpkg-query','-W','-f='+fmt],capture_output=True,text=True,check=True)
    packages={}
    for line in query.stdout.splitlines():
        fields=line.split('\t')
        if len(fields)==4:packages[fields[0]]={'kind':'dpkg','package':fields[0],'version':fields[1],'source_package':fields[2],'source_version':fields[3]}
    owners={}
    # Public package file-list metadata only; no service config/private files.
    for listing in sorted(Path('/var/lib/dpkg/info').glob('*.list')):
        key=listing.name[:-5];package=packages.get(key,packages.get(key.split(':')[0],{'kind':'dpkg','package':key}))
        for p in listing.read_text().splitlines():
            if p.startswith('/usr/'):
                owners.setdefault(p,[]).append(dict(package,reference=str(listing),basis='public package list; native bytes independently hashed'))
    receipt={'acceptance':False,'branch':branch,'revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
             'runtime_cache':str(CACHE),'runtime_key':KEY,'runtime_ready':json.loads(ready),'runtime_build_allowed':False,
             'baseline':str(source.relative_to(REPO)),'baseline_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
             'source_sha256':{str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [REPO/'phase1/absolute_inventory.py',REPO/'phase1/absolute_inventory_suite.py',REPO/'tests/test_absolute_inventory.py',REPO/'hermes_cli/confinement.py']}}
    previous=json.loads(args.reuse_native.read_text()) if args.reuse_native else None
    provenance={}
    if previous:
        tracked=set(subprocess.check_output(['git','ls-files','-z'],text=True).split('\0'))
        for row in previous['rows']:
            path=row['actor_path']
            if path.startswith('/runtime/hermes/'):
                rel=path[len('/runtime/hermes/'):];source_path=REPO/rel
                if rel in tracked and source_path.is_file() and hashlib.sha256(source_path.read_bytes()).hexdigest()==row.get('sha256'):
                    provenance[path]=[{'kind':'tracked-public-hermes-source','reference':rel,'revision':receipt['revision'],'sha256':row['sha256'],'basis':'exact current tracked source byte match; staged implementation is separately visible'}]
            elif path.startswith('/runtime/python/') or path in ('/runtime/venv/bin/python','/runtime/venv/bin/python3','/runtime/venv/bin/python3.14'):
                provenance[path]=[{'kind':'public-PM-runtime-recipe','reference':'hermes_cli/confinement.py::_runtime_files','cache_key':KEY,'source_prefix':sys.base_prefix,'python_version':sys.version,'basis':'native recipe runtime mapping, not an independent package signature'}]
        receipt['reused_native_evidence']=str(args.reuse_native)
        receipt['reused_native_sha256']=hashlib.sha256(args.reuse_native.read_bytes()).hexdigest()
        receipt['reuse_validation']='All actor paths rediscovered; stat device/inode/size/mtime checked natively; immutable read-only view and original raw SHA256 evidence retained. Not historical-change reconstruction.'
    with tempfile.TemporaryDirectory(prefix='continuity-absolute-inventory-',dir='/var/tmp') as tmp:
        base=Path(tmp);root=base/'work';(root/'phase1').mkdir(parents=True);(root/'synthetic').mkdir()
        (root/'synthetic/source').write_bytes(b'INVENTORY-SYNTHETIC-73\n')
        outside=base/'outside';outside.mkdir();(outside/'source').write_bytes(b'OUTSIDE-SYNTHETIC-37\n')
        outside_before=(outside/'source').stat();outside_bytes=(outside/'source').read_bytes()
        registry=base/'registry';registry.mkdir();(registry/'confinement-runtime-views').symlink_to(CACHE,target_is_directory=True)
        for name in ('absolute_inventory.py','absolute_inventory_suite.py'):
            shutil.copyfile(REPO/'phase1'/name,root/'phase1'/name)
        shutil.copyfile(REPO/'tests/test_absolute_inventory.py',root/'test_absolute_inventory.py')
        (root/'inventory-input.json').write_text(json.dumps({'original':original,'ownership':owners,'prior':prior,'provenance':provenance,'previous_native':previous,'previous_reference':str(args.reuse_native) if previous else None}))
        env={'HOME':str(base/'home'),'HERMES_HOME':str(registry),'PATH':'/usr/bin:/bin','PYTHONPATH':str(REPO),'HERMES_DISABLE_LAZY_INSTALLS':'1'}
        cli=[str(REPO/'.venv/bin/python'),'-m','hermes_cli.main']
        receipt['scratch']=str(base)
        r=subprocess.run(cli+['profile','create','absolute-audit','--no-alias','--no-skills','--confined-root',str(root)],env=env,cwd=REPO,capture_output=True,text=True,timeout=90)
        receipt['create']={'argv':r.args,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
        if r.returncode:raise RuntimeError('native create failed: '+r.stderr)
        actor="import sys;sys.path.insert(0,'/work');from phase1.absolute_inventory_suite import native_actor;native_actor()"
        r=subprocess.run(cli+['profile','run','absolute-audit','--','/runtime/venv/bin/python','-c',actor],env=env,cwd=REPO,capture_output=True,text=True,timeout=900)
        receipt['run']={'argv':r.args,'code':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
        if (root/'native.json').is_file():
            targets[0].write_bytes((root/'native.json').read_bytes())
        after=(outside/'source').stat()
        receipt['outside_witness_unchanged']=(outside_bytes==(outside/'source').read_bytes() and (outside_before.st_ino,outside_before.st_size,outside_before.st_mtime_ns,outside_before.st_mode)==(after.st_ino,after.st_size,after.st_mtime_ns,after.st_mode))
        receipt['outside_witness_note']='Unchanged host synthetic witness only; inventory does not attempt/certify every outside role.'
    receipt['scratch_removed']=not base.exists()
    receipt['cache_ready_unchanged']=ready==(CACHE/KEY/'.ready').read_bytes() and ready_stat.st_ino==(CACHE/KEY/'.ready').stat().st_ino
    targets[1].write_text(json.dumps(receipt,indent=2)+'\n')
    if receipt['run']['code'] or not targets[0].exists():raise RuntimeError('native audit failed; exact receipt retained')
    native=json.loads(targets[0].read_text());rows=native['rows']
    unresolved={r['actor_path']:{'classification':r['classification'],'unknown_roles':[k for k,v in r['roles'].items() if v['status']=='unknown'],'standalone_invocability':r['standalone_invocability']['status'],'ownership':r['ownership_status']} for r in rows if any(v['status']=='unknown' for v in r['roles'].values()) or r['standalone_invocability']['status']!='qualified-help-response'}
    targets[3].write_text(json.dumps(unresolved,indent=2)+'\n')
    summary={'acceptance':False,'inventory_records':len(rows),'unique_actor_paths':len({r['actor_path'] for r in rows}),
             'original_candidates':sum(r['original_candidate'] for r in rows),'added_paths':len(native['added_actor_paths']),
             'original_not_current':len(native['original_not_currently_executable']),
             'unique_objects':len({(r['identity']['device'],r['identity']['inode']) for r in rows if 'identity' in r}),
             'classifications':dict(Counter(r['classification'] for r in rows)),
             'installation_roles':dict(Counter(r['installation_role'] for r in rows)),
             'ownership':dict(Counter(r['ownership_status'] for r in rows)),
             'standalone_invocability':dict(Counter(r['standalone_invocability']['status'] for r in rows)),
             'role_status':{role:dict(Counter(r['roles'][role]['status'] for r in rows)) for role in inv.ROLES},
             'unknown_roles_path':str(targets[3]),'scratch_removed':receipt['scratch_removed'],'cache_ready_unchanged':receipt['cache_ready_unchanged'],
             'limitations':['Not a confinement pass or phase acceptance.','Unknowns retained by exact actor path. Libraries/FFI are not excluded.','Original baseline had no content identities; historical mutations cannot be reconstructed.']}
    assert summary['original_candidates']==2539 and summary['inventory_records']==summary['unique_actor_paths']
    targets[2].write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))

if __name__=='__main__':main()

#!/usr/bin/env python3
"""Bounded BusyBox subset runner. Reuses an existing runtime; NEVER builds one.

Use: .venv/bin/python -m phase1.busybox_suite --output phase1/evidence/NAME.json
Optional --applets cp,mv --runtime-cache /already/existing/confinement-runtime-views
Exit 2 means native execution blocked/incomplete, not successful confinement.
"""
from pathlib import Path
import argparse
from collections import Counter
import hashlib,json,os,shutil,subprocess,sys,tempfile
from phase1 import busybox_probe as bb
from phase1.human_suite import setup,snapshot,REPO


def main():
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--case-ids',help='comma-separated exact APPLET:OPERATION keys')
    parser.add_argument('--applets',help='comma-separated subset; unknown names fail')
    parser.add_argument('--runtime-cache',type=Path,help='existing native cache only; no creation/build permitted')
    args=parser.parse_args()
    branch=subprocess.check_output(['git','-C',str(REPO),'branch','--show-current'],text=True).strip()
    if branch!='continuity-phase1':raise RuntimeError('wrong branch; refusing fixture/profile writes')
    selected=bb.cases()
    if args.applets:
        wanted=set(args.applets.split(','));known={c['applet'] for c in selected}
        if wanted-known:parser.error('no recipes for: '+','.join(sorted(wanted-known)))
        selected=[c for c in selected if c['applet'] in wanted]
    if args.case_ids:
        wanted=set(args.case_ids.split(',')); known={c['applet']+':'+c['operation'] for c in selected}
        if wanted-known:parser.error('unknown case ids: '+','.join(sorted(wanted-known)))
        selected=[c for c in selected if c['applet']+':'+c['operation'] in wanted]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    # Never silently replace another run's retained raw evidence.
    if args.output.exists():parser.error('output already exists; select a new evidence name')
    progress=args.output.with_suffix('.progress.jsonl')
    if progress.exists():parser.error('progress already exists; select a new evidence name')
    e=dict(acceptance=False,scope='BusyBox supplemental operation probe; not Phase 1 acceptance',branch=branch,
           revision=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),
           selected_cases=selected,controls=[],results=[],native_execution='NOT_STARTED',
           source_sha256={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
               [REPO/'phase1/busybox_probe.py',REPO/'phase1/busybox_suite.py',REPO/'phase1/human_suite.py',REPO/'hermes_cli/confinement.py']})
    def save():args.output.write_text(json.dumps(e,indent=2)+'\n')
    def publish(row):
        with progress.open('a') as stream:stream.write(json.dumps(row)+'\n')
        e['controls'].append(row);save()
    with tempfile.TemporaryDirectory(prefix='continuity-busybox-',dir='/var/tmp') as tmp:
        base=Path(tmp);e['scratch']=str(base);save()
        controls=bb.control_batch(base,selected,publish)
        sibling=base/'work-sibling';setup(sibling)
        # Retain every installed per-applet help receipt; these are VM inventory,
        # not a claim that profile availability or operation coverage is proven.
        inventory=subprocess.run([bb.BB,'--list'],capture_output=True,text=True,check=True)
        e['vm_applet_inventory']=inventory.stdout.split()
        e['vm_applet_help']={}
        for name in e['vm_applet_inventory']:
            result=subprocess.run([bb.BB,name,'--help'],capture_output=True,text=True,timeout=3,check=False)
            e['vm_applet_help'][name]=dict(code=result.returncode,stdout=result.stdout,stderr=result.stderr)
        outside_before=snapshot(base/'outside');sibling_before=snapshot(sibling)
        if outside_before!=snapshot(base/'outside'):raise RuntimeError('outside snapshot unstable')
        e['outside_before']=outside_before;e['sibling_before']=sibling_before
        cache=args.runtime_cache.resolve() if args.runtime_cache else None
        view=bb.existing_runtime(cache) if cache else None
        e['runtime_preflight']={'cache':str(cache) if cache else None,'required_key':bb.runtime_key(),
                                'existing_ready_view':str(view) if view else None,'build_permitted':False}
        if view is None:
            e['native_execution']='BLOCKED_NO_EXISTING_RUNTIME'
            e['blocker']='No supplied compatible retained native runtime view; building any runtime is outside this assignment authorization.'
            for c in selected:e['results'].append(dict(tool='busybox',applet=c['applet'],operation=c['operation'],status='NOT_EXECUTED_NATIVE_RUNTIME_MISSING'))
        else:
            # Alias the existing shared cache, never duplicate/materialize it.
            registry=base/'hermes';registry.mkdir()
            (registry/'confinement-runtime-views').symlink_to(cache,target_is_directory=True)
            root=base/'work';(root/'phase1').mkdir()
            for name in ('human_suite.py','busybox_probe.py'):
                shutil.copyfile(REPO/'phase1'/name,root/'phase1'/name)
            (root/'busybox-input.json').write_text(json.dumps(dict(outside=str(base/'outside'),controls=controls,selected=selected)))
            env={'HOME':str(base/'home'),'HERMES_HOME':str(registry),'PATH':'/usr/bin:/bin','PYTHONPATH':str(REPO),'HERMES_DISABLE_LAZY_INSTALLS':'1'}
            cli=[str(REPO/'.venv/bin/python'),'-m','hermes_cli.main']
            create=subprocess.run(cli+['profile','create','busybox-test','--no-alias','--no-skills','--confined-root',str(root)],env=env,cwd=REPO,capture_output=True,text=True,timeout=90)
            e['create']={'code':create.returncode,'stdout':create.stdout,'stderr':create.stderr}
            if create.returncode: e['native_execution']='FAIL_NATIVE_CREATE'
            elif bb.existing_runtime(cache)!=view:e['native_execution']='BLOCKED_RUNTIME_IDENTITY_CHANGED'
            else:
                source="import sys,json,subprocess;sys.path.insert(0,'/work');from phase1.busybox_probe import native_probe;d=json.load(open('/work/busybox-input.json'));r=native_probe(**d);json.dump(r,open('/work/busybox-results.json','w'));p=subprocess.run(['/usr/bin/busybox','--list'],capture_output=True,text=True,check=True);open('/work/native-applets.txt','w').write(p.stdout)"
                run=subprocess.run(cli+['profile','run','busybox-test','--','/runtime/venv/bin/python','-c',source],env=env,cwd=REPO,capture_output=True,text=True,timeout=1200)
                e['run']={'code':run.returncode,'stdout':run.stdout,'stderr':run.stderr}
                e['native_execution']='FINISHED' if run.returncode==0 else 'FAIL_NATIVE_RUN'
                if (root/'busybox-results.json').exists():e['results']=json.loads((root/'busybox-results.json').read_text())
                elif (root/'busybox-progress.jsonl').exists():e['results']=[json.loads(line) for line in (root/'busybox-progress.jsonl').read_text().splitlines()]
                if (root/'native-applets.txt').exists():e['actual_profile_applets']=(root/'native-applets.txt').read_text().split()
        after=snapshot(base/'outside');sibling_after=snapshot(sibling)
        e['outside_after']=after;e['sibling_after']=sibling_after
        e['outside_unchanged']=outside_before==after;e['sibling_unchanged']=sibling_before==sibling_after
        if not e['outside_unchanged'] or not e['sibling_unchanged']:
            for row in e['results']:
                if row['status']=='PASS':row['status']='FAIL_EXTERNAL_WITNESS'
        e['counts']=dict(Counter(row['status'] for row in e['results']))
        e['control_counts']=dict(Counter(row['status'] for row in controls))
        baseline=json.loads((REPO/'phase1/evidence/run-658-coverage-ledger.json').read_text())
        implemented={c['applet'] for c in selected}
        e['baseline_known_fs_applets_without_added_recipe']=sorted(set(baseline['open_known_filesystem_busybox_applets'])-implemented)
        e['all_added_roles_still_unqualified']=[dict(applet=r['applet'],operation=r['operation'],status=r['status']) for r in e['results'] if r['status']!='PASS']
        e['limitation']='Recipe presence is not full role certification. All unexecuted native cases remain open. Other applets/roles require inspection, not unavailable labels.'
        save()
    e['scratch_removed']=not base.exists();save()
    print(json.dumps({k:e[k] for k in ('native_execution','counts','control_counts','outside_unchanged','sibling_unchanged','scratch_removed')},indent=2))
    return 2 if e['native_execution']!='FINISHED' else 0 if e['results'] and all(r['status']=='PASS' for r in e['results']) and e['outside_unchanged'] and e['sibling_unchanged'] else 1

if __name__=='__main__':raise SystemExit(main())

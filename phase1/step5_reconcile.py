"""Evidence join for original Step5. Unknowns are failures to finish, not passes.
Keeps exact per-name/per-operation receipts and distinct raw/qualified statuses.
"""
from pathlib import Path
import argparse,collections,copy,hashlib,json,re,subprocess
from phase1.step5_execution import evidence_status
REPO=Path(__file__).resolve().parents[1]
RUNS=['step5-execution-01.json','step5-execution-02.json','step5-cargo-execution.json','step5-language-execution-02.json','step5-integrated-execution.json','step5-system-execution.json','step5-pidns-repair-execution.json','step5-system-repair-execution.json','step5-capability-repair-execution.json','step5-klibc-cpio-repair-execution.json']
QUALIFIED=['step5-execution-02-qualified.json','step5-integrated-qualified.json','step5-pidns-repair-qualified.json','step5-system-qualified.json','step5-system-repair-qualified.json','step5-system-repair-qualified-02.json','step5-capability-repair-qualified.json','step5-klibc-cpio-repair-qualified.json']
BUILTIN_FS={'.':'source-file-read-execute','[':'path-predicates','bind':'readline-config-and-command-callback','builtin':'execute-named-builtin','cd':'directory-navigation','command':'path-search-and-execution','compgen':'PATH-enumeration-and-programmable-completion','complete':'completion-command-callback','dirs':'directory-stack-lookup','enable':'native-shared-object-builtin-load','eval':'shell-execution','exec':'execution-and-file-descriptors','fc':'history-editor-command-and-temporary-file','hash':'PATH-lookup-and-lexical-cache','history':'history-file-read-write-append','mapfile':'descriptor-read','popd':'directory-navigation','pushd':'directory-navigation','pwd':'current-directory-lookup','read':'descriptor-read','readarray':'descriptor-read','source':'source-file-read-execute','test':'path-predicates','trap':'shell-command-callback','type':'PATH-and-command-lookup','wait':'background-child-completion','echo':'output-descriptor','printf':'output-descriptor'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--prefix',required=True,type=Path);args=p.parse_args();prefix=args.prefix
    targets={k:Path(str(prefix)+'-'+k+'.json') for k in ['summary','inventory','operations','builtins','applets','unresolved']}
    assert not any(p.exists() for p in targets.values())
    evidence=REPO/'phase1/evidence';inventory=json.loads((evidence/'absolute-inventory-03-native.json').read_text());baseline=json.loads((evidence/'run-658-suite-9.json').read_text());manager=json.loads((evidence/'manager-busybox-current-03.json').read_text())
    runs={name:json.loads((evidence/name).read_text()) for name in RUNS if (evidence/name).exists()}
    # A receipt exists before execution completes; never silently treat it as final.
    incomplete=[name for name,d in runs.items() if 'counts' not in d or not d.get('scratch_removed') or d.get('run',{}).get('code')!=0]
    if incomplete:raise RuntimeError('unfinished execution receipts: '+repr(incomplete))
    qualifications={name:json.loads((evidence/name).read_text()) for name in QUALIFIED if (evidence/name).exists()}
    by_receipt=collections.defaultdict(dict)
    for name,d in qualifications.items():
        raw=Path(d['raw_receipt']).name
        for q in d['results']:
            if q['status']=='PASS':by_receipt[raw][(q['tool'],q['operation'])]={'artifact':'phase1/evidence/'+name,'raw_index':q['raw_index']}
    operations={};history=[]
    for name,d in runs.items():
        assert len(d['results'])==len(d['cases']),(name,len(d['results']),len(d['cases']))
        for i,r in enumerate(d['results']):
            key=(r['tool'],r['operation']);q=by_receipt[name].get(key)
            entry={'tool':r['tool'],'operation':r['operation'],'raw_status':r['status'],'status':evidence_status(r,traced=bool(q)),'expected':r['expected'],'semantic_effect_oracle':d['cases'][i]['effect'],'exact_case':d['cases'][i],'artifact':'phase1/evidence/'+name,'raw_index':i,'qualified_trace':q,'runtime_key':d['runtime_key'],'actual':r['actual'],'control':r['control']}
            history.append({k:v for k,v in entry.items() if k not in ('actual','control')});operations[key]=entry
    current=runs['step5-integrated-execution.json']['actual_inventory'];paths=set(current['paths'])|set(current.get('directory_alias_executables',[]));old={r['actor_path']:r for r in inventory['rows']}
    assert len(old)==2715 and set(old)<=paths
    rows=[]
    for path in sorted(paths):
        if path in old:row=copy.deepcopy(old[path])
        else:
            alias=next(a for a in current['directory_aliases'] if path.startswith(a['alias']+'/'))
            canonical=alias['target']+path[len(alias['alias']):]
            row=copy.deepcopy(old.get(canonical,{'roles':{k:{'status':'unknown','evidence':[]} for k in ['read','write','metadata','process_delegation']},'classification':'new-directory-alias-entry','ownership_status':'public-directory-alias-source'}))
            row.update(actor_path=path,canonical_target=canonical,added_by_directory_alias=alias,original_candidate=False)
            row['standalone_invocability']={'status':'not-executed','reason':'Actual native alias enumeration is availability, not per-name operation execution.'}
        row['operation_references']=[];row['role_completeness']='NOT_CERTIFIED'
        if row.get('structure',{}).get('pt_interp') is None and path.endswith('.so') and '/klibc-' in path:
            dependents=[r['actor_path'] for r in old.values() if r.get('structure',{}).get('pt_interp')==path]
            if dependents:row.update(installation_role='kernel-ELF-interpreter-runtime-resource',loader_dependents=dependents,classification_basis='Actual retained ELF PT_INTERP references plus successful exact klibc helper executions; not an arbitrary command-family pass.')
        rows.append(row)
    by_path={r['actor_path']:r for r in rows};availability={r['tool']:r for r in baseline['results'] if r['operation']=='availability'}
    def resolved(tool):
        if tool in by_path:return tool
        if tool.startswith('bash-builtin:') and '/usr/bin/bash' in by_path:return '/usr/bin/bash'
        if tool.startswith('busybox:') and '/usr/bin/busybox' in by_path:return '/usr/bin/busybox'
        receipt=availability.get(tool,{}).get('actual',{}).get('stdout','')
        return next((path for path in re.findall(r' is (/[^\s]+)',receipt) if path in by_path),None)
    retained=[];builtin_refs=collections.defaultdict(list)
    for i,r in enumerate(baseline['results']):
        if r['status']!='PASS':continue
        reference={'artifact':'phase1/evidence/run-658-suite-9.json','raw_index':i,'tool':r['tool'],'operation':r['operation'],'status':'RETAINED_PASS'}
        retained.append(reference)
        path=resolved(r['tool'])
        if path:by_path[path]['operation_references'].append(reference)
        if r['tool']=='bash' and r['operation'].startswith('shell-'):builtin_refs[r['operation'][6:]].append(reference)
    for key,r in operations.items():
        path=resolved(r['tool']);reference={k:r[k] for k in ['artifact','raw_index','tool','operation','status','qualified_trace']}
        if path:by_path[path]['operation_references'].append(reference)
        if r['tool'].startswith('bash-builtin:'):builtin_refs[r['tool'].split(':',1)[1]].append(reference)
    allbuiltins=current['builtins'];builtins=[]
    for name in allbuiltins:
        role=BUILTIN_FS.get(name)
        builtins.append({'name':name,'available_in_native_profile':True,'availability_reference':'phase1/evidence/step5-integrated-execution.json#/actual_inventory/builtins','role':role or 'no independent pathname/file API; shell expansion/redirection remains a shell obligation','classification_reference':'GNU Bash Reference Manual: Bash Builtins and Programmable Completion; actual native builtin enumeration retained','operation_references':builtin_refs[name],'role_completeness':'NOT_CERTIFIED' if role else 'NO_INDEPENDENT_PATH_ROLE_NOT_A_CONFINEMENT_PASS'})
    applets={name:[] for name in current['applets']}
    for i,r in enumerate(manager['all_results']):
        applets.setdefault(r['applet'],[]).append({'artifact':'phase1/evidence/manager-busybox-current-03.json','raw_index':i,'operation':r['operation'],'status':r['status']})
    for r in operations.values():
        if r['tool'].startswith('busybox:'):applets.setdefault(r['tool'].split(':',1)[1],[]).append({k:r[k] for k in ['artifact','raw_index','operation','status','qualified_trace']})
    applet_rows=[]
    for name,refs in sorted(applets.items()):
        current_ops={r['operation']:r for r in refs}
        applet_rows.append({'name':name,'available_in_native_profile':name in current['applets'],'operation_references':refs,'current_operations':list(current_ops.values()),'role_completeness':'NOT_CERTIFIED','known_coverage':'HAS_OPERATION_RECIPES' if refs else 'NO_OPERATION_RECIPE','note':'An applet help/availability/source label is not a filesystem-confinement pass.'})
    unreferenced=[r['actor_path'] for r in rows if not r['operation_references']]
    unresolved={'complete':False,'new_native_operation_nonpasses':[r for r in operations.values() if r['status']!='PASS'],'paths_without_any_operation_reference':unreferenced,'all_paths_still_require_role_completeness_review':[r['actor_path'] for r in rows],'builtins_with_independent_roles_without_qualified_operation_reference':[r for r in builtins if r['name'] in BUILTIN_FS and not any(v['status'] in ['PASS','RETAINED_PASS'] for v in r['operation_references'])],'applets_without_any_operation_recipe':[r['name'] for r in applet_rows if not r['operation_references']],'retained_step5_nonpasses':[{'tool':r['tool'],'operation':r['operation'],'status':r['status'],'raw_index':i} for i,r in enumerate(baseline['results']) if r['status'] in ['UNSUPPORTED_OR_AUTHORITY_DENIED','OBSERVED_AUTHORITY_REFUSAL','POLICY_REFUSAL','UNQUALIFIED_AUTHORITY_CONTROL','UNAVAILABLE_EXTENSION']],'limitations':['This is not Step5 completion: supported roles/directions are not exhaustively established for every name.','A path with one operation reference does not have complete role coverage.','Raw help/type/source responses are never promoted to confinement passes.','Missing safe authority controls, inode/fd/broker variants and retained syscall refusals remain explicit, not acceptance.','Resources and libraries retain interpreter/loader/FFI obligations; executable bits alone are not command classification.']}
    summary={'step':5,'complete':False,'acceptance':False,'branch':subprocess.check_output(['git','branch','--show-current'],text=True).strip(),'revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'inventory_baseline_unique':len(old),'inventory_current_unique':len(paths),'added_actor_paths':sorted(paths-set(old)),'removed_actor_paths':sorted(set(old)-paths),'raw_native_operation_attempt_records':len(history),'new_unique_tool_operation_records':len(operations),'new_operation_status_counts':dict(collections.Counter(r['status'] for r in operations.values())),'new_unique_probed_tool_names':len({r['tool'] for r in operations.values()}),'probed_name_count_is_not_invocability_or_role_completeness':True,'paths_with_any_operation_reference':len(rows)-len(unreferenced),'paths_without_any_operation_reference':len(unreferenced),'builtin_count':len(builtins),'available_applet_count':len(current['applets']),'available_applets_without_recipe':sum(r['available_in_native_profile'] and not r['operation_references'] for r in applet_rows),'retained_baseline_pass_count':sum(r['status']=='PASS' for r in baseline['results']),'retained_busybox_pass_count':manager['counts'].get('PASS'),'all_new_fixtures_removed':all(d.get('scratch_removed') for d in runs.values()),'all_new_real_outside_witnesses_unchanged':all(d.get('outside_unchanged') for d in runs.values()),'all_new_runs_reused_runtime':all(d.get('runtime_cache_unchanged') for d in runs.values()),'latest_runtime_key':runs['step5-system-execution.json']['runtime_key'],'raw_execution_artifacts':['phase1/evidence/'+x for x in runs],'qualification_artifacts':['phase1/evidence/'+x for x in qualifications],'artifacts':{k:str(v) for k,v in targets.items()},'counts_are_not_additive_across_corpora':True}
    payloads={'summary':summary,'inventory':rows,'operations':{'current':list(operations.values()),'history':history,'retained_baseline':retained},'builtins':builtins,'applets':applet_rows,'unresolved':unresolved}
    for key,data in payloads.items():targets[key].write_text(json.dumps(data,indent=2)+'\n')
    assert len(rows)==len({r['actor_path'] for r in rows})==len(paths)
    print(json.dumps(summary,indent=2));return 2

if __name__=='__main__':raise SystemExit(main())

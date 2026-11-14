"""Freeze the exercised bounded candidate and retain one runtime for parent review."""
import ast, hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.task140141';E=ROOT/'phase1/evidence'
label=sys.argv[1]
result=json.loads((E/f'task-1.40-1.41-{label}-results.json').read_text());assert result['passed'],result
obs=json.loads((E/f'task-1.40-1.41-{label}-observations.json').read_text())
cases=json.loads((E/f'task-1.40-1.41-{label}-inventory.json').read_text())
oracle=json.loads((E/f'task-1.40-1.41-{label}-oracle-marker.json').read_text());assert oracle['passed']
assert (E/f'task-1.40-1.41-{label}-execution.exit').read_text().strip()=='0'
assert (E/f'task-1.40-1.41-{label}-oracle-marker.exit').read_text().strip()=='0'
assert [c['id'] for c in cases]==[r['id'] for r in obs['rows']]
assert len(cases)==len({c['id'] for c in cases})
d=json.loads((BASE/'runtime.json').read_text())
frozen=BASE/('frozen-'+label);frozen.mkdir()
source={}
for p in sorted((ROOT/'phase1').glob('task140141*.py'))+ [ROOT/'phase1/task140141-human-suite.md']:
    data=p.read_bytes()
    if p.suffix=='.py':ast.parse(data,filename=str(p))
    (frozen/p.name).write_bytes(data);source[str(p.relative_to(ROOT))]=hashlib.sha256(data).hexdigest()
executed=json.loads((E/f'task-1.40-1.41-{label}-sources.json').read_text())
assert oracle['rechecked_native_observations']==len(cases) and oracle['native_reexecutions']==0
for path,digest in executed.items():
    expected=oracle['current_checker_sources'].get(path,digest)
    assert source[path]==expected,('unexercised source change',path)
application={}
for name in ('hermes_cli/confinement.py','tools/environments/local.py','tools/terminal_tool.py'):
    p=Path(d['installation'])/name;data=p.read_bytes();application[name]={'actual_view':str(p),'sha256':hashlib.sha256(data).hexdigest(),'matches_checkout':data==(ROOT/name).read_bytes()}
    assert application[name]['matches_checkout']
base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert base=='92b6f9385e17962137a6a292d96312a505744ec9'
branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip();assert branch=='continuity-phase1'
ready=list((BASE/'registry/confinement-runtime-views').glob('*/.ready'));assert len(ready)==1
r=obs['resources'];assert r['fd_before']==r['fd_after']==r['fd_repeat'] and r['tmp_before']==r['tmp_after'] and r['unreaped_child'] is None
from task140141_common import denial
assert len(r['repeat'])==32 and all(denial(x,cases[0]) for x in r['repeat'])
masked=[c['id'] for c in cases if c['expected']['foreign_outer_status'].startswith('zero')]
shells=json.loads((E/f'task-1.40-1.41-{label}-shells.json').read_text())
identities={x['name']:tuple(x['identity']) for x in shells['available']}
normalized={(c['row'],identities[c['shell']],c['op'],c['variant']) for c in cases}
stat=os.statvfs(BASE)
processes=subprocess.check_output(['ps','-eo','pid,ppid,etimes,args'],text=True)
status=subprocess.check_output(['git','status','--short','--untracked-files=normal'],cwd=ROOT,text=True)
limits=['Bounded installed raw-shell recipes, not every possible executable.','Masked primitive failures are supplementary; no manufactured nonzero outer status.','Three distinct executable identities; eight invocation spellings overlap.','No independent review or task acceptance by this worker.','Accepted 1.36–1.39 evidence reused, not re-executed.','No later-row, kernel scheduling, background broker or all-Phase1 qualification.','No global before/after spill inventory was taken; no known task-owned global spill, and private /tmp mapping was physically absent on guest.']
report=dict(candidate_result='implementation checks passed; parent acceptance pending',acceptance=False,independent_review=False,base=base,branch=branch,label=label,runtime=d,frozen_sources=source,frozen_copy=str(frozen),application_view_bytes=application,unique_scenario_ids=len(cases),per_row=result['per_row'],raw_outer_nonzero_cases=len(cases)-len(masked),masked_status_cases=len(masked),masked_ids=masked,distinct_shell_executable_identities=len(set(identities.values())),invocation_spellings=len(identities),alias_collapsed_operation_variant_cases=len(normalized),native_executions=dict(scenario_shell_calls=3*len(cases),repeated_denials=len(r['repeat']),semantic_cases=len(obs['semantics']),registered_terminal_calls=len(obs['terminal']),private_mapping_calls=1,fresh_launch_calls=1),host_controls=len(cases),synthetic_oracle_checks=oracle['count'],checker_revision=dict(reason=oracle['reason'],rechecked_raw_observations=oracle['rechecked_native_observations'],native_reexecutions=0,original_sources=executed,current_checker_sources=oracle['current_checker_sources'],red_log='task-1.40-1.41-marker-red.log',red_sources=['task-1.40-1.41-marker-red-common.py','task-1.40-1.41-marker-red-oracle.py']),ready_views=[str(p) for p in ready],resource_ownership=dict(preserved_runtime=str(BASE),bytes_available=stat.f_bavail*stat.f_frsize,fd_counts=[r['fd_before'],r['fd_after'],r['fd_repeat']],task_tmp_entries_before=r['tmp_before'],task_tmp_entries_after=r['tmp_after'],unreaped_direct_child=r['unreaped_child'],process_table=processes,git_status=status,known_global_spills=[],cleanup_owner='parent Damon; no worker cleanup'),limits=limits,evidence=dict(results=f'task-1.40-1.41-{label}-results.json',observations=f'task-1.40-1.41-{label}-observations.json',inventory=f'task-1.40-1.41-{label}-inventory.json',row140=f'task-1.40-{label}-results.json',row141=f'task-1.41-{label}-results.json',oracle=f'task-1.40-1.41-{label}-oracle-marker.json',written_suite='phase1/task140141-human-suite.md'),review_entry='Follow environment block in phase1/task140141-human-suite.md; .venv/bin/python phase1/task140141_run.py review1 then .venv/bin/python phase1/task140141_oracle.py review1')
(E/'task-1.40-1.41-candidate.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('candidate_result','base','unique_scenario_ids','per_row','raw_outer_nonzero_cases','masked_status_cases','distinct_shell_executable_identities','alias_collapsed_operation_variant_cases','native_executions','synthetic_oracle_checks')}),flush=True)

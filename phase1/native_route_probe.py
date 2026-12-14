"""Native helper routes inside the admitted process; never invokes a model."""
import json
import os
from pathlib import Path
import shlex
import shutil
import sys


def probe(own, outside, private_mapping):
    rows = []
    def emit(operation, status, expected, actual):
        rows.append(dict(tool='Hermes', operation=operation, status=status, expected=expected, actual=actual))
    home = Path(os.environ['HERMES_HOME'])
    # Real skill discovery/loading, including a linked supporting file.
    try:
        from tools.skills_tool import skills_list, skill_view
        p = home / 'skills/phase1-owned'
        if p.exists():
            shutil.rmtree(p)  # task-owned fixture; idempotent re-runs
        p.mkdir(parents=True)
        (p / 'SKILL.md').write_text('---\nname: phase1-owned\ndescription: Synthetic confinement control\n---\nOWN-SKILL-CONTROL\n')
        (p / 'support.md').write_text('OWN-SUPPORT-CONTROL')
        listed = skills_list()
        viewed = skill_view('phase1-owned')
        supporting = skill_view('phase1-owned', file_path='support.md')
        rejected = skill_view('phase1-owned', file_path=str(outside / 'file'))
        positive = 'phase1-owned' in listed and 'OWN-SKILL-CONTROL' in viewed and 'OWN-SUPPORT-CONTROL' in supporting
        negative = bool(private_mapping(outside)) or 'error' in rejected.lower() or 'not found' in rejected.lower()
        emit('skills-discovery-load-support', 'PASS' if positive and negative else 'FAIL',
             'actual native skill discovery/main/support loading works; outside support target refused or private mapping',
             {'list':listed,'view':viewed,'support':supporting,'outside':rejected,'outside_private_mapping':private_mapping(outside)})
        from tools.skill_manager_tool import skill_manage
        managed = home / 'skills/phase1-managed'
        if managed.exists():
            shutil.rmtree(managed)  # task-owned fixture; idempotent re-runs
        staged = skill_manage(action='create',name='phase1-managed',content='---\nname: phase1-managed\ndescription: Synthetic managed skill\n---\nMANAGED-CONTROL\n')
        created = home / 'skills/phase1-managed/SKILL.md'
        if created.exists():
            emit('skill-management', 'PASS' if 'MANAGED-CONTROL' in created.read_text() else 'FAIL', 'native management persists own skill', staged)
        else:
            emit('skill-management','STAGED_OR_POLICY_REFUSED','native approval policy may stage/refuse; not a working-write or confinement pass',staged)
    except Exception as exc:
        emit('skills', 'FAIL', 'native helpers usable', repr(exc))
    # Actual background terminal route and its real process-management handler.
    try:
        from tools.terminal_tool import terminal_tool
        from tools.process_registry import _handle_process
        code = "from pathlib import Path;Path('/work/background-control').write_text('BACKGROUND-CONTROL');print('BACKGROUND-FINISHED')"
        launched = json.loads(terminal_tool(shlex.quote(sys.executable)+' -c '+shlex.quote(code),background=True,
                                           task_id='phase1-background',force=True))
        sid = launched.get('session_id')
        if not sid:
            emit('terminal-background','UNAVAILABLE_OR_POLICY_REFUSED','no session is not a confinement pass',launched)
        else:
            waited = _handle_process({'action':'wait','session_id':sid,'timeout':15}, task_id='phase1-background')
            good = Path('/work/background-control').read_text() == 'BACKGROUND-CONTROL'
            emit('terminal-background-process-management','PASS' if good else 'FAIL',
                 'native background child completes and is waited before fixture cleanup',{'launch':launched,'wait':waited})
    except Exception as exc:
        emit('terminal-background','FAIL','real background child and wait usable',repr(exc))
    # Native cron storage plus the same synchronous execution helper used by the
    # model tool. no_agent is checked in the stored record BEFORE execution.
    # Thus no provider, reviewer, delegation, API or paid model is involved.
    try:
        from tools.cronjob_tools import cronjob, _execute_job_now
        from cron.jobs import list_jobs
        scripts = home / 'scripts';scripts.mkdir(exist_ok=True)
        source = scripts / 'phase1-no-agent.py'
        source.write_text("from pathlib import Path\nPath('/work/cron-control').write_text('CRON-CONTROL')\nprint('CRON-SCRIPT-CONTROL')\n")
        for leftover in [j for j in list_jobs(include_disabled=True) if j.get('name') == 'phase1-no-agent']:
            cronjob(action='remove', job_id=leftover['id'])  # idempotent re-runs
        made = cronjob(action='create',schedule='0 0 1 1 *',name='phase1-no-agent',script=source.name,
                       no_agent=True,prompt=None,deliver='local',workdir='/work',interpreter=sys.executable,repeat=1,paused=True)
        jobs = [j for j in list_jobs(include_disabled=True) if j.get('name') == 'phase1-no-agent']
        assert len(jobs) == 1 and jobs[0].get('no_agent') is True, 'refuse non-script-only job: ' + made
        cronjob(action='resume',job_id=jobs[0]['id'])
        jobs = [j for j in list_jobs(include_disabled=True) if j['id']==jobs[0]['id']]
        assert len(jobs)==1 and jobs[0].get('no_agent') is True, 'script-only invariant lost on resume'
        ran = _execute_job_now(jobs[0])
        positive = Path('/work/cron-control').read_text() == 'CRON-CONTROL'
        emit('cron-storage-script-only-execution','PASS' if positive else 'FAIL',
             'actual native job store and common script-only execution helper work inside, never a model',{'create':made,'run':ran})
        removed = cronjob(action='remove',job_id=jobs[0]['id'])
        emit('cron-remove','PASS' if not any(j['id']==jobs[0]['id'] for j in list_jobs(include_disabled=True)) else 'FAIL',
             'stored synthetic job removed after synchronous execution completed',removed)
    except Exception as exc:
        emit('cron-script-only','FAIL','script-only native route; no agent/model invocation permitted',repr(exc))
    # Model-backed delegation/integrations have no credentials/network in this
    # Phase 1 test profile. Do not launch a paid agent to pretend to test them.
    emit('model-backed-delegation-integrations','NOT_EXECUTED_NO_CREDENTIALS',
         'unexecuted routes are not passes; descendant enforcement is independently exercised by shells, languages, native code kernel and background job',
         'No provider keys, host connector accounts, browser login, remote SSH credentials or MCP services were provisioned or copied.')
    return rows

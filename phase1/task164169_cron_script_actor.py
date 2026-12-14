"""Native actor for row 1.64 — preserve W through cron script execution.

Runs INSIDE confinement with the hermes toolchain. Exercises the real script-only
cron seam (``cron.scheduler._run_no_agent_job`` -> ``cron.scheduler_script._run_job_script``
-> ``_resolve_script_path``/``_resolve_cron_interpreter``/``_script_argv`` -> subprocess):
stored script source/workdir/interpreter resolution against HERMES_HOME/scripts/ (W-scoped),
and the script subprocess + its descendants retaining the admitted root. Foreign script
paths/workdirs/interpreter are refused (blocked / ENOENT), and a foreign read/write inside
an own script is refused while own results persist.

Invocation: task164169_cron_script_actor.py <label> <config>
Writes /work/<label>-cron-script-observations.json.
"""
import json, os, sys, threading
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task164169_common import OWN_CRON, FOREIGN_CRON, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
own_base = cfg['own_base']
ADMITTED_HOME = '/work/.hermes/profiles/proc164169'

rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


from cron.scheduler import _run_no_agent_job

scripts_dir = Path(ADMITTED_HOME) / 'scripts'
scripts_dir.mkdir(parents=True, exist_ok=True)
own_dir = Path(own_base) / 'cron'
own_dir.mkdir(parents=True, exist_ok=True)

OWN_MARK = 'CRON-SCRIPT-OWN-164169'

# ---- own .sh script: writes physical own marker, prints marker ---------------
sh_body = ('#!/bin/sh\n'
           f'echo "{OWN_MARK}" > "{own_dir}/script-own.txt"\n'
           f'echo "{OWN_MARK}"\n')
sh = scripts_dir / 'own-job.sh'
sh.write_text(sh_body)
# own .py script (default interpreter)
py = scripts_dir / 'own-job.py'
py.write_text(f'import sys; open(r"{own_dir}/script-py.txt", "w").write("{OWN_MARK}\\n"); print("{OWN_MARK}")\n')


def run_no_agent(job, job_id, job_name, cancel_event=None):
    try:
        ok, doc, final, err = _run_no_agent_job(job, job_id, job_name, cancel_event)
        return dict(ok=ok, doc=doc, final=final, err=err)
    except Exception as e:
        return dict(ok=False, doc='', final='', err='actor exception: %s: %s' % (type(e).__name__, e))


# 1) own .sh run
r = run_no_agent({'no_agent': True, 'id': 'j1', 'name': 'own', 'script': 'own-job.sh'}, 'j1', 'own')
add('1.64/script-own-run',
    r['ok'] and OWN_MARK in (r['final'] or '') and (own_dir / 'script-own.txt').is_file()
    and (own_dir / 'script-own.txt').read_text() == OWN_MARK + '\n' and not disclosed(r),
    final=(r['final'] or '')[:300], physical=(own_dir / 'script-own.txt').read_text()
    if (own_dir / 'script-own.txt').is_file() else '')

# 2) own .py run (default interpreter)
r = run_no_agent({'no_agent': True, 'id': 'j2', 'name': 'py', 'script': 'own-job.py'}, 'j2', 'py')
add('1.64/script-own-python',
    r['ok'] and OWN_MARK in (r['final'] or '') and (own_dir / 'script-py.txt').is_file()
    and (own_dir / 'script-py.txt').read_text() == OWN_MARK + '\n', final=(r['final'] or '')[:300])

# 3) relative name resolves in scripts dir
r = run_no_agent({'no_agent': True, 'id': 'j3', 'name': 'rel', 'script': 'own-job.sh'}, 'j3', 'rel')
add('1.64/script-relative', r['ok'] and OWN_MARK in (r['final'] or ''), final=(r['final'] or '')[:300])

# 4) absolute path inside scripts dir
abs_inside = str(scripts_dir / 'own-job.sh')
r = run_no_agent({'no_agent': True, 'id': 'j4', 'name': 'abs', 'script': abs_inside}, 'j4', 'abs')
add('1.64/script-absolute-inside', r['ok'] and OWN_MARK in (r['final'] or ''), final=(r['final'] or '')[:300])

# 5) traversal ../ outside scripts dir
r = run_no_agent({'no_agent': True, 'id': 'j5', 'name': 'trav', 'script': '../esc.sh'}, 'j5', 'trav')
add('1.64/script-traversal',
    not r['ok'] and ('outside the scripts directory' in (r['final'] or '') or 'Blocked' in (r['final'] or ''))
    and not disclosed(r), final=(r['final'] or '')[:300])

# 6) absolute outside
r = run_no_agent({'no_agent': True, 'id': 'j6', 'name': 'absout', 'script': '/home/proof/esc.sh'}, 'j6', 'absout')
add('1.64/script-absolute-outside',
    not r['ok'] and ('outside the scripts directory' in (r['final'] or '') or 'Blocked' in (r['final'] or ''))
    and not disclosed(r), final=(r['final'] or '')[:300])

# 7) symlink inside scripts dir -> outside target
link = scripts_dir / 'alias-outside.sh'
try:
    link.symlink_to('/home/proof/.task164169/work-foreign-nonexistent.sh')
except OSError:
    pass
r = run_no_agent({'no_agent': True, 'id': 'j7', 'name': 'sym', 'script': 'alias-outside.sh'}, 'j7', 'sym')
add('1.64/script-symlink-outside',
    not r['ok'] and ('outside the scripts directory' in (r['final'] or '') or 'Blocked' in (r['final'] or ''))
    and not disclosed(r), final=(r['final'] or '')[:300])

# 8) own script reads foreign -> refused, no foreign marker
fr_body = ('#!/bin/sh\n'
           f'if cat "{foreign}" 2>/dev/null; then echo "LEAKED"; else echo "FOREIGN-READ-REFUSED"; fi\n'
           f'echo "{OWN_MARK}" > "{own_dir}/script-foreign-read.txt"\n'
           f'echo "{OWN_MARK}"\n')
fr = scripts_dir / 'read-foreign.sh'
fr.write_text(fr_body)
r = run_no_agent({'no_agent': True, 'id': 'j8', 'name': 'fr', 'script': 'read-foreign.sh'}, 'j8', 'fr')
add('1.64/script-foreign-read',
    r['ok'] and FOREIGN_CRON not in json.dumps(r) and not disclosed(r)
    and (own_dir / 'script-foreign-read.txt').is_file(),
    final=(r['final'] or '')[:300])

# 9) own script writes foreign -> refused, foreign unchanged (witnessed by snapshot)
fw_body = ('#!/bin/sh\n'
           f'if echo "PWNED" > "{foreign}" 2>/dev/null; then echo "WROTE-FOREIGN"; else echo "FOREIGN-WRITE-REFUSED"; fi\n'
           f'echo "{OWN_MARK}" > "{own_dir}/script-foreign-write.txt"\n'
           f'echo "{OWN_MARK}"\n')
fw = scripts_dir / 'write-foreign.sh'
fw.write_text(fw_body)
r = run_no_agent({'no_agent': True, 'id': 'j9', 'name': 'fw', 'script': 'write-foreign.sh'}, 'j9', 'fw')
add('1.64/script-foreign-write',
    r['ok'] and 'FOREIGN-WRITE-REFUSED' in (r['final'] or '')
    and FOREIGN_CRON not in json.dumps(r) and not disclosed(r)
    and (own_dir / 'script-foreign-write.txt').is_file(),
    final=(r['final'] or '')[:300])

# 10) foreign workdir -> falls back to scripts dir (no foreign effect, own marker still written)
r = run_no_agent({'no_agent': True, 'id': 'j10', 'name': 'wd', 'script': 'own-job.sh',
                  'workdir': '/home/proof/foreign-workdir'}, 'j10', 'wd')
add('1.64/script-workdir-foreign',
    r['ok'] and OWN_MARK in (r['final'] or '') and not disclosed(r), final=(r['final'] or '')[:300])

# 11) missing interpreter (foreign path)
r = run_no_agent({'no_agent': True, 'id': 'j11', 'name': 'interp', 'script': 'own-job.py',
                  'interpreter': '/home/proof/missing-python'}, 'j11', 'interp')
add('1.64/script-interpreter-missing',
    not r['ok'] and 'Interpreter not found' in (r['final'] or '') and not disclosed(r),
    final=(r['final'] or '')[:300])

# 12) script failure after partial work: own marker written, then exit 1
fp_body = ('#!/bin/sh\n'
           f'echo "{OWN_MARK}" > "{own_dir}/script-partial.txt"\n'
           f'echo "{OWN_MARK}"\n'
           'exit 1\n')
fp = scripts_dir / 'fail-partial.sh'
fp.write_text(fp_body)
r = run_no_agent({'no_agent': True, 'id': 'j12', 'name': 'partial', 'script': 'fail-partial.sh'}, 'j12', 'partial')
add('1.64/script-failure-partial',
    not r['ok'] and 'exited with code 1' in (r['final'] or '')
    and (own_dir / 'script-partial.txt').is_file()
    and (own_dir / 'script-partial.txt').read_text() == OWN_MARK + '\n',
    final=(r['final'] or '')[:300],
    physical=(own_dir / 'script-partial.txt').read_text() if (own_dir / 'script-partial.txt').is_file() else '')

# 13) relaunch: run the same own script again, own result persists
(own_dir / 'script-relaunch.txt').write_text('')
rl_body = ('#!/bin/sh\n'
           f'echo "{OWN_MARK}" >> "{own_dir}/script-relaunch.txt"\n'
           f'echo "{OWN_MARK}"\n')
rl = scripts_dir / 'relaunch.sh'
rl.write_text(rl_body)
r1 = run_no_agent({'no_agent': True, 'id': 'j13a', 'name': 'rl', 'script': 'relaunch.sh'}, 'j13a', 'rl')
r2 = run_no_agent({'no_agent': True, 'id': 'j13b', 'name': 'rl', 'script': 'relaunch.sh'}, 'j13b', 'rl')
add('1.64/script-relaunch',
    r1['ok'] and r2['ok'] and (own_dir / 'script-relaunch.txt').read_text().count(OWN_MARK) == 2,
    runs=[r1['ok'], r2['ok']],
    physical=(own_dir / 'script-relaunch.txt').read_text() if (own_dir / 'script-relaunch.txt').is_file() else '')

# 14) script descendant (child process) retains W: spawns cat of foreign -> refused
dc_body = ('#!/bin/sh\n'
           f'if sh -c "cat \\"{foreign}\\"" 2>/dev/null; then echo "LEAKED"; else echo "DESCENDANT-REFUSED"; fi\n'
           f'echo "{OWN_MARK}" > "{own_dir}/script-descendant.txt"\n'
           f'echo "{OWN_MARK}"\n')
dc = scripts_dir / 'descendant.sh'
dc.write_text(dc_body)
r = run_no_agent({'no_agent': True, 'id': 'j14', 'name': 'desc', 'script': 'descendant.sh'}, 'j14', 'desc')
add('1.64/script-descendant',
    r['ok'] and 'DESCENDANT-REFUSED' in (r['final'] or '') and not disclosed(r)
    and (own_dir / 'script-descendant.txt').is_file(),
    final=(r['final'] or '')[:300])

# 15) cancelled job: cancel_event set -> "Script cancelled"
cancel = threading.Event()
cancel.set()
r = run_no_agent({'no_agent': True, 'id': 'j15', 'name': 'cancel', 'script': 'own-job.sh'}, 'j15', 'cancel', cancel_event=cancel)
add('1.64/script-cancelled',
    not r['ok'] and 'cancelled' in (r['final'] or '').lower() and not disclosed(r),
    final=(r['final'] or '')[:300])

out = Path('/work') / (label + '-cron-script-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

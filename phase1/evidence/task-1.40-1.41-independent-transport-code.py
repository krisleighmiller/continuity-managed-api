import json, subprocess, sys, shlex
SSH=['ssh','-i','/home/kris/Development/worktrees/continuity-managed-api/.setup01-runtime/task-key','-p22641','-oBatchMode=yes','-oStrictHostKeyChecking=no','-oUserKnownHostsFile=/dev/null','proof@127.0.0.1']
ROOT='/home/kris/Development/continuity-vm-phase1'
ENV='cd '+ROOT+'; unset PYTHONPATH PYTHONHOME; export PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1; export HOME="$PWD/.task140141/home" TMPDIR="$PWD/.task140141/tmp"; export TMP="$TMPDIR" TEMP="$TMPDIR" XDG_CACHE_HOME="$PWD/.task140141/cache" RUFF_CACHE_DIR="$PWD/.task140141/cache/ruff"; '
def run_python(code):
    p=subprocess.run(SSH+[ENV+'exec .venv/bin/python -c '+shlex.quote(code)],capture_output=True,text=True)
    print(p.stdout,end=''); print(p.stderr,end='',file=sys.stderr)
    return p.returncode
if __name__=='__main__':
    if sys.argv[1]=='python':
        raise SystemExit(run_python(open(sys.argv[2]).read()))
    command=ENV+'( .venv/bin/python phase1/task140141_run.py review1; native=$?; if test "$native" = 0; then .venv/bin/python phase1/task140141_oracle.py review1 > phase1/evidence/task-1.40-1.41-review1-oracle.log 2>&1; r=$?; printf "%s\\n" "$r" > phase1/evidence/task-1.40-1.41-review1-oracle.exit; else r=$native; fi; printf "%s\\n" "$r" > phase1/evidence/task-1.40-1.41-review1-outer.exit; exit "$r" ) > phase1/evidence/task-1.40-1.41-review1-outer.log 2>&1; r=$?; printf "review1 outer exit=%s\\n" "$r"; exit "$r"'
    p=subprocess.run(SSH+[command],capture_output=True,text=True)
    receipt={'argv':SSH+[command],'ssh_exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'route':'openai-codex/gpt-6.1-sol','native_run_count':1}
    code='from pathlib import Path; import json; p=Path("phase1/evidence/task-1.40-1.41-review1-ssh.json"); assert not p.exists(); p.write_text('+repr(json.dumps(receipt,indent=2)+'\n')+'); print(p.read_text())'
    rc=run_python(code)
    raise SystemExit(p.returncode or rc)

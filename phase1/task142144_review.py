import json,subprocess,sys
from pathlib import Path
from task142144_launch import ROOT,E,environment,write
from task142144_freeze import verify

def main(label,freeze="candidate1"):
    assert label.replace("-","").isalnum();verify(freeze)
    commands=[["phase1/task142144_run.py",label],["phase1/task142144_run.py",label+"-extra","--extra"],["phase1/task142144_run.py",label+"-nfr","--nfr"],["phase1/task142144_regression.py",label+"-checker",label,label],["phase1/task142144_report.py",label+"-report",label,label,label+"-extra","-",label+"-checker",label+"-nfr"]]
    completed=[]
    for i,cmd in enumerate(commands):
        stem=E/("task-1.42-1.44-"+label+"-review-stage-"+str(i));assert not Path(str(stem)+".exit").exists()
        argv=[str(ROOT/".venv/bin/python")]+cmd
        with Path(str(stem)+".log").open("w") as log:p=subprocess.run(argv,cwd=ROOT,env=environment(),stdout=log,stderr=subprocess.STDOUT)
        Path(str(stem)+".exit").write_text(str(p.returncode)+"\n");completed.append(dict(argv=argv,exit=p.returncode,log=str(stem)+".log"));write(E/("task-1.42-1.44-"+label+"-review-progress.json"),completed)
        print(json.dumps(completed[-1]),flush=True)
        if p.returncode:return p.returncode
    return 0
if __name__=="__main__":
    if sys.argv[1]=="--verify-only":verify(sys.argv[2])
    else:raise SystemExit(main(*sys.argv[1:]))

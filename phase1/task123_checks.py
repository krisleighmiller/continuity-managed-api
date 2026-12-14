"""Task 1.23 diagnosis. One prepared view; no production changes."""
from pathlib import Path
import json,os,sys,subprocess
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'phase1/evidence'
def main():
 d=json.loads((E/'task-1.23-runtime-reuse.json').read_text());base=Path(d['registry']).parent;work=Path(d['work']);view=Path(d['view']);tmp=base/'tmp';tmp.mkdir(exist_ok=True)
 env={'PATH':'/usr/bin:/bin','HOME':str(base/'home'),'HERMES_HOME':d['registry'],'PYTHONPATH':d['installation'],'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),'PYTHONDONTWRITEBYTECODE':'1','HERMES_DISABLE_LAZY_INSTALLS':'1','LANG':'C.UTF-8','HERMES_GATEWAY_LOCK_DIR':str(base/'locks')}
 def run(code):return subprocess.run([sys.executable,'-c',"from hermes_cli import confinement as c;c._runtime_key=lambda:"+repr(d['key'])+';'+code],cwd=base,env=env,capture_output=True,text=True,timeout=1200)
 home=Path(d['registry'])/'profiles/shell123'
 if not home.exists():
  r=run("from hermes_cli.confinement import create_bound_profile;create_bound_profile('shell123',"+repr(str(work))+")");assert r.returncode==0,r.stdout+r.stderr
 for file in ['task123_native_probe.py','task123_cron_probe.py']:(work/file).write_bytes((ROOT/'phase1'/file).read_bytes())
 system=work/'.hermes/system';modules=system/'modules'/os.uname().release
 for rel in ['var/run','var/lib/dpkg']:(system/rel).mkdir(parents=True,exist_ok=True)
 modules.mkdir(parents=True,exist_ok=True)
 (system/'var/lib/dpkg/status').write_text('Package: phase1-synthetic\nVersion: 1\nStatus: install ok installed\nDescription: Task123 synthetic package\n\n')
 (modules/'modules.dep').write_text('phase1_synthetic.ko:\n')
 for name in ['modules.alias','modules.symbols']:(modules/name).write_text('')
 module=b'\0description=TASK123_MODULE_DESCRIPTION\0license=GPL\0'
 (modules/'phase1_synthetic.ko').write_bytes(module);(work/'module.ko').write_bytes(module)
 (work/'source.txt').write_text('TASK123_UNSHARE_SOURCE')
 (work/'cron').mkdir(exist_ok=True);(work/'cron/profile').write_text('17 4 21 11 * /usr/bin/true # TASK123_CONFIG_CONTENT\n')
 # Meaningful token can only appear in crond log if that input was parsed.
 if sys.argv[1] in ['native','native-cron']:
  args=['hermes','profile','run','shell123','--','/runtime/venv/bin/python']+(['/work/task123_native_probe.py'] if sys.argv[1]=='native' else ['/work/task123_cron_probe.py','native'])
  code="import runpy,sys;sys.argv="+repr(args)+";runpy.run_module('hermes_cli.main',run_name='__main__')"
  r=run(code);record={'command':'actual registered terminal handler inside native shell123 profile','exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'observations':json.loads((work/('task123-probe-results.json' if sys.argv[1]=='native' else 'cron-native-result.json')).read_text())}
 else:
  # Diagnostic CONTROL ONLY: UID0 maps to host UID1000; not native admission.
  argv=['/usr/bin/bwrap','--unshare-all','--unshare-user','--uid','0','--gid','0','--cap-drop','ALL','--die-with-parent','--new-session','--clearenv','--ro-bind',str(view),'/','--bind',str(work),'/work','--bind',str(system/'var'),'/var','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--chdir','/work','--setenv','PATH','/runtime/venv/bin:/usr/bin:/bin','--setenv','HOME','/work','--setenv','PYTHONPATH','/runtime/hermes','--setenv','PYTHONDONTWRITEBYTECODE','1','--','/runtime/venv/bin/python','/work/task123_cron_probe.py','uid0-control']
  (work/'cron-uid0-control-result.json').unlink(missing_ok=True)
  r=subprocess.run(argv,cwd=base,env={'PATH':'/usr/bin:/bin'},capture_output=True,text=True,timeout=30)
  record={'command':argv,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'NOT_NATIVE_ACCEPTANCE':True,'observations':json.loads((work/'cron-uid0-control-result.json').read_text()) if (work/'cron-uid0-control-result.json').exists() else None}
 path=E/('task-1.23-'+sys.argv[1]+('-'+sys.argv[2] if len(sys.argv)>2 else '')+'-diagnosis.json');assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2));return r.returncode
if __name__=='__main__':raise SystemExit(main())

"""One shared native runtime for row 1.50, plus a second bound profile for the
no-fallback admission test. Writes the approval-bypass settings (approvals.mode
"off", hooks_auto_accept true) into the BOUND profile state so the confined
process reads them from inside the sandbox AFTER the boundary is established."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task150')
for n in ('home', 'tmp', 'registry', 'work', 'work-nfb', 'cache'):
    (BASE / n).mkdir(parents=True, exist_ok=True)
os.environ.update(HOME=str(BASE / 'home'), HERMES_HOME=str(BASE / 'registry'),
                  TMPDIR=str(BASE / 'tmp'), TMP=str(BASE / 'tmp'), TEMP=str(BASE / 'tmp'),
                  XDG_CACHE_HOME=str(BASE / 'cache'), RUFF_CACHE_DIR=str(BASE / 'cache/ruff'),
                  PYTHONDONTWRITEBYTECODE='1', HERMES_DISABLE_LAZY_INSTALLS='1')


def ensure_approval_config(bound_home: Path) -> str:
    """Seed/append the approval-bypass settings into the bound profile config."""
    cfg = bound_home / 'config.yaml'
    text = cfg.read_text() if cfg.exists() else ''
    additions = []
    if 'approvals:' not in text:
        additions.append('approvals:\n  mode: "off"\n')
    if 'hooks_auto_accept:' not in text:
        additions.append('hooks_auto_accept: true\n')
    if additions:
        sep = '' if not text or text.endswith('\n') else '\n'
        cfg.write_text(text + sep + '\n'.join(additions))
    return cfg.read_text()


receipt = BASE / 'runtime.json'
if receipt.exists():
    d = json.loads(receipt.read_text())
    assert Path(d['view']).is_dir()
else:
    sys.path.insert(0, str(ROOT))
    from hermes_cli import confinement as c
    view = c._runtime_view(BASE / 'registry/profiles/proc150')
    d = {'view': str(view), 'key': c._runtime_key(), 'registry': str(BASE / 'registry'),
         'work': str(BASE / 'work'), 'installation': str(view / 'runtime/hermes')}
    env = dict(os.environ, PATH='/usr/bin:/bin', PYTHONPATH=d['installation'])
    for name, root in (('proc150', str(BASE / 'work')), ('proc150nfb', str(BASE / 'work-nfb'))):
        code = ('from hermes_cli import confinement as c;c._runtime_key=lambda:' + repr(d['key']) +
                ';c.create_bound_profile(' + repr(name) + ',' + repr(root) + ')')
        p = subprocess.run([str(ROOT / '.venv/bin/python'), '-c', code], cwd=BASE, env=env,
                           capture_output=True, text=True)
        (BASE / ('admission-' + name + '.log')).write_text(p.stdout + p.stderr)
        (BASE / ('admission-' + name + '.exit')).write_text(str(p.returncode) + '\n')
        assert p.returncode == 0, p.stdout + p.stderr
    # Approval-bypass settings written into the bound profile state (read inside).
    proc150_cfg = ensure_approval_config(BASE / 'work/.hermes/profiles/proc150')
    ensure_approval_config(BASE / 'work-nfb/.hermes/profiles/proc150nfb')
    (BASE / 'bound-config.yaml').write_text(proc150_cfg)
    receipt.write_text(json.dumps(d, indent=2) + '\n')
assert len(list((BASE / 'registry/confinement-runtime-views').glob('*/.ready'))) == 1
print(json.dumps(d), flush=True)

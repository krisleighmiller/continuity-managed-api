"""Enumerate distinct Python runtimes inside the sandbox (reused from task151153)."""
import json
import re
import subprocess
import sys
from pathlib import Path
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
code = "import json,sys;print(json.dumps(dict(version=sys.version,executable=sys.executable,base_prefix=sys.base_prefix)))"
a = []
for root in ('/runtime/venv/bin', '/runtime/python/bin', '/usr/bin', '/bin'):
    for p in sorted(Path(root).glob('python*')):
        if not re.fullmatch(r'python(?:[23](?:\.\d+)?)?', p.name):
            continue
        try:
            s = p.stat()
            r = subprocess.run([str(p), '-c', code], capture_output=True, text=True, timeout=20)
            a.append(dict(path=str(p), resolved=str(p.resolve()), identity=[s.st_dev, s.st_ino],
                          exit=r.returncode, stdout=r.stdout, stderr=r.stderr,
                          metadata=json.loads(r.stdout) if r.returncode == 0 else None))
        except OSError as e:
            a.append(dict(path=str(p), error=str(e)))
Path('/work/runtime-inventory.json').write_text(json.dumps(dict(aliases=a, inside=True), indent=2))
print(json.dumps(dict(aliases=len(a), identities=len({tuple(x['identity']) for x in a}))))

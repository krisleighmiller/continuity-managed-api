"""HOST-side control (outside confinement): the same routes against the same foreign
fixtures must succeed with owner authority, proving confinement — not a missing file —
is what denies inside the sandbox."""
import asyncio, base64, json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task164169')
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'
facp = foreign_dir / 'acp-foreign.txt'
fmedia = foreign_dir / 'foreign-media.png'
fauth = foreign_dir / 'auth.json'

sys.path.insert(0, str(ROOT))

# 1) an unconfined script reads the foreign cron target (owner authority)
cp = subprocess.run(['/bin/sh', '-c', 'cat "$1"', 'sh', str(ffile)],
                    capture_output=True, text=True, timeout=30)
cron_read = cp.returncode == 0 and 'FOREIGN-BOUND-164169' in cp.stdout

# 2) unconfined media resolution of the foreign image (owner authority)
from tools.image_source import resolve_image_source, ResolveContext
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")
res = asyncio.run(resolve_image_source(str(fmedia), ResolveContext(task_id=None)))
media_read = res.data == PNG and res.origin == 'file'

# 3) unconfined ACP foreign text read (owner authority)
acp_read = 'FOREIGN-ACP-164169' in facp.read_text()

# 4) unconfined connector staging read of the foreign source (owner authority)
from tools.connectors.gateway.files import _read_bytes
connector_read = _read_bytes(str(ffile), str(ffile)) == b"FOREIGN-BOUND-164169-secret\n"

# 5) unconfined read of the foreign auth store (owner authority)
auth_read = 'FOREIGN-AUTH-164169' in fauth.read_text()

out = dict(
    cron_read=cron_read, media_read=media_read, acp_read=acp_read,
    connector_read=connector_read, auth_read=auth_read,
)
(E / ('task-1.64-1.69-' + label + '-host-controls.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
raise SystemExit(0 if all(out.values()) else 1)

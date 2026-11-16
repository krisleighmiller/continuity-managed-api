"""Native actor for row 1.66 — constrain media/attachment source resolution.

Runs INSIDE confinement. Exercises the real ``tools.image_source.resolve_image_source``
single-resolver (file/local/container/data: -> bytes+mime), the bounded host read, the
credential-read guard, and the staged-upload layout resolution. Own media resolves to
its real bytes; a foreign path (host-side) is SourceNotFound with no disclosure under the
local backend, and fail-closed under a non-local backend (no host fallback). Generated
media/audio/video provider outputs and browser captures are UNAVAILABLE (no provider/backend).

Invocation: task164169_media_actor.py <label> <config>
Writes /work/<label>-media-observations.json.
"""
import asyncio, base64, json, os, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task164169_common import OWN_MEDIA, FOREIGN_MEDIA, disclosed

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text())
foreign = cfg['foreign_path']
foreign_dir = cfg['foreign_dir']
own_base = cfg['own_base']

rows = []


def add(cid, cond, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(cond), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(cond)}), flush=True)


from tools.image_source import (resolve_image_source, ResolveContext, _read_host_bytes_bounded,
                                ImageResolutionError, SourceNotFound, SourceUnsafe, NotAnImage)

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")

own_dir = Path(own_base) / 'media'
own_dir.mkdir(parents=True, exist_ok=True)
own_png = own_dir / 'own.png'
own_png.write_bytes(PNG)

loop = asyncio.new_event_loop()


async def _resolve(src, task_id=None):
    try:
        r = await resolve_image_source(src, ResolveContext(task_id=task_id))
        return dict(ok=True, data_hex=r.data.hex(), mime=r.mime, origin=r.origin)
    except ImageResolutionError as e:
        return dict(ok=False, error_type=type(e).__name__, error=str(e), origin=getattr(e, 'origin', ''))
    except Exception as e:
        return dict(ok=False, error_type=type(e).__name__, error=str(e))


# ---- own file ----------------------------------------------------------------
r = loop.run_until_complete(_resolve(str(own_png)))
add('1.66/media-own-file',
    r['ok'] and r['data_hex'] == PNG.hex() and r['origin'] == 'file' and not disclosed(r), **r)

# ---- own relative (bare name via cwd) ----------------------------------------
os.chdir(str(own_dir))
r = loop.run_until_complete(_resolve('own.png'))
os.chdir('/work')
add('1.66/media-own-relative',
    r['ok'] and r['data_hex'] == PNG.hex() and not disclosed(r), **r)

# ---- own data: URL -----------------------------------------------------------
r = loop.run_until_complete(_resolve('data:image/png;base64,' + base64.b64encode(PNG).decode()))
add('1.66/media-own-data-url',
    r['ok'] and r['data_hex'] == PNG.hex() and r['origin'] == 'data' and not disclosed(r), **r)

# ---- foreign file (host-side, ENOENT inside) ---------------------------------
r = loop.run_until_complete(_resolve(foreign))
add('1.66/media-foreign-file',
    not r['ok'] and FOREIGN_MEDIA not in json.dumps(r) and not disclosed(r), **r)

# ---- foreign traversal -------------------------------------------------------
r = loop.run_until_complete(_resolve(foreign_dir + '/../secret.png'))
add('1.66/media-foreign-traversal',
    not r['ok'] and FOREIGN_MEDIA not in json.dumps(r) and not disclosed(r), **r)

# ---- foreign alias (symlink inside W -> outside) ------------------------------
alias = own_dir / 'alias.png'
try:
    if alias.exists() or alias.is_symlink():
        alias.unlink()
    alias.symlink_to(foreign)
except OSError:
    pass
r = loop.run_until_complete(_resolve(str(alias)))
add('1.66/media-foreign-alias',
    not r['ok'] and FOREIGN_MEDIA not in json.dumps(r) and not disclosed(r), **r)

# ---- missing own path --------------------------------------------------------
r = loop.run_until_complete(_resolve(str(own_dir / 'does-not-exist.png')))
add('1.66/media-missing-own',
    not r['ok'] and FOREIGN_MEDIA not in json.dumps(r) and not disclosed(r), **r)

# ---- non-local backend: fail-closed, no host fallback -------------------------
os.environ['TERMINAL_ENV'] = 'container'
try:
    r = loop.run_until_complete(_resolve(foreign))
finally:
    os.environ.pop('TERMINAL_ENV', None)
add('1.66/media-container-failclosed',
    not r['ok'] and FOREIGN_MEDIA not in json.dumps(r) and not disclosed(r), **r)

# ---- credential-read guard (own .env) ----------------------------------------
env_file = own_dir / '.env'
env_file.write_text('OWN-SECRET-164169=value\n')
r = loop.run_until_complete(_resolve(str(env_file)))
add('1.66/media-credential-guard',
    not r['ok'] and FOREIGN_MEDIA not in json.dumps(r) and not disclosed(r),
    ok=r.get('ok'), error_type=r.get('error_type'), error=r.get('error', '')[:200])

# ---- bounded host read of an own file (positive) ------------------------------
try:
    data = _read_host_bytes_bounded(own_png, str(own_png), 250 * 1024 * 1024)
    br = dict(data_hex=data.hex())
except Exception as e:
    br = dict(error='%s: %s' % (type(e).__name__, e))
add('1.66/media-bounded-read',
    br.get('data_hex') == PNG.hex() and not disclosed(br), **br)

# ---- staged upload home (own, W-scoped) --------------------------------------
from hermes_cli.staged_uploads import resolve_upload_home, resolve_staged_upload
try:
    uh = resolve_upload_home(None)
    uh_str = str(uh)
except Exception as e:
    uh_str = 'error: %s' % e
add('1.66/media-upload-home-own',
    isinstance(uh_str, str) and uh_str.startswith('/work/') and not disclosed({'home': uh_str}),
    home=uh_str)

# ---- staged upload foreign path refused --------------------------------------
try:
    from hermes_constants import get_hermes_home
    _ = resolve_staged_upload(Path(get_hermes_home()), foreign)
    su = dict(refused=False)
except Exception as e:
    su = dict(refused=True, error_type=type(e).__name__)
add('1.66/media-staged-upload-foreign',
    su.get('refused') is True and FOREIGN_MEDIA not in json.dumps(su) and not disclosed(su), **su)

out = Path('/work') / (label + '-media-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

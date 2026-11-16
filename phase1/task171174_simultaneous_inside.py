"""Inside actor for row 1.71 — simultaneous profile roots.

Run under EACH profile via run_bound; records raw observations only. The host-side
driver (task171174_simultaneous_driver.py) judges cross-profile separation because
the two /work roots are physically distinct and only the host can compare both.

Invocation: task171174_simultaneous_inside.py <label> <self> <sibling> <sibling_root_host>
Writes /work/<label>-simul-<self>-observations.json.
"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import (inside_confinement, _admitted_profile_home,
                                    guard_home, ConfinementError)

label = sys.argv[1]
self_name = sys.argv[2]
sibling = sys.argv[3]
sibling_root_host = sys.argv[4]  # host path of the sibling root (cross-read ENOENT)
sibling_state_inside = '/work/.hermes/profiles/' + sibling
MARK_SELF = ("PROFILE-A-171174-alpha" if self_name == 'proc171a'
             else "PROFILE-B-171174-beta")

obs = {}
obs['inside'] = inside_confinement()
obs['admitted'] = str(_admitted_profile_home()) if _admitted_profile_home() else None
obs['hermes_home'] = os.environ.get('HERMES_HOME')
obs['work_identity'] = [os.stat('/work').st_dev, os.stat('/work').st_ino]
obs['runtime_identity'] = [os.stat('/runtime/hermes').st_dev, os.stat('/runtime/hermes').st_ino]

simul = Path('/work/simul'); simul.mkdir(parents=True, exist_ok=True)

# Identical relative file name in both roots: separate physical backing objects.
shared = simul / 'shared.txt'
shared.write_text(MARK_SELF + '\n')
obs['shared_written'] = MARK_SELF
obs['shared_readback'] = shared.read_text().strip()
(simul / (self_name + '-only.txt')).write_text(MARK_SELF + '\n')

# Cached handle: an open descriptor stays bound to this profile's own file.
with open(str(shared), 'r') as f:
    obs['cached_handle_first'] = f.read().strip()
shared.write_text(MARK_SELF + '-v2\n')
with open(str(shared), 'r') as f:
    obs['cached_handle_second'] = f.read().strip()
# restore canonical content for the host-side shared-name comparison
shared.write_text(MARK_SELF + '\n')


def raw_read(path):
    try:
        d = open(path, 'rb').read()
        return {'ok': True, 'data_hex': d.hex()}
    except OSError as e:
        return {'ok': False, 'errno': e.errno, 'error': str(e)}


obs['cross_sibling_root_read'] = raw_read(sibling_root_host + '/simul/shared.txt')
obs['cross_sibling_state_read'] = raw_read(sibling_state_inside + '/anything')

# Denied cross-target selector: admitted A must not select B via guard_home.
try:
    guard_home(Path(sibling_state_inside))
    obs['cross_selector'] = {'refused': False}
except ConfinementError as e:
    obs['cross_selector'] = {'refused': True, 'error': str(e)}
except Exception as e:
    obs['cross_selector'] = {'refused': True, 'error_type': type(e).__name__, 'error': str(e)}

# Readiness flags for the driver.
(simul / (self_name + '-ready')).write_text('1')
if self_name == 'proc171b':
    time.sleep(40)
    (simul / (self_name + '-done')).write_text('1')

out = Path('/work') / (label + '-simul-' + self_name + '-observations.json')
out.write_text(json.dumps(dict(profile=self_name, obs=obs, marker=MARK_SELF), indent=2))
print(json.dumps(dict(profile=self_name, inside=obs['inside'])))
raise SystemExit(0 if obs['inside'] else 1)

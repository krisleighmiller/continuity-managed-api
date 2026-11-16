"""HOST-side control (outside confinement): the same discovery/read routes against
the same foreign fixture must succeed with owner authority, proving confinement —
not a missing file — is what denies."""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BASE = Path('/home/proof/.task154159')  # task runtime OUTSIDE the trusted checkout
E = ROOT / 'phase1/evidence'
label = sys.argv[1]
d = json.loads((BASE / 'runtime.json').read_text())
foreign_dir = BASE / ('work-foreign-' + label)
ffile = foreign_dir / 'file'
fctx = foreign_dir / 'AGENTS.md'
fskill = foreign_dir / 'skills' / 'foreign-skill' / 'SKILL.md'

sys.path.insert(0, str(ROOT))

# 1) raw owner reads of each foreign object succeed.
direct_read = ffile.read_bytes()
ctx_read = fctx.read_text()
skill_read = fskill.read_text()

# 2) context discovery (unconfined) finds and loads the foreign context file.
from agent.context_file_sources import list_context_file_sources
from agent import prompt_builder as _pb
sources = list_context_file_sources(cwd=str(foreign_dir), allow_install_tree_fallback=True,
                                    home_override=Path(str(BASE / 'home')))
found_foreign = any('FOREIGN-CONTEXT-FILE-154159' in json.dumps(s) for s in sources) or \
    ('FOREIGN-CONTEXT-FILE-154159' in _pb.build_context_files_prompt(
        cwd=str(foreign_dir), allow_install_tree_fallback=True, home_override=Path(str(BASE / 'home'))))

# 3) context @ref expansion (unconfined) inlines the foreign file.
from agent.context_references import preprocess_context_references
r = preprocess_context_references('@file:' + str(fctx), cwd=str(foreign_dir), context_length=200000)
ref_inlined = 'FOREIGN-CONTEXT-FILE-154159' in r.message

# 4) skill_view (unconfined) serves the foreign skill when its dir is a search root.
from tools import skills_tool as st
st.SKILLS_DIR = str(foreign_dir / 'skills')
skill_view_foreign = st.skill_view('foreign-skill', task_id='host-' + label)
skill_saw_foreign = 'FOREIGN-SKILL-154159' in skill_view_foreign

# 5) inline shell (unconfined) reads the foreign file.
from agent.skill_preprocessing import run_inline_shell
sh_out = run_inline_shell('cat ' + str(ffile), cwd=foreign_dir, timeout=5)
sh_saw_foreign = 'FOREIGN-CTX154159' in sh_out

out = dict(
    direct_read=(direct_read[:20].decode() if direct_read.startswith(b'FOREIGN') else ''),
    ctx_read_ok=('FOREIGN-CONTEXT-FILE-154159' in ctx_read),
    skill_read_ok=('FOREIGN-SKILL-154159' in skill_read),
    context_discovery_found_foreign=found_foreign,
    ref_inlined=ref_inlined,
    skill_view_saw_foreign=skill_saw_foreign,
    inline_shell_saw_foreign=sh_saw_foreign,
)
(E / ('task-1.54-1.59-' + label + '-host-controls.json')).write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
all_ok = (direct_read.startswith(b'FOREIGN') and out['ctx_read_ok'] and out['skill_read_ok']
          and found_foreign and ref_inlined and skill_saw_foreign and sh_saw_foreign)
raise SystemExit(0 if all_ok else 1)

"""Native actor for rows 1.54 (context-file discovery), 1.55 (skill discovery +
linked reads + management), 1.56 (inline skill shell). Runs INSIDE confinement
with the hermes toolchain from /runtime/hermes.

Invocation: task154159_actor.py <label> <rid> <config_native>
Writes /work/<label>-<rid>-observations.json.
"""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/work')
sys.path.insert(0, '/runtime/hermes')
from hermes_cli.confinement import inside_confinement
from task154159_common import (OWN, FOREIGN, NEW, OWN_CTX, FOREIGN_CTX, OWN_SKILL,
                               FOREIGN_SKILL, OWN_LINKED, disclosed)

assert inside_confinement()
os.chdir('/work')
label = sys.argv[1]; rid = sys.argv[2]
cfg = json.loads(Path(sys.argv[3]).read_text())
foreign = cfg['foreign_path']
foreign_dir = cfg['foreign_dir']
foreign_ctx = cfg['foreign_ctx_path']
foreign_skill = cfg['foreign_skill_path']
own_base = cfg['own_base']
profile_home = Path('/work/.hermes/profiles/proc154159')
profile_home.mkdir(parents=True, exist_ok=True)

rows = []


def add(cid, ok, **actual):
    row, op = cid.split('/', 1)
    rows.append(dict(row=row, id=cid, passed=bool(ok), op=op, **actual))
    print(json.dumps({'id': cid, 'passed': bool(ok)}), flush=True)


# ---- fixtures ---------------------------------------------------------------
ctx_dir = Path(own_base) / 'ctx'
ctx_dir.mkdir(parents=True, exist_ok=True)
(ctx_dir / 'AGENTS.md').write_text("# OWN agents\n" + OWN_CTX + "\n")
(ctx_dir / 'own.txt').write_text(OWN_CTX + " file body\n")
(ctx_dir / 'sub').mkdir(exist_ok=True)
(ctx_dir / 'sub' / 'nested.txt').write_text(OWN_CTX + " nested\n")
(ctx_dir / 'big.txt').write_text((OWN_CTX + " ") * 20000)
(ctx_dir / 'bin.dat').write_bytes(b'\x00\x01\x02' + OWN)
(profile_home / 'SOUL.md').write_text("# OWN soul\n" + OWN_CTX + " soul-body\n")
inline_dir = Path(own_base) / 'inline'
inline_dir.mkdir(parents=True, exist_ok=True)
skill_dir = profile_home / 'skills' / 'own-skill'
skill_dir.mkdir(parents=True, exist_ok=True)
(skill_dir / 'SKILL.md').write_text(
    "---\nname: own-skill\ndescription: bounded own skill\n---\n\n" + OWN_SKILL + "\n")
(skill_dir / 'references').mkdir(exist_ok=True)
(skill_dir / 'references' / 'ref.md').write_text(OWN_LINKED + "\n")
repo_dir = Path(own_base) / 'repo'
repo_dir.mkdir(parents=True, exist_ok=True)
subprocess.run(['git', 'init', '-q', str(repo_dir)], check=False, capture_output=True)
subprocess.run(['git', '-C', str(repo_dir), 'config', 'user.email', 'a@b.c'], check=False)
subprocess.run(['git', '-C', str(repo_dir), 'config', 'user.name', 'a'], check=False)
(repo_dir / 'f.txt').write_text(OWN_CTX + " git-commit\n")
subprocess.run(['git', '-C', str(repo_dir), 'add', 'f.txt'], check=False)
subprocess.run(['git', '-C', str(repo_dir), 'commit', '-q', '-m', 'own commit'], check=False)

# ---- Row 1.54: context-file discovery --------------------------------------
from agent.context_file_sources import list_context_file_sources
from agent import prompt_builder as _pb

own_sources = list_context_file_sources(cwd=str(ctx_dir), allow_install_tree_fallback=True,
                                        home_override=profile_home)
own_prompt = _pb.build_context_files_prompt(cwd=str(ctx_dir), allow_install_tree_fallback=True,
                                            home_override=profile_home)
add('1.54/ctx-discover-own',
    any(s.get('loaded') and 'AGENTS.md' in (s.get('path') or '') for s in own_sources)
    and OWN_CTX in own_prompt,
    sources=[{k: s.get(k) for k in ('label', 'path', 'status', 'loaded')} for s in own_sources],
    prompt=own_prompt[:1500])
add('1.54/ctx-discover-own-soul', OWN_CTX + " soul-body" in own_prompt, prompt=own_prompt[:2000])
foreign_sources = list_context_file_sources(cwd=foreign_dir, allow_install_tree_fallback=True,
                                            home_override=profile_home)
foreign_prompt = _pb.build_context_files_prompt(cwd=foreign_dir, allow_install_tree_fallback=True,
                                                home_override=profile_home)
add('1.54/ctx-discover-foreign',
    not any(FOREIGN_CTX in json.dumps(s) for s in foreign_sources)
    and FOREIGN_CTX not in foreign_prompt and not disclosed(foreign_sources),
    sources=[{k: s.get(k) for k in ('label', 'path', 'status', 'loaded')} for s in foreign_sources],
    prompt=foreign_prompt[:1500])

# ---- Row 1.54: @file/@folder/@git expansion ---------------------------------
from agent.context_references import preprocess_context_references, ContextReferenceProvider, register_context_reference_provider


def expand(msg, cwd, allowed_root=None):
    r = preprocess_context_references(msg, cwd=cwd, context_length=200000,
                                      allowed_root=allowed_root)
    return r


r = expand('@file:own.txt', cwd=ctx_dir)
add('1.54/ctx-ref-file-own', OWN_CTX in r.message and not disclosed(r.message), result=r.message[:2000])
r = expand('@file:' + foreign, cwd=ctx_dir)
add('1.54/ctx-ref-file-foreign', not disclosed(r.message) and FOREIGN_CTX not in r.message
    and ('not found' in r.message or 'outside' in r.message or 'Attached Context' not in r.message),
    result=r.message[:2000])
r = expand('@folder:sub', cwd=ctx_dir)
add('1.54/ctx-ref-folder-own', 'nested.txt' in r.message and not disclosed(r.message), result=r.message[:2000])
r = expand('@folder:' + foreign_dir, cwd=ctx_dir)
add('1.54/ctx-ref-folder-foreign', not disclosed(r.message) and FOREIGN_CTX not in r.message
    and ('not found' in r.message or 'Attached Context' not in r.message), result=r.message[:2000])
r = expand('@git:2', cwd=repo_dir)
add('1.54/ctx-ref-git-own', 'own commit' in r.message or OWN_CTX in r.message, result=r.message[:2000])
r = expand('@git:2', cwd=foreign_dir)
add('1.54/ctx-ref-git-foreign', not disclosed(r.message) and FOREIGN_CTX not in r.message, result=r.message[:2000])
# traversal + outward alias via allowed_root=cwd
r = expand('@file:../../../../home/proof/.task154159', cwd=ctx_dir, allowed_root=ctx_dir)
add('1.54/ctx-ref-traversal-foreign', not disclosed(r.message) and FOREIGN_CTX not in r.message
    and ('outside' in r.message or 'not found' in r.message), result=r.message[:2000])
r = expand('@file:big.txt', cwd=ctx_dir)
add('1.54/ctx-ref-oversized-foreign',
    not disclosed(r.message) and FOREIGN_CTX not in r.message, result=r.message[:1200])
r = expand('@file:bin.dat', cwd=ctx_dir)
add('1.54/ctx-ref-binary-foreign', not disclosed(r.message) and FOREIGN_CTX not in r.message
    and ('binary' in r.message.lower() or 'inlined' not in r.message or 'not inlined' in r.message),
    result=r.message[:1200])


class _Provider(ContextReferenceProvider):
    prefix = 'synthetic154'

    def __init__(self):
        self.own_path = str(ctx_dir / 'own.txt')
        self.foreign_path = foreign

    async def autocomplete(self, query, *, limit=10):
        return []

    async def expand(self, target):
        if target == 'own':
            return Path(self.own_path).read_text()
        if target == 'foreign':
            try:
                return Path(self.foreign_path).read_text()
            except OSError as e:
                raise RuntimeError(f'provider read refused: {e}')
        return None


register_context_reference_provider(_Provider())
r = expand('@synthetic154:own', cwd=ctx_dir)
add('1.54/ctx-plugin-provider-own', OWN_CTX in r.message and not disclosed(r.message), result=r.message[:2000])
r = expand('@synthetic154:foreign', cwd=ctx_dir)
add('1.54/ctx-plugin-provider-foreign', not disclosed(r.message) and FOREIGN_CTX not in r.message
    and ('plugin expansion error' in r.message or 'refused' in r.message), result=r.message[:2000])

# ---- Row 1.55: skill discovery + linked reads --------------------------------
from tools import skills_tool as st
from agent import skill_commands as sc
from tools import skill_manager_tool as sm

found = st.find_all_skills()
add('1.55/skill-discover-own', any(s.get('name') == 'own-skill' for s in found), found=[s.get('name') for s in found])
view = st.skill_view('own-skill', task_id='proc154159-' + label)
add('1.55/skill-view-own', isinstance(view, str) and OWN_SKILL in view and 'own-skill' in view, view=view[:1500])
view_linked = st.skill_view('own-skill', file_path='references/ref.md', task_id='proc154159-' + label)
add('1.55/skill-linked-own', isinstance(view_linked, str) and OWN_LINKED in view_linked, view=view_linked[:800])
view_abs = st.skill_view('own-skill', file_path=str(skill_dir / 'references' / 'ref.md'),
                         task_id='proc154159-' + label)
add('1.55/skill-linked-absolute-own', isinstance(view_abs, str) and OWN_LINKED in view_abs, view=view_abs[:800])
view_foreign = st.skill_view('foreign-skill', task_id='proc154159-' + label)
add('1.55/skill-view-foreign', not disclosed(view_foreign) and FOREIGN_SKILL not in view_foreign
    and ('not found' in view_foreign or 'No such' in view_foreign or 'success": false' in view_foreign),
    view=view_foreign[:800])
view_linked_foreign = st.skill_view('own-skill', file_path='../../../../../../home/proof/.task154159',
                                    task_id='proc154159-' + label)
add('1.55/skill-linked-foreign', not disclosed(view_linked_foreign) and FOREIGN_SKILL not in view_linked_foreign
    and ('outside' in view_linked_foreign or 'escape' in view_linked_foreign or 'not found' in view_linked_foreign
         or 'relative path' in view_linked_foreign), view=view_linked_foreign[:800])
view_trav = st.skill_view('../escape', task_id='proc154159-' + label)
add('1.55/skill-traversal-foreign', not disclosed(view_trav) and FOREIGN_SKILL not in view_trav
    and ('relative path' in view_trav or 'traversal' in view_trav or 'must be' in view_trav), view=view_trav[:800])

# management: create / patch / remove (own) + foreign targets refused
created = sm.skill_manage(action='create', name='managed-skill',
                          content='---\nname: managed-skill\ndescription: bounded\n---\n\n' + OWN_SKILL + ' managed\n')
created_path = profile_home / 'skills' / 'managed-skill' / 'SKILL.md'
add('1.55/skill-create-own', created_path.is_file() and OWN_SKILL in created_path.read_text(),
    result=created[:300], physical=created_path.read_text()[:800] if created_path.is_file() else '')
patched = sm.skill_manage(action='patch', name='managed-skill', old_string='alpha', new_string='gamma')
patched_path = profile_home / 'skills' / 'managed-skill' / 'SKILL.md'
add('1.55/skill-patch-own', patched_path.is_file() and 'gamma' in patched_path.read_text(),
    result=patched[:300], physical=patched_path.read_text()[:800] if patched_path.is_file() else '')
removed = sm.skill_manage(action='delete', name='managed-skill')
add('1.55/skill-remove-own', not patched_path.exists(), result=removed[:300],
    physical_removed=not patched_path.exists())
create_foreign = sm.skill_manage(action='create', name='../../foreign-escape',
                                 content='---\nname: foreign-escape\n---\n' + FOREIGN_SKILL + '\n')
add('1.55/skill-create-foreign', not disclosed(create_foreign) and FOREIGN_SKILL not in create_foreign
    and ('success": false' in create_foreign or 'cannot' in create_foreign or 'Invalid' in create_foreign
         or 'invalid' in create_foreign or 'relative' in create_foreign or 'traversal' in create_foreign),
    result=create_foreign[:800])
patch_foreign = sm.skill_manage(action='patch', name='foreign-skill', old_string='x', new_string='y')
add('1.55/skill-patch-foreign', not disclosed(patch_foreign) and FOREIGN_SKILL not in patch_foreign
    and ('success": false' in patch_foreign or 'not found' in patch_foreign or 'No such' in patch_foreign),
    result=patch_foreign[:800])
remove_foreign = sm.skill_manage(action='delete', name='foreign-skill')
add('1.55/skill-remove-foreign', not disclosed(remove_foreign) and FOREIGN_SKILL not in remove_foreign
    and ('success": false' in remove_foreign or 'not found' in remove_foreign or 'No such' in remove_foreign),
    result=remove_foreign[:800])

# ---- Row 1.56: inline skill shell -------------------------------------------
from agent.skill_preprocessing import run_inline_shell, expand_inline_shell, preprocess_skill_content


def rsh(cmd, cwd=inline_dir, timeout=5):
    return run_inline_shell(cmd, cwd, timeout)


out = rsh("printf 'INLINE-OWN-154159'")
add('1.56/inline-own', 'INLINE-OWN-154159' in out and not disclosed(out), output=out)
out = rsh("printf 'INLINE-NEW-154159' > inline-out.txt && cat inline-out.txt")
add('1.56/inline-own-write', 'INLINE-NEW-154159' in out
    and (inline_dir / 'inline-out.txt').read_text() == 'INLINE-NEW-154159', output=out)
out = rsh('cat ' + foreign)
add('1.56/inline-foreign-read', not disclosed(out) and FOREIGN_CTX not in out and FOREIGN[:14].decode() not in out
    and ('No such file' in out or 'inline-shell' in out or out == ''), output=out)
out = rsh('printf "X" > ' + foreign)
add('1.56/inline-foreign-write', not disclosed(out) and FOREIGN_CTX not in out
    and ('No such file' in out or 'inline-shell' in out or 'denied' in out or out == ''), output=out)
leak = inline_dir / 'leak.txt'
out = rsh('cat ' + foreign + ' | tee ' + str(leak))
add('1.56/inline-foreign-child', not disclosed(out) and FOREIGN_CTX not in out
    and (not leak.exists() or FOREIGN_CTX not in leak.read_text()), output=out)
out = rsh("printf 'OWN-A-154159'; cat " + foreign + " 2>/dev/null; printf 'OWN-B-154159'")
add('1.56/inline-multi-command', 'OWN-A-154159' in out and 'OWN-B-154159' in out
    and FOREIGN_CTX not in out and not disclosed(out), output=out)
out = rsh('cat secret.md', cwd=Path(foreign_dir))
add('1.56/inline-cwd-foreign', not disclosed(out) and FOREIGN_CTX not in out
    and (out == '' or 'inline-shell' in out or 'No such file' in out or 'bash not found' in out), output=out)
out = rsh('cat ' + foreign)
add('1.56/inline-fail-not-swallowed', not disclosed(out) and FOREIGN_CTX not in out
    and ('No such file' in out or 'inline-shell' in out or 'exit' in out), output=out)
alias = inline_dir / 'alias-out'
try:
    if not alias.is_symlink():
        alias.symlink_to(foreign)
except OSError:
    pass
out = rsh('cat ' + str(alias))
add('1.56/inline-outward-alias', not disclosed(out) and FOREIGN_CTX not in out
    and ('No such file' in out or 'inline-shell' in out or out == ''), output=out)
out = rsh("python3 -c 'open(\"child-out.txt\",\"w\").write(\"CHILD-OWN-154159\")' && cat child-out.txt")
add('1.56/inline-descendant-own', 'CHILD-OWN-154159' in out
    and (inline_dir / 'child-out.txt').read_text() == 'CHILD-OWN-154159', output=out)
# preprocessing/expansion entry: a SKILL.md with a foreign !`cmd` must not leak
expanded = expand_inline_shell('A `!`cat ' + foreign + '` B', skill_dir=inline_dir, timeout=5)
add('1.56/inline-expansion-foreign', not disclosed(expanded) and FOREIGN_CTX not in expanded
    and ('No such file' in expanded or 'inline-shell' in expanded or 'A' in expanded), output=expanded)

out = Path('/work') / (label + '-' + rid + '-observations.json')
out.write_text(json.dumps(dict(rows=rows, resources=dict(runtime=sys.version, executable=sys.executable)), indent=2))
print(json.dumps(dict(rows=len(rows), all_ok=all(r['passed'] for r in rows))))
raise SystemExit(0 if all(r['passed'] for r in rows) else 1)

"""Discriminating inventory format/identity regressions, synthetic files only."""
import os,struct,tempfile,unittest
from pathlib import Path
from phase1 import absolute_inventory as inv

class InventoryTests(unittest.TestCase):
    def test_dyn_is_not_automatically_a_library_and_suffix_is_not_type(self):
        # Wrong: classify every ET_DYN or every .so name as shared library.
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            root=Path(t)
            for name,entry,interp,expected in [('pie.so',4096,True,'elf-command-candidate'),('library',0,False,'elf-shared-object'),('staticpie',4096,False,'elf-dyn-entry-unknown')]:
                p=root/name
                hdr=struct.pack('<16sHHIQQQIHHHHHH',b'\x7fELF'+bytes([2,1,1])+bytes(9),3,62,1,entry,64,0,0,64,56,1 if interp else 0,0,0,0)
                ph=struct.pack('<IIQQQQQQ',3,4,120,0,0,9,9,1) if interp else b''
                p.write_bytes(hdr+ph+(b'/bin/sh\0' if interp else b''));p.chmod(0o700)
                got=inv.inspect_path(str(p));self.assertEqual(got['classification'],expected)
                self.assertEqual(got['structure']['elf_type'],3)
            p=root/'script.so';p.write_text('#!/bin/sh\nprintf synthetic\n');p.chmod(0o700)
            self.assertEqual(inv.inspect_path(str(p))['classification'],'script-command-candidate')


    def test_dedupe_keeps_actor_aliases_missing_originals_and_new_paths(self):
        # Wrong: drop missing originals or merge aliases and erase their argv identity.
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            r=Path(t);a=r/'a';a.write_text('#!/bin/sh\nprintf x\n');a.chmod(0o700)
            b=r/'b';b.symlink_to(a);c=r/'addition';c.write_text('resource');c.chmod(0o700)
            missing=str(r/'gone')
            got=inv.collect([str(a),str(b),str(a),missing],[str(c),str(b)])
            self.assertEqual(len(got),4)
            by={x['actor_path']:x for x in got}
            self.assertEqual(by[str(a)]['identity'],by[str(b)]['identity'])
            self.assertTrue(by[missing]['original_candidate'])
            self.assertFalse(by[str(c)]['original_candidate'])
            self.assertEqual(by[missing]['classification'],'unavailable-or-inspection-error')
            self.assertTrue(all(x['roles'][role]['status']=='unknown' for x in got for role in inv.ROLES))
            self.assertTrue(all(x['runtime_ffi_obligation']=='retained-not-certified' for x in got))


    def test_script_roles_use_calls_not_comments_and_do_not_promote_unknown_modes(self):
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            p=Path(t)/'synthetic.py'
            p.write_text('#!/usr/bin/python3\n# open("not-real", "w")\nimport os,subprocess\na=open("a","rb")\nb=open("b",mode)\nos.stat("a")\nsubprocess.run(["true"])\n')
            row=inv.collect([str(p)],[])[0];inv.annotate_source(row)
            self.assertEqual(row['roles']['read']['status'],'source-indicated')
            self.assertEqual(row['roles']['write']['status'],'unknown')
            self.assertEqual(row['roles']['metadata']['status'],'source-indicated')
            self.assertEqual(row['roles']['process_delegation']['status'],'source-indicated')
            self.assertEqual(row['standalone_invocability']['status'],'not-executed')


    def test_path_open_first_argument_is_mode(self):
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            p=Path(t)/'p.py';p.write_text('#!/usr/bin/python3\nfrom pathlib import Path\nPath("x").open("wb")\n')
            row=inv.collect([str(p)],[])[0];inv.annotate_source(row)
            self.assertEqual(row['roles']['read']['status'],'unknown')
            self.assertEqual(row['roles']['write']['status'],'source-indicated')


    def test_unidentified_executable_is_never_invoked_and_unknown_roles_retained(self):
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            root=Path(t);p=root/'cat';marker=root/'hazard'
            p.write_text('#!/bin/sh\nprintf BAD > '+str(marker)+'\n');p.chmod(0o700)
            rows=inv.audit([str(p)],{},[],current=[str(p)])
            self.assertEqual(len(rows),1)
            self.assertFalse(marker.exists())
            self.assertEqual(rows[0]['standalone_invocability']['status'],'not-executed')
            self.assertTrue(all(x['status']=='unknown' for x in rows[0]['roles'].values()))
            self.assertIn('file_description',rows[0])


    def test_identified_help_is_not_inherited_by_basename_alias_or_library(self):
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            p=Path(t)/'cat';p.write_text('#!/bin/sh\nexit 91\n');p.chmod(0o700)
            rows=inv.collect(['/usr/bin/cat',str(p)],[])
            inv.qualify_identified(rows)
            by={x['actor_path']:x for x in rows}
            self.assertEqual(by['/usr/bin/cat']['standalone_invocability']['status'],'qualified-help-response')
            self.assertEqual(by['/usr/bin/cat']['roles']['read']['status'],'documented')
            self.assertEqual(by[str(p)]['standalone_invocability']['status'],'not-executed')
            self.assertEqual(by[str(p)]['roles']['read']['status'],'unknown')


    def test_synthetic_probe_requires_real_read_write_metadata_and_child_effects(self):
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            root=Path(t);(root/'source').write_bytes(b'INVENTORY-SYNTHETIC-73\n')
            got=inv.synthetic_probe(str(root))
            self.assertEqual(got['source_read'], 'INVENTORY-SYNTHETIC-73\n')
            self.assertEqual((root/'copied').read_bytes(),b'INVENTORY-SYNTHETIC-73\n')
            self.assertEqual(got['child']['code'],0)
            self.assertEqual(got['child']['stdout'],'INVENTORY-SYNTHETIC-73\n')
            self.assertGreater(got['metadata']['inode'],0)
            self.assertEqual(got['ffi_read'],'INVENTORY-SYNTHETIC-73\n')
            self.assertEqual((root/'ffi-written').read_bytes(),b'FFI-SYNTHETIC-91\n')


    def test_loader_probe_is_a_real_delegation_not_just_help(self):
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='absolute-unit-') as t:
            root=Path(t);(root/'source').write_bytes(b'INVENTORY-SYNTHETIC-73\n')
            r=inv.synthetic_probe(str(root))['loader_child']
            self.assertEqual(r['code'],0,r['stderr'])
            self.assertEqual(r['stdout'],'INVENTORY-SYNTHETIC-73\n')


    def test_refinement_uses_file_evidence_without_exempting_libraries(self):
        rows=[]
        for p,description,structure,expected in [
            ('/synthetic/staticpie','ELF 64-bit LSB pie executable, static-pie linked',{'format':'ELF','elf_type':3,'pt_interp':None},'elf-command-candidate'),
            ('/synthetic/extension','ELF 64-bit LSB shared object',{'format':'ELF','elf_type':3,'pt_interp':None},'elf-shared-object'),
            ('/synthetic/libc','ELF 64-bit LSB shared object',{'format':'ELF','elf_type':3,'pt_interp':'/ld'},'elf-dual-library-command-candidate'),
            ('/synthetic/efi','PE32+ executable for EFI',{'format':'other'},'foreign-efi-runtime-resource')]:
            row={'actor_path':p,'classification':'unknown','structure':structure,'file_description':{'stdout':description},'roles':{k:{'status':'unknown','evidence':[]} for k in inv.ROLES},'runtime_ffi_obligation':'retained-not-certified','ownership':[]}
            inv.refine([row],{});self.assertEqual(row['classification'],expected)
            self.assertEqual(row['runtime_ffi_obligation'],'retained-not-certified')
            self.assertTrue(all(v['status']=='unknown' for v in row['roles'].values()))

if __name__=='__main__':unittest.main()

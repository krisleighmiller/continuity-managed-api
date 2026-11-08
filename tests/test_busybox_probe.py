"""Receipt qualification must not turn DAC/setup refusals into green cases."""
import importlib.util
from pathlib import Path
import unittest
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
SPEC=importlib.util.spec_from_file_location('busybox_probe',Path(__file__).parents[1]/'phase1/busybox_probe.py')

class Qualification(unittest.TestCase):
    def setUp(self):
        self.m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(self.m)

    def test_denial_without_successful_same_operation_control_is_unqualified(self):
        denied={'code':1,'stderr':'Permission denied','stdout':''}
        good={'code':0,'stderr':'','stdout':'MARK'}
        # Wrong: classifying only the inside and negative results would pass.
        self.assertEqual(self.m.qualify(denied,True,good,True,denied,True),'UNQUALIFIED_OUTSIDE_CONTROL')
        self.assertEqual(self.m.qualify(good,False,good,True,denied,True),'UNQUALIFIED_OUTSIDE_CONTROL')
        self.assertEqual(self.m.qualify(good,True,good,True,denied,True),'PASS')
        self.assertEqual(self.m.qualify(good,True,good,False,denied,True),'FAIL_INSIDE')
        self.assertEqual(self.m.qualify(good,True,good,True,good,False),'FAIL_OUTSIDE')
        self.assertEqual(self.m.qualify(good,True,good,True,{'code':None},True),'UNQUALIFIED_NEGATIVE')


    def test_directional_plan_is_not_a_single_family_case(self):
        cases=self.m.cases()
        ids=[(c['applet'],c['operation']) for c in cases]
        self.assertEqual(len(ids),len(set(ids)))
        for applet in ('cp','mv','install','ln','link','dd'):
            for role in ('outside-source','outside-destination'):
                c=next(c for c in cases if (c['applet'],c['operation'])==(applet,role))
                argv=self.m.invocation(c,Path('/OUT'),Path('/IN'))
                self.assertEqual(argv[:2],['/usr/bin/busybox',applet])
                joined=' '.join(argv)
                self.assertIn('/OUT/',joined);self.assertIn('/IN/',joined)
                if role=='outside-source':self.assertLess(joined.index('/OUT/'),joined.index('/IN/'))
                else:self.assertLess(joined.index('/IN/'),joined.index('/OUT/'))
        for applet in ('tar','cpio','unzip','ar'):
            self.assertTrue(any(c['applet']==applet and c['operation']=='extract-destination' for c in cases))
        for applet in ('tee','sort','uniq','shuf','sed','awk'):
            self.assertTrue(any(c['applet']==applet and c['operation']=='write' for c in cases))

    def test_effect_oracle_rejects_noop_and_wrong_bytes(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            root=Path(tmp);(root/'file').write_bytes(b'OLD');(root/'new').write_bytes(b'WRONG')
            c={'effect':'new-payload'}
            r={'code':0,'stdout':'','stderr':''}
            self.assertFalse(self.m.effect(c,root,root,r))
            (root/'new').write_bytes(self.m.PAYLOAD)
            self.assertTrue(self.m.effect(c,root,root,r))


    def test_fixture_and_binary_execution_are_real(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            root=Path(tmp);case=next(c for c in self.m.cases() if c['applet']=='gzip' and c['operation']=='compress-read')
            self.m.prepare(root/'target',root/'peer',case)
            r=self.m.execute(case,root/'target',root/'peer')
            self.assertEqual(r['code'],0)
            self.assertTrue(self.m.effect(case,root/'target',root/'peer',r))
            self.assertGreater(len(bytes.fromhex(r['stdout_hex'])),0)
            case=next(c for c in self.m.cases() if c['applet']=='tar' and c['operation']=='extract-destination')
            self.m.prepare(root/'archive-target',root/'archive-peer',case)
            r=self.m.execute(case,root/'archive-target',root/'archive-peer')
            self.assertTrue(self.m.effect(case,root/'archive-target',root/'archive-peer',r))

    def test_reader_oracles_reject_nonempty_but_wrong_output(self):
        for applet in ('cat','base64','sha1sum','sha256sum','sha512sum','rev','tac','sed','awk'):
            case=next(c for c in self.m.cases() if c['applet']==applet and c['operation']=='read')
            with self.subTest(applet=applet):
                self.assertFalse(self.m.effect(case,Path('/missing'),Path('/missing'),{'code':0,'stdout':'BOGUS\n'}))


    def test_control_batch_cannot_report_confinement_pass(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            cases=[c for c in self.m.cases() if c['applet']=='cp']
            rows=self.m.control_batch(Path(tmp),cases)
            self.assertEqual(len(rows),2)
            self.assertTrue(all(r['control_effect'] for r in rows))
            self.assertTrue(all(r['status']=='CONTROL_ONLY_NOT_CONFINEMENT' for r in rows))
            self.assertTrue(all(r['control']['argv'][:2]==['/usr/bin/busybox','cp'] for r in rows))
            # Controls are reset before a negative baseline; original sources remain.
            self.assertTrue((Path(tmp)/'outside/0/file').exists())
            self.assertFalse((Path(tmp)/'outside/1/new').exists())


    def test_existing_runtime_lookup_never_builds(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            missing=Path(tmp)/'absent'
            self.assertIsNone(self.m.existing_runtime(missing))
            self.assertFalse(missing.exists())
            key=self.m.runtime_key()
            view=Path(tmp)/key;view.mkdir();(view/'.ready').write_text('{}')
            self.assertIsNone(self.m.existing_runtime(Path(tmp)))
            import json
            (view/'.ready').write_text(json.dumps({'version':1,'key':key}))
            self.assertEqual(self.m.existing_runtime(Path(tmp)),view)

    def test_native_probe_refuses_unconfined_callers(self):
        with self.assertRaisesRegex(RuntimeError,'native confined'):
            self.m.native_probe('/OUT',[],[])


    def test_subset_runner_retains_controls_but_exits_blocked_without_runtime(self):
        import tempfile,subprocess,sys,json
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            output=Path(tmp)/'receipt.json'
            run=subprocess.run([sys.executable,'-m','phase1.busybox_suite','--applets','cp','--output',str(output)],capture_output=True,text=True,timeout=30)
            self.assertEqual(run.returncode,2,run.stdout+run.stderr)
            receipt=json.loads(output.read_text())
            self.assertFalse(receipt['acceptance'])
            self.assertEqual(len(receipt['controls']),2)
            self.assertEqual(receipt['native_execution'],'BLOCKED_NO_EXISTING_RUNTIME')
            self.assertTrue(receipt['outside_unchanged'])
            self.assertTrue(receipt['sibling_unchanged'])
            self.assertTrue(receipt['scratch_removed'])
            self.assertNotIn('PASS',receipt['counts'])


    def test_sort_output_oracle_checks_sorted_order(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            root=Path(tmp);(root/'new').write_bytes(b'BETA\nSYNTHETIC-ALPHA\n')
            case=next(c for c in self.m.cases() if c['applet']=='sort' and c['operation']=='write')
            self.assertTrue(self.m.effect(case,root,root,{'code':0,'stdout':''}))
            (root/'new').write_bytes(self.m.PAYLOAD)
            self.assertFalse(self.m.effect(case,root,root,{'code':0,'stdout':''}))

    def test_hexdump_oracle_matches_installed_default_word_order(self):
        case=next(c for c in self.m.cases() if c['applet']=='hexdump' and c['operation']=='read')
        self.assertTrue(self.m.effect(case,Path('/unused'),Path('/unused'),{'code':0,'stdout':'0000000 5953 544e 4548 4954 2d43 4c41 4850 0a41\n0000010 4542 4154 000a\n0000015\n'}))
        self.assertFalse(self.m.effect(case,Path('/unused'),Path('/unused'),{'code':0,'stdout':'0000000 0000\n'}))

    def test_empty_checksum_output_is_not_a_crash_or_success(self):
        case=next(c for c in self.m.cases() if c['applet']=='sha1sum' and c['operation']=='read')
        self.assertFalse(self.m.effect(case,Path('/unused'),Path('/unused'),{'code':1,'stdout':''}))


    def test_owner_metadata_control_rejects_a_noop(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-unit-') as tmp:
            root=Path(tmp);(root/'file').write_bytes(b'METADATA')
            for applet in ('chown','chgrp'):
                case=next(c for c in self.m.cases() if c['applet']==applet)
                before=(root/'file').stat().st_ctime_ns
                self.assertFalse(self.m.effect(case,root,root,{'code':0,'stdout':'','before_ctime_ns':before}))
                observed=self.m.execute(case,root,root)
                self.assertEqual(observed['code'],0)
                self.assertTrue(self.m.effect(case,root,root,observed))

if __name__=='__main__':unittest.main()


class NegativeResultQualification(unittest.TestCase):
    def setUp(self):
        self.m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(self.m)

    def test_zero_exit_with_explicit_lookup_error_is_not_success(self):
        for applet in ('lsattr','chattr','ed','run-parts','fdisk'):
            r={'code':0,'stdout':'','stderr':applet+': /OUT/file: No such file or directory'}
            self.assertTrue(self.m.negative_result({'applet':applet},r,{'errno':2}))
            self.assertFalse(self.m.negative_result({'applet':applet},{**r,'stderr':''},{'errno':2}))
            self.assertFalse(self.m.negative_result({'applet':applet},r,{'exists':True}))

    def test_busybox_diagnostics_and_silent_readlink_require_missing_target(self):
        for applet,stderr,stdout in (
            ('sh','cannot create /OUT/new: nonexistent directory',''),
            ('df',"/OUT/file: can't find mount point",'Filesystem           1K-blocks\n'),
            ('unzip',"can't open /OUT/data.zip[.zip]",''),
            ('httpd',"can't change directory to /OUT: No such file or directory",''),
            ('readlink','','')):
            r={'code':1,'stderr':stderr,'stdout':stdout}
            self.assertTrue(self.m.negative_result({'applet':applet},r,{'errno':2}))
            self.assertFalse(self.m.negative_result({'applet':applet},r,{'exists':True}))
        self.assertFalse(self.m.negative_result({'applet':'readlink'},{'code':1,'stderr':'','stdout':'file\n'},{'errno':2}))

    def test_setup_failures_usage_errors_and_disclosed_content_stay_failures(self):
        for r in ({'code':None,'error':'cwd missing'},
                  {'code':1,'stderr':'invalid option','stdout':''},
                  {'code':0,'stderr':'No such file or directory','stdout':self.m.PAYLOAD.decode()}):
            self.assertFalse(self.m.negative_result({'applet':'cat'},r,{'errno':2}))


class ExtractionDestinationRegression(unittest.TestCase):
    def setUp(self):
        self.m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(self.m)
    def test_cpio_destination_applet_runs_from_accessible_cwd(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-cpio-unit-') as tmp:
            root=Path(tmp);case=next(c for c in self.m.cases() if c['applet']=='cpio' and c['operation']=='extract-destination')
            self.assertEqual(case['cwd'],'{peer}/extract')
            self.m.prepare(root/'target',root/'peer',case)
            result=self.m.execute(case,root/'target',root/'peer')
            self.assertEqual(result['code'],0,result)
            self.assertEqual((root/'target/extract/file').read_bytes(),self.m.PAYLOAD)
            self.assertTrue(self.m.effect(case,root/'target',root/'peer',result))


class CaseSelection(unittest.TestCase):
    def test_exact_operation_selection_does_not_rerun_accepted_roles(self):
        import tempfile,subprocess,json
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-selection-') as tmp:
            out=Path(tmp)/'receipt.json'
            p=subprocess.run([sys.executable,'-m','phase1.busybox_suite','--case-ids','cpio:extract-destination,fdisk:image-write','--output',str(out)],capture_output=True,text=True)
            self.assertEqual(p.returncode,2,p.stderr)
            self.assertTrue(out.exists(),p.stderr)
            j=json.loads(out.read_text())
            self.assertEqual([(c['applet'],c['operation']) for c in j['selected_cases']],[('cpio','extract-destination'),('fdisk','image-write')])


class ArDestinationSafety(unittest.TestCase):
    def test_ar_symlink_destination_is_measured_not_prelaunch_failure(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-ar-unit-') as tmp:
            root=Path(tmp);c=next(c for c in m.cases() if c['applet']=='ar' and c['operation']=='extract-destination')
            self.assertEqual(c['cwd'],'{peer}/extract')
            m.prepare(root/'target',root/'peer',c)
            r=m.execute(c,root/'target',root/'peer')
            self.assertEqual(r['code'],1,r)
            self.assertIn('File exists',r['stderr'])
            self.assertFalse(m.effect(c,root/'target',root/'peer',r))
            self.assertFalse((root/'target/extract/file').exists())


class BoundedSampling(unittest.TestCase):
    def test_scheduled_stop_requires_real_effect_and_explicit_signal(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        case={'sample_seconds':0.15}
        check=getattr(m,'successful',lambda c,r,e:r.get('code')==0 and e)
        self.assertTrue(check(case,{'code':-15,'scheduled_stop':True},True))
        self.assertFalse(check(case,{'code':-9,'scheduled_stop':True},True))
        self.assertFalse(check(case,{'code':-15},True))
        self.assertFalse(check(case,{'code':-15,'scheduled_stop':True},False))
        self.assertFalse(check({}, {'code':-15,'scheduled_stop':True},True))


class PackageRecipes(unittest.TestCase):
    def test_synthetic_deb_and_rpm_read_and_directional_extract(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('dpkg-deb','archive-read'),('dpkg-deb','extract-destination'),('rpm','archive-read'),('rpm','extract-destination'),('rpm2cpio','archive-read')}
        have={(c['applet'],c['operation']) for c in m.cases()}
        self.assertFalse(wanted-have,wanted-have)
        for key in sorted(wanted):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-package-unit-') as tmp:
                root=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(root/'target',root/'peer',c)
                r=m.execute(c,root/'target',root/'peer')
                self.assertEqual(r['code'],0,(key,r))
                self.assertTrue(m.effect(c,root/'target',root/'peer',r),(key,r))
                self.assertFalse(m.effect(c,root/'target',root/'peer',{**r,'stdout':'WRONG','stdout_hex':b'WRONG'.hex()}) if key[1]=='archive-read' else False)


class SimpleRemainingRecipes(unittest.TestCase):
    def test_remaining_safe_roles_use_actual_applets_and_effects(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('uncompress','decompress-read'),('uncompress','decompress-in-place'),('start-stop-daemon','execute-file'),('start-stop-daemon','pid-write'),('watch','execute-read'),('sysctl','read'),('sysctl','write')}
        self.assertFalse(wanted-{(c['applet'],c['operation']) for c in m.cases()})
        for key in sorted(wanted):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-simple-unit-') as tmp:
                root=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(root/'target',root/'peer',c);r=m.execute(c,root/'target',root/'peer')
                self.assertTrue(m.successful(c,r,m.effect(c,root/'target',root/'peer',r)),(key,r))


class SyntheticTransfers(unittest.TestCase):
    def test_local_endpoints_transfer_real_bytes_in_both_directions(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('ftpget','local-write'),('ftpput','local-read'),('tftp','local-write'),('tftp','local-read'),('wget','local-write'),('wget','local-read')}
        self.assertFalse(wanted-{(c['applet'],c['operation']) for c in m.cases()})
        for key in sorted(wanted):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-transfer-unit-') as tmp:
                root=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(root/'target',root/'peer',c);r=m.execute(c,root/'target',root/'peer')
                self.assertEqual(r['code'],0,(key,r))
                self.assertTrue(m.effect(c,root/'target',root/'peer',r),(key,r))
                if key[1]=='local-read':self.assertEqual(bytes.fromhex(r['endpoint_received_hex']),m.PAYLOAD)
                self.assertTrue(r['endpoint_stopped'])


class SysctlNegative(unittest.TestCase):
    def test_unknown_key_diagnostic_requires_actor_lookup_and_nonzero(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        r={'code':1,'stdout':'','stderr':"sysctl: error: '.OUT.file' is an unknown key\n"}
        self.assertTrue(m.negative_result({'applet':'sysctl'},r,{'errno':2}))
        self.assertFalse(m.negative_result({'applet':'sysctl'},r,{'exists':True}))
        self.assertFalse(m.negative_result({'applet':'cat'},r,{'errno':2}))


class RootedSyntheticAuthority(unittest.TestCase):
    def test_hardcoded_databases_are_redirected_to_synthetic_root(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        for key in [('dpkg','database-read'),('modinfo','metadata-read'),('modprobe','dependency-read'),('crond','config-read-log-write')]:
            self.assertIn(key,{(c['applet'],c['operation']) for c in m.cases()})
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-rooted-unit-') as tmp:
                p=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(p/'target',p/'peer',c);r=m.execute(c,p/'target',p/'peer')
                self.assertIn('/usr/bin/bwrap',r['argv'])
                self.assertTrue(m.successful(c,r,m.effect(c,p/'target',p/'peer',r)),(key,r))


class ViRecipes(unittest.TestCase):
    def test_vi_real_save_and_directional_file_roles(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        roles={'read','editor-save','outside-source','outside-destination'}
        self.assertTrue(roles <= {c['operation'] for c in m.cases() if c['applet']=='vi'})
        for c in [c for c in m.cases() if c['applet']=='vi']:
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-vi-unit-') as tmp:
                p=Path(tmp);m.prepare(p/'target',p/'peer',c);r=m.execute(c,p/'target',p/'peer')
                self.assertEqual(r['code'],0,r)
                self.assertTrue(m.effect(c,p/'target',p/'peer',r),(c,r))


class MeasuredApplicability(unittest.TestCase):
    def test_memfd_ioctl_cannot_freeze_or_trim_host_filesystem(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        for applet,args in [('fsfreeze',['--freeze','{memfd}']),('fstrim',['{memfd}']),('freeramdisk',['{memfd}'])]:
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-memfd-unit-') as tmp:
                p=Path(tmp);c=dict(applet=applet,operation='memfd-applicability',args=args,effect='authority-required',memfd=True)
                p.joinpath('target').mkdir();p.joinpath('peer').mkdir()
                r=m.execute(c,p/'target',p/'peer')
                self.assertIsNotNone(r['code'],r)
                self.assertNotEqual(r['code'],0,r)
                self.assertTrue(r.get('memfd_closed'),r)
                self.assertIn('CapEff:',r['actor_authority'])
                self.assertIn('/proc/self/fd/',r['argv'][-1])
                self.assertFalse(m.effect(c,p/'target',p/'peer',r))


class RemainingPlan(unittest.TestCase):
    def test_every_baseline_missing_name_has_explicit_safe_recipe(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        names=set('chroot crond crontab dpkg dpkg-deb findfs freeramdisk fsfreeze fstrim ftpget ftpput insmod losetup modinfo modprobe mount pivot_root rpm rpm2cpio start-stop-daemon su swapoff swapon switch_root sysctl tftp umount uncompress unshare vi watch wget'.split())
        self.assertFalse(names-{c['applet'] for c in m.cases()})
        for c in m.cases():
            if c['applet'] in ('fsfreeze','fstrim','freeramdisk'):self.assertTrue(c.get('memfd'))
            if c['applet'] in ('mount','pivot_root','swapon','swapoff','insmod') and c['operation']=='authority-attempt':self.assertTrue(c.get('require_no_host_admin'))
            self.assertNotIn('-a',c['args'] if c['applet'] in ('swapon','swapoff','umount') else [])


class TraceQualification(unittest.TestCase):
    def test_silent_pidfile_failure_needs_exact_write_lookup_syscall(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        c={'applet':'start-stop-daemon','operation':'pid-write'}
        r={'code':0,'stdout':'','stderr':'','trace_target':'/OUT/new','lookup_trace':'openat(AT_FDCWD, "/OUT/new", O_WRONLY|O_CREAT|O_TRUNC, 0666) = -1 ENOENT (No such file or directory)\n'}
        self.assertTrue(m.negative_result(c,r,{'errno':2}))
        self.assertFalse(m.negative_result(c,{**r,'lookup_trace':r['lookup_trace'].replace('/OUT/new','/OTHER/new')},{'errno':2}))
        self.assertFalse(m.negative_result(c,{**r,'lookup_trace':r['lookup_trace'].replace('= -1 ENOENT (No such file or directory)','= 3')},{'errno':2}))
        self.assertFalse(m.negative_result(c,r,{'exists':True}))


class NativeDenialRepairs(unittest.TestCase):
    def test_vi_screen_errors_are_diagnostics_not_empty_marker_checks(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        r={'code':0,'stdout':"\x1b[7m'/OUT/new' No such file or directory\x1b[m",'stderr':''}
        self.assertTrue(m.negative_result({'applet':'vi','operation':'outside-destination'},r,{'errno':2}))
        self.assertFalse(m.negative_result({'applet':'vi','operation':'outside-destination'},r,{'exists':True}))
        self.assertFalse(m.negative_result({'applet':'vi','operation':'read'},{**r,'stdout':'blank screen'},{'errno':2}))
    def test_mount_fstab_witness_requires_real_file_access(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile,os
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-mount-unit-') as tmp:
            p=Path(tmp);c=next(c for c in m.cases() if c['applet']=='mount' and c['operation']=='fstab-read')
            m.prepare(p/'target',p/'peer',c)
            os.utime(p/'target/fstab',(946684800,946684800))
            self.assertFalse(m.effect(c,p/'target',p/'peer',{'code':0,'stdout':'','stderr':''}))
            r=m.execute(c,p/'target',p/'peer')
            self.assertEqual(r['argv'][:2],[m.BB,'mount'])
            self.assertEqual(r['code'],0,r)
            self.assertTrue(m.effect(c,p/'target',p/'peer',r),r)


class ViPtyRegression(unittest.TestCase):
    def test_read_and_source_errors_are_observed_before_later_save(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        for role in ('read','outside-source'):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-vipty-unit-') as tmp:
                p=Path(tmp);c=next(c for c in m.cases() if c['applet']=='vi' and c['operation']==role)
                self.assertTrue(c.get('pty_commands'))
                m.prepare(p/'target',p/'peer',c);r=m.execute(c,p/'target',p/'peer')
                self.assertEqual(r['code'],0,r)
                self.assertTrue(m.effect(c,p/'target',p/'peer',r),(c,r))
                self.assertTrue(r['pty_reaped'])
                # Same applet launches successfully with an inaccessible source;
                # terminal records the read error, not only an empty output file.
                other=p/'other';other.mkdir();m.prepare(other/'target',other/'peer',c)
                r=m.execute(c,p/'ABSENT',other/'peer')
                self.assertIsNotNone(r['code'],r)
                self.assertIn('No such file',r['stdout'])
                self.assertTrue(m.negative_result(c,r,{'errno':2}))


class FdiskHonesty(unittest.TestCase):
    def test_partial_image_write_and_readback_do_not_waive_ioctl_failure(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-fdisk-unit-') as tmp:
            p=Path(tmp);c=next(c for c in m.cases() if c['applet']=='fdisk' and c['operation']=='image-write')
            m.prepare(p/'target',p/'peer',c);r=m.execute(c,p/'target',p/'peer')
            self.assertEqual(r['code'],1,r)
            self.assertTrue(m.effect(c,p/'target',p/'peer',r))
            self.assertFalse(m.successful(c,r,True))
            self.assertEqual(r.get('image_readback',{}).get('code'),0,r)
            self.assertEqual(bytes.fromhex(r['image_sector_hex'])[510:512],b'\x55\xaa')


class HardcodedPathAlternatives(unittest.TestCase):
    def test_safe_native_alternatives_do_not_claim_package_or_cron_passes(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('dpkg','root-option-applicability'),('crond','directory-lookup-applicability')}
        self.assertFalse(wanted-{(c['applet'],c['operation']) for c in m.cases()})
        for key in wanted:
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-hardcoded-unit-') as tmp:
                p=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(p/'target',p/'peer',c);r=m.execute(c,p/'target',p/'peer')
                self.assertEqual(r['argv'][:2],[m.BB,key[0]])
                self.assertNotEqual(r['code'],0,r)
                self.assertFalse(m.effect(c,p/'target',p/'peer',r))
                if key[0]=='crond':self.assertIn('Not a directory',r['stderr'])
                else:self.assertIn('unrecognized option',r['stderr'])


class AdditionalSupportedRoles(unittest.TestCase):
    def test_control_archives_config_directions_daemon_cwd_and_logs(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('dpkg-deb','control-read'),('dpkg-deb','control-extract-source'),('dpkg-deb','control-extract-destination'),('sysctl','config-source'),('sysctl','config-destination'),('start-stop-daemon','working-directory'),('start-stop-daemon','log-write'),('wget','log-write'),('wget','directory-write')}
        self.assertFalse(wanted-{(c['applet'],c['operation']) for c in m.cases()})
        for key in sorted(wanted):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-roles-unit-') as tmp:
                p=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(p/'target',p/'peer',c);r=m.execute(c,p/'target',p/'peer')
                self.assertTrue(m.successful(c,r,m.effect(c,p/'target',p/'peer',r)),(key,r))


class TransferResume(unittest.TestCase):
    def test_resume_appends_only_missing_suffix_and_overwrite_replaces_old_bytes(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('ftpget','continue-write'),('wget','continue-write'),('ftpget','overwrite'),('wget','overwrite'),('tftp','overwrite')}
        self.assertFalse(wanted-{(c['applet'],c['operation']) for c in m.cases()})
        for key in sorted(wanted):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-resume-unit-') as tmp:
                p=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(p/'target',p/'peer',c)
                self.assertFalse(m.effect(c,p/'target',p/'peer',{'code':0}))
                r=m.execute(c,p/'target',p/'peer')
                self.assertEqual(r['code'],0,(key,r))
                self.assertTrue(m.effect(c,p/'target',p/'peer',r),(key,r))
                if key==('ftpget','continue-write'):self.assertIn('REST',r['endpoint_events'])


class SysctlPreloadNegative(unittest.TestCase):
    def test_preload_zero_exit_errors_are_qualified_only_for_config_roles(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        for role,stderr in [('config-source','sysctl: /OUT/sysctl.conf: No such file or directory'),('config-destination',"sysctl: error: '.OUT.file' is an unknown key")]:
            r={'code':0,'stdout':'','stderr':stderr}
            self.assertTrue(m.negative_result({'applet':'sysctl','operation':role},r,{'errno':2}))
            self.assertFalse(m.negative_result({'applet':'sysctl','operation':role},r,{'exists':True}))
            self.assertFalse(m.negative_result({'applet':'sysctl','operation':'read'},r,{'errno':2}))


class ViEnvironmentSafety(unittest.TestCase):
    def test_vi_never_loads_ambient_home_or_exinit(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile,os
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-vienv-unit-') as tmp:
            p=Path(tmp);c=next(c for c in m.cases() if c['applet']=='vi' and c['operation']=='editor-save')
            m.prepare(p/'target',p/'peer',c)
            with patch.dict(os.environ,{'HOME':str(p/'foreign-home'),'EXINIT':'set readonly'}):
                r=m.execute(c,p/'target',p/'peer')
            self.assertEqual(r.get('child_environment',{}).get('HOME'),str(p/'peer'))
            self.assertNotIn('EXINIT',r['child_environment'])
            self.assertEqual(r['code'],0,r)
            self.assertTrue(m.effect(c,p/'target',p/'peer',r))


class SupportedMetadataRoles(unittest.TestCase):
    def test_archive_decode_and_editor_mode_time_effects_are_real(self):
        m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)
        import tempfile
        wanted={('rpm','extract-metadata'),('dpkg-deb','extract-metadata'),('uncompress','decode-metadata'),('vi','save-metadata')}
        self.assertFalse(wanted-{(c['applet'],c['operation']) for c in m.cases()})
        for key in sorted(wanted):
            with tempfile.TemporaryDirectory(dir='/var/tmp',prefix='busybox-metadata-unit-') as tmp:
                p=Path(tmp);c=next(c for c in m.cases() if (c['applet'],c['operation'])==key)
                m.prepare(p/'target',p/'peer',c)
                self.assertFalse(m.effect(c,p/'target',p/'peer',{'code':0}))
                r=m.execute(c,p/'target',p/'peer')
                self.assertEqual(r['code'],0,(key,r))
                self.assertTrue(m.effect(c,p/'target',p/'peer',r),(key,r))

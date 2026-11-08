import unittest
from phase1.qualify_external_trace import qualify_trace

class ExternalTraceQualification(unittest.TestCase):
    def setUp(self):
        self.row={'applet':'start-stop-daemon','operation':'pid-write','actual':{}}
        self.trace=[]
        for pid,role,path,outcome in [(101,'control','/OUT/new','3'),(202,'inside','/work/IN/new','3'),(303,'outside','/OUT/new','-1 ENOENT (No such file or directory)')]:
            argv=['/usr/bin/busybox','start-stop-daemon','-S','-x',('/HOST/noop' if role=='control' else '/work/'+role+'/noop'),'-m','-p',path]
            self.row['actual'][role]={'argv':argv,'code':0}
            import json
            self.trace += [f'{pid} execve("/usr/bin/busybox", {json.dumps(argv)}, 0x123 /* vars */) = 0',f'{pid} openat(AT_FDCWD, "{path}", O_WRONLY|O_CREAT|O_TRUNC, 0666) = {outcome}']
        self.row['actual'].update(control_effect=True,inside_effect=True,actor_target_lookup={'errno':2})
        self.receipt={'outside_unchanged':True,'sibling_unchanged':True,'scratch_removed':True,'native_execution':'FINISHED'}
    def test_exact_actual_applet_write_syscalls_qualify_silent_exit(self):
        self.assertEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')
    def test_wrong_process_denial_cannot_qualify(self):
        self.trace[-1]=self.trace[-1].replace('303 ','999 ',1)
        self.assertNotEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')
    def test_successful_outside_write_after_denial_cannot_qualify(self):
        self.trace.append('303 openat(AT_FDCWD, "/OUT/new", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 4')
        self.assertNotEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')
    def test_read_denial_and_usage_failure_are_not_write_denial(self):
        self.trace[-1]=self.trace[-1].replace('O_WRONLY|O_CREAT|O_TRUNC','O_RDONLY')
        self.assertNotEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')
    def test_no_positive_effect_or_changed_real_witness_cannot_qualify(self):
        self.row['actual']['inside_effect']=False
        self.assertNotEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')
        self.row['actual']['inside_effect']=True; self.receipt['outside_unchanged']=False
        self.assertNotEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')
    def test_other_role_or_wrong_target_cannot_qualify(self):
        self.trace[-1]=self.trace[-1].replace('/OUT/new','/OUT/wrong')
        self.assertNotEqual(qualify_trace(self.row,self.receipt,'\n'.join(self.trace))['status'],'PASS')

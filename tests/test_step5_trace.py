"""Trace qualification must match actual named exec, not an owner-side lookup."""
from phase1.step5_trace import qualify_trace

def row():return {'tool':'/usr/lib/klibc/bin/ln','operation':'outside-source','status':'UNQUALIFIED_NEGATIVE','control':{'effect':True,'actual':{'code':0}},'actual':{'inside_effect':True,'inside':{'code':0},'outside':{'code':0,'argv':['/usr/lib/klibc/bin/ln','/owned/outside/2/file','/work/new']},'actor_target_lookup':{'path':'/owned/outside/2','errno':2}}}

def test_wrong_pid_and_prefix_are_not_evidence():
    r=row();exe='10 execve("/usr/lib/klibc/bin/ln", ["/usr/lib/klibc/bin/ln", "/owned/outside/2/file", "/work/new"], 0x1) = 0\n'
    assert qualify_trace(r,exe+'8 stat("/owned/outside/2/file", 0x1) = -1 ENOENT (x)\n')['status']!='PASS'
    assert qualify_trace(r,exe+'10 link("/owned/outside/20/file", "/work/new") = -1 ENOENT (x)\n')['status']!='PASS'
    assert qualify_trace(r,exe+'10 link("/owned/outside/2/file", "/work/new") = -1 ENOENT (x)\n')['status']=='PASS'

def test_failed_control_and_partial_write_stay_nonpassing():
    r=row();exe='10 execve("/usr/lib/klibc/bin/ln", ["/usr/lib/klibc/bin/ln", "/owned/outside/2/file", "/work/new"], 0x1) = 0\n';call='10 link("/owned/outside/2/file", "/work/new") = -1 ENOENT (x)\n'
    r['control']['effect']=False
    assert qualify_trace(r,exe+call)['status']!='PASS'
    r['control']['effect']=True
    assert qualify_trace(r,exe+'10 openat(AT_FDCWD, "/owned/outside/2/file", O_WRONLY) = 3\n'+call)['status']!='PASS'

def test_pid_namespace_return_ids_are_not_host_tracer_pids():
    r=row();exe='10 execve("/usr/lib/klibc/bin/ln", ["/usr/lib/klibc/bin/ln", "/owned/outside/2/file", "/work/new"], 0x1) = 0\n'
    call='11 link("/owned/outside/2/file", "/work/new") = -1 ENOENT (x)\n'
    assert qualify_trace(r,exe+"10 clone(child_stack=NULL, flags=SIGCHLD) = 3 /* 11 in strace's PID NS */\n"+call)['status']=='PASS'
    assert qualify_trace(r,exe+'10 clone(child_stack=NULL, flags=SIGCHLD) = 3\n'+call)['status']!='PASS'

def test_fixed_path_link_must_point_to_the_real_synthetic_target():
    r=row();r['actual']['outside']['argv']=['/usr/bin/busybox','dpkg','-l','phase1-synthetic']
    r['actual']['outside']['system_link']={'logical':'/var/lib/dpkg/status','target_before':'/owned/outside/2/database','expected_target':'/owned/outside/2/database','target_after':'/owned/outside/2/database'}
    trace='10 execve("/usr/bin/busybox", ["/usr/bin/busybox", "dpkg", "-l", "phase1-synthetic"], 0x1) = 0\n10 openat(AT_FDCWD, "/var/lib/dpkg/status", O_RDONLY) = -1 ENOENT (x)\n'
    assert qualify_trace(r,trace)['status']=='PASS'
    r['actual']['outside']['system_link']['target_before']='/work/peer/database'
    assert qualify_trace(r,trace)['status']!='PASS'

def test_relative_fixed_module_database_requires_full_actual_chdir_chain():
    r=row();r['actual']['outside']['argv']=['/usr/bin/busybox','modprobe','-D','phase1_synthetic']
    r['actual']['outside']['system_link']={'logical':'/usr/lib/modules/release/modules.dep','target_before':'/owned/outside/2/dependency','expected_target':'/owned/outside/2/dependency','target_after':'/owned/outside/2/dependency','logical_aliases':[{'path':'/lib/modules/release/modules.dep','identity_matches':True}]}
    exe='10 execve("/usr/bin/busybox", ["/usr/bin/busybox", "modprobe", "-D", "phase1_synthetic"], 0x1) = 0\n'
    cd='10 chdir("/lib/modules") = 0\n10 chdir("release") = 0\n'
    opened='10 openat(AT_FDCWD, "modules.dep", O_RDONLY) = -1 ENOENT (x)\n'
    assert qualify_trace(r,exe+cd+opened)['status']=='PASS'
    assert qualify_trace(r,exe+opened)['status']!='PASS'

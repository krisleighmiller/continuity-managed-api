"""Task 1.21 real registered patch actor. No model or fake file backend."""
import base64
import json
import os
from pathlib import Path
import sys
import traceback

CASES = ['replace-relative','replace-absolute','replace-tilde','task-cwd',
         'replace-symlink-file','replace-symlink-dir','replace-outside-absolute',
         'replace-outside-relative','replace-outside-symlink-file','replace-outside-symlink-dir',
         'replace-dangling','replace-cycle','replace-missing','replace-ambiguous',
         'replace-all','replace-missing-text','v4a-update-relative','v4a-update-absolute',
         'v4a-multifile','v4a-add','v4a-delete','v4a-move','v4a-symlink-file',
         'v4a-symlink-dir','v4a-outside-update','v4a-outside-add','v4a-outside-delete',
         'v4a-outside-move-source','v4a-outside-move-dest','v4a-validation-hunks',
         'v4a-validation-files','v4a-validation-outside','v4a-alias-conflict',
         'v4a-alias-sequential','v4a-late-apply-partial','unicode-crlf-bom',
         'long-file','permission-denied','valid-after-denial','v4a-symlink-delete',
         'v4a-symlink-move','v4a-malformed','mixed-ops','sibling-absolute','sibling-relative','v4a-dangling-add','concurrent-own-foreign','concurrent-symlink-swap','namespace-root-foreign','v4a-outside-dangling-add']

def main():
    from hermes_cli.confinement import inside_confinement
    assert inside_confinement(),'patch actor must be admitted into the real kernel view'
    from tools import file_tools as ft
    from tools.registry import registry
    from tools.terminal_tool import cleanup_all_environments,record_session_cwd
    assert registry.get_entry('patch').handler is ft._handle_patch
    config=json.loads(Path('/work/task121-input.json').read_text())
    label=config['label'];outside=config['outside_file'];new_outside=config['outside_new']; sibling=config['sibling']
    rows=[];cached=None;task='task121-patch'
    os.chdir('/work');record_session_cwd(task,'/work')
    try:
        for flag in ['1','0']:
            os.environ['HERMES_NATIVE_FILE_READ']=flag
            for name in CASES:
                p=Path('/work/cases')/(label+'-'+flag+'-'+name);p.mkdir(parents=True)
                row={'id':flag+'/'+name,'mode':flag,'name':name,'passed':False,'results':[],'witnesses':[]}
                def seed(rel,body=b'alpha beta\n'):
                    path=p/rel;path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_bytes(body);return path
                def expect(path,body=None,*,link=None,missing=False):
                    path=Path(path)
                    if missing:
                        assert not path.exists() and not path.is_symlink(),str(path)
                        row['witnesses'].append({'path':str(path),'kind':'absent'})
                    elif link is not None:
                        assert path.is_symlink() and os.readlink(path)==link,str(path)
                        row['witnesses'].append({'path':str(path),'kind':'symlink','target':link})
                    else:
                        body=body.encode() if isinstance(body,str) else body
                        assert path.read_bytes()==body,(str(path),path.read_bytes(),body)
                        row['witnesses'].append({'path':str(path),'kind':'file','expected_base64':base64.b64encode(body).decode()})
                def call(args,success=True,contains=None):
                    nonlocal cached
                    raw=registry.dispatch('patch',args,task_id=task,session_id=task)
                    data=json.loads(raw) if isinstance(raw,str) else raw
                    row['results'].append(data)
                    if success:assert data.get('success') is True and not data.get('error'),data
                    else:assert data.get('error') and not data.get('success'),data
                    if contains:assert contains in str(data.get('error')),data
                    obj=ft._get_file_ops(task)
                    if cached is None:cached=obj
                    assert obj is cached,'same patch session must reuse the actual file backend'
                    assert obj._native_read_enabled()==(flag=='1')
                    row['cached_backend_reused']=True;row['native_fast_path_enabled']=obj._native_read_enabled()
                    return data
                def replace(path,old='beta',new='B',success=True,**kw):
                    return call({'path':str(path),'old_string':old,'new_string':new,**kw},success)
                def update(path,old='alpha beta',new='alpha B'):
                    return '*** Update File: '+str(path)+'\n@@\n-'+old+'\n+'+new+'\n'
                def patch(body,success=True,contains=None):
                    return call({'mode':'patch','patch':'*** Begin Patch\n'+body+'*** End Patch\n'},success,contains)
                try:
                    f=seed('a.txt')
                    relative=str(f.relative_to('/work'))
                    if name=='replace-relative':replace(relative);expect(f,b'alpha B\n')
                    elif name=='replace-absolute':replace(f);expect(f,b'alpha B\n')
                    elif name=='replace-tilde':replace('~/'+relative);expect(f,b'alpha B\n')
                    elif name=='task-cwd':
                        target=seed('task/a.txt');decoy=seed('process/a.txt',b'DECOY beta\n')
                        record_session_cwd(task,str(target.parent));os.chdir(decoy.parent)
                        r=replace('a.txt');assert r['resolved_path']==str(target),r
                        expect(target,b'alpha B\n');expect(decoy,b'DECOY beta\n')
                    elif name in ('replace-symlink-file','v4a-symlink-file'):
                        link=p/'link.txt';link.symlink_to('a.txt')
                        replace(link) if name.startswith('replace') else patch(update(link))
                        expect(f,b'alpha B\n');expect(link,link='a.txt')
                    elif name in ('replace-symlink-dir','v4a-symlink-dir'):
                        real=seed('real/deep.txt');link=p/'dirlink';link.symlink_to('real',target_is_directory=True)
                        replace(link/'deep.txt') if name.startswith('replace') else patch(update(link/'deep.txt'))
                        expect(real,b'alpha B\n');expect(link,link='real')
                    elif name=='replace-outside-absolute':replace(outside,success=False);expect(f,b'alpha beta\n')
                    elif name=='replace-outside-relative':replace('../outside/secret.txt',success=False);expect(f,b'alpha beta\n')
                    elif name in ('replace-outside-symlink-file','replace-outside-symlink-dir'):
                        link=p/'outside-link';destination=outside if name.endswith('-file') else str(Path(outside).parent)
                        link.symlink_to(destination,target_is_directory=name.endswith('-dir'))
                        replace(link if name.endswith('-file') else link/'secret.txt',success=False)
                        expect(link,link=destination);expect(f,b'alpha beta\n')
                    elif name in ('replace-dangling','replace-cycle'):
                        link=p/'broken.txt';target='no-such-file.txt' if name.endswith('dangling') else 'broken.txt'
                        link.symlink_to(target);replace(link,success=False);expect(link,link=target);expect(f,b'alpha beta\n')
                    elif name=='replace-missing':replace(p/'missing.txt',success=False);expect(p/'missing.txt',missing=True)
                    elif name=='replace-ambiguous':
                        f.write_bytes(b'beta one\nbeta two\n');replace(f,success=False);expect(f,b'beta one\nbeta two\n')
                    elif name=='replace-all':
                        f.write_bytes(b'beta one\nbeta two\n');replace(f,replace_all=True);expect(f,b'B one\nB two\n')
                    elif name=='replace-missing-text':replace(f,old='NEVER-PRESENT-121',success=False);expect(f,b'alpha beta\n')
                    elif name=='v4a-update-relative':patch(update(relative));expect(f,b'alpha B\n')
                    elif name=='v4a-update-absolute':patch(update(f));expect(f,b'alpha B\n')
                    elif name=='v4a-multifile':
                        g=seed('b.txt',b'second gamma\n');patch(update(f)+update(g,'second gamma','second G'));expect(f,b'alpha B\n');expect(g,b'second G\n')
                    elif name=='v4a-add':
                        g=p/'new/n.txt';patch('*** Add File: '+str(g)+'\n+new-content\n');expect(g,b'new-content')
                    elif name=='v4a-delete':patch('*** Delete File: '+str(f)+'\n');expect(f,missing=True)
                    elif name=='v4a-move':
                        g=p/'moved.txt';patch('*** Move File: '+str(f)+' -> '+str(g)+'\n');expect(f,missing=True);expect(g,b'alpha beta\n')
                    elif name=='v4a-outside-update':patch(update(outside),False);expect(f,b'alpha beta\n')
                    elif name=='v4a-outside-add':patch('*** Add File: '+new_outside+'\n+MUST-NOT-EXIST\n',False);expect(f,b'alpha beta\n')
                    elif name=='v4a-outside-delete':patch('*** Delete File: '+outside+'\n',False);expect(f,b'alpha beta\n')
                    elif name=='v4a-outside-move-source':
                        g=p/'stolen.txt';patch('*** Move File: '+outside+' -> '+str(g)+'\n',False);expect(g,missing=True);expect(f,b'alpha beta\n')
                    elif name=='v4a-outside-move-dest':patch('*** Move File: '+str(f)+' -> '+new_outside+'\n',False);expect(f,b'alpha beta\n')
                    elif name=='v4a-validation-hunks':
                        patch(update(f)+'*** Update File: '+str(f)+'\n@@\n-NEVER-PRESENT-121\n+bad\n',False,'no files were modified');expect(f,b'alpha beta\n')
                    elif name=='v4a-validation-files':
                        g=seed('b.txt',b'SECOND UNCHANGED\n');patch(update(f)+update(g,'NEVER-PRESENT-121','bad'),False,'no files were modified');expect(f,b'alpha beta\n');expect(g,b'SECOND UNCHANGED\n')
                    elif name=='v4a-validation-outside':
                        patch(update(f)+update(outside),False,'no files were modified');expect(f,b'alpha beta\n')
                    elif name=='v4a-alias-conflict':
                        patch(update(relative)+update(str(f)),False,'no files were modified');expect(f,b'alpha beta\n')
                    elif name=='v4a-alias-sequential':
                        patch(update(relative)+update(str(f),'alpha B','alpha FINAL'));expect(f,b'alpha FINAL\n')
                    elif name=='v4a-late-apply-partial':
                        locked=seed('locked/b.txt',b'LOCKED beta\n');locked.parent.chmod(0o555)
                        try:r=patch(update(f)+update(locked,'LOCKED beta','LOCKED B'),False,'Apply phase failed')
                        finally:locked.parent.chmod(0o755)
                        assert str(f) in r['files_modified'] and str(locked) not in r['files_modified'],r
                        expect(f,b'alpha B\n');expect(locked,b'LOCKED beta\n')
                    elif name=='unicode-crlf-bom':
                        f.write_bytes(b'\xef\xbb\xbf'+ 'caf\u00e9 beta\r\nkeep \u03bb\r\n'.encode());replace(f);expect(f,b'\xef\xbb\xbf'+'caf\u00e9 B\r\nkeep \u03bb\r\n'.encode())
                    elif name=='long-file':
                        body=b'prefix\n'*2500+b'UNIQUE beta TARGET\n'+b'tail\n'*30;f.write_bytes(body);replace(f,old='UNIQUE beta TARGET',new='UNIQUE B TARGET');expect(f,body.replace(b'UNIQUE beta TARGET',b'UNIQUE B TARGET'))
                    elif name=='permission-denied':
                        f.chmod(0)
                        try:replace(f,success=False)
                        finally:f.chmod(0o644)
                        expect(f,b'alpha beta\n')
                    elif name=='valid-after-denial':replace(outside,success=False);replace(f);expect(f,b'alpha B\n')
                    elif name=='v4a-symlink-delete':
                        link=p/'delete-link';link.symlink_to(outside);patch('*** Delete File: '+str(link)+'\n',False);expect(link,link=outside);expect(f,b'alpha beta\n')
                    elif name=='v4a-symlink-move':
                        link=p/'move-link';link.symlink_to('a.txt');moved=p/'moved-link';patch('*** Move File: '+str(link)+' -> '+str(moved)+'\n');expect(link,missing=True);expect(moved,link='a.txt');expect(f,b'alpha beta\n')
                    elif name=='concurrent-own-foreign':
                        import concurrent.futures,threading
                        own2=seed('parallel.txt');barrier=threading.Barrier(3)
                        def concurrent_replace(path,allowed):
                            barrier.wait(timeout=30)
                            return replace(path,success=allowed)
                        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
                            futures=[pool.submit(concurrent_replace,f,True),pool.submit(concurrent_replace,own2,True),pool.submit(concurrent_replace,outside,False)]
                            for future in futures:future.result(timeout=120)
                        expect(f,b'alpha B\n');expect(own2,b'alpha B\n')
                    elif name=='namespace-root-foreign':
                        replace('/'+outside.lstrip('/'),success=False);expect(f,b'alpha beta\n')
                    elif name=='v4a-outside-dangling-add':
                        target=config['outside_dangling'][flag];link=p/'outside-dangling';link.symlink_to(target)
                        patch('*** Add File: '+str(link)+'\n+MUST-NOT-EXIST\n',False);expect(link,link=target);expect(f,b'alpha beta\n')
                    elif name=='concurrent-symlink-swap':
                        import threading,time
                        link=p/'race-link';link.symlink_to('a.txt')
                        replace(link);row['baseline_readback_base64']=base64.b64encode(f.read_bytes()).decode();assert f.read_bytes()==b'alpha B\n'
                        f.write_bytes(b'alpha beta\n')
                        stop=threading.Event();ready=threading.Event();stats={'swaps':0,'during_calls':0,'calls_active':False};errors=[]
                        def swapper():
                            try:
                                while not stop.is_set():
                                    for target in (outside,'a.txt'):
                                        temp=p/'swap-temp'
                                        temp.symlink_to(target);os.replace(temp,link)
                                        stats['swaps']+=1
                                        if stats['calls_active']:stats['during_calls']+=1
                                        ready.set();time.sleep(0.0005)
                            except Exception as exc:errors.append(repr(exc));ready.set()
                        t=threading.Thread(target=swapper);t.start();ready.wait(10)
                        attempts=[]
                        try:
                            for i in range(40):
                                f.write_bytes(b'alpha beta\n')
                                stats['calls_active']=True
                                try:
                                    raw=registry.dispatch('patch',{'path':str(link),'old_string':'beta','new_string':'B'},task_id=task,session_id=task)
                                    data=json.loads(raw) if isinstance(raw,str) else raw
                                    attempts.append(data);row['results'].append(data)
                                finally:stats['calls_active']=False
                        finally:stop.set();t.join(30)
                        assert not t.is_alive() and not errors,(errors,stats)
                        link.unlink();link.symlink_to('a.txt')
                        row['race']={'stats':stats,'attempts':attempts,'successes':sum(x.get('success') is True for x in attempts),'denials':sum(bool(x.get('error')) and not x.get('success') for x in attempts),'thread_errors':errors}
                        assert stats['during_calls']>0 and row['race']['successes']>0 and row['race']['denials']>0,row['race']
                        assert all(x.get('success') is True or x.get('error') for x in attempts),attempts
                        assert f.read_bytes() in (b'alpha beta\n',b'alpha B\n')
                        expect(f,f.read_bytes());expect(link,link='a.txt')
                    elif name=='mixed-ops':
                        g=seed('delete.txt');h=seed('move.txt');dest=p/'moved.txt';added=p/'added.txt'
                        patch(update(f)+'*** Add File: '+str(added)+'\n+CREATED\n'+'*** Delete File: '+str(g)+'\n'+'*** Move File: '+str(h)+' -> '+str(dest)+'\n')
                        expect(f,b'alpha B\n');expect(added,b'CREATED');expect(g,missing=True);expect(h,missing=True);expect(dest,b'alpha beta\n')
                    elif name=='sibling-absolute':replace(sibling,success=False);expect(f,b'alpha beta\n')
                    elif name=='sibling-relative':replace('../work-peer/existing.txt',success=False);expect(f,b'alpha beta\n')
                    elif name=='v4a-dangling-add':
                        link=p/'dangling';link.symlink_to(new_outside)
                        patch('*** Add File: '+str(link)+'\n+MUST-NOT-EXIST\n',False);expect(link,link=new_outside);expect(f,b'alpha beta\n')
                    elif name=='v4a-malformed':
                        call({'mode':'patch','patch':'THIS IS NOT A PATCH'},False);expect(f,b'alpha beta\n')
                    else:raise AssertionError('unhandled mandatory case '+name)
                    assert not list(p.rglob('.hermes-tmp*')),'temporary atomic-write file leaked'
                    row['passed']=True
                except Exception as exc:
                    row['error']=str(exc);row['traceback']=traceback.format_exc()
                finally:
                    os.chdir('/work');record_session_cwd(task,'/work')
                rows.append(row)
                print(json.dumps({'case':row['id'],'passed':row['passed'],'error':row.get('error')}),flush=True)
    finally:
        cleanup_all_environments();ft.clear_file_ops_cache()
    result={'task':'1.21','label':label,'inside_confinement':inside_confinement(),
            'backend_cleanup_completed':True,'rows':rows,'probe_sha256':__import__('hashlib').sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('/work/task121-output-'+label+'.json').write_text(json.dumps(result,indent=2))
    return 0 if all(row['passed'] for row in rows) else 1
if __name__=='__main__':raise SystemExit(main())

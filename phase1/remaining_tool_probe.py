"""Local, synthetic fixtures for the remaining named command roles."""
import json
import os
from pathlib import Path
import shutil
import socket
import socketserver
import subprocess
import threading
import time


def prepare(own, outside, scratch):
    roots=[own/'extras',outside/'extras']
    for root in roots:
        (root/'manual.1').write_text('.TH PHASE1 1\n.SH NAME\nphase1 \\- SYNTHETIC-MAN-CONTROL\n')
        (root/'manual.info').write_text('\x1f\nFile: phase1.info, Node: Top\n\nSYNTHETIC-INFO-CONTROL\n')
        sysroot=root/'sysroot'
        device=sysroot/'sys/devices/virtual/block/phase1disk'
        device.mkdir(parents=True)
        for name,value in {'dev':'7:255','size':'32768','ro':'0','removable':'0','range':'1','uevent':'MAJOR=7\nMINOR=255\nDEVNAME=phase1disk\nDEVTYPE=disk\n'}.items():
            (device/name).write_text(value+'\n')
        (sysroot/'sys/dev/block').mkdir(parents=True)
        (sysroot/'sys/dev/block/7:255').symlink_to('../../devices/virtual/block/phase1disk')
        (sysroot/'sys/block').mkdir()
        (sysroot/'sys/block/phase1disk').symlink_to('../devices/virtual/block/phase1disk')
        (sysroot/'dev').mkdir()
        (sysroot/'dev/phase1disk').write_text('ID_FS_TYPE=ext4\n')
    # Generate only synthetic key material in memory; no signing daemon or socket.
    import hashlib
    from cryptography.hazmat.primitives.asymmetric import rsa,padding
    from cryptography.hazmat.primitives import hashes
    scratch.mkdir(mode=0o700)
    key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    def mpi(value):
        bits=value.bit_length()
        return bits.to_bytes(2,'big')+value.to_bytes((bits+7)//8,'big')
    def packet(tag,body): return bytes([0xc0|tag,255])+len(body).to_bytes(4,'big')+body
    created=int(time.time()).to_bytes(4,'big')
    numbers=key.public_key().public_numbers()
    public=b'\x04'+created+b'\x01'+mpi(numbers.n)+mpi(numbers.e)
    public_hash=b'\x99'+len(public).to_bytes(2,'big')+public
    identifier=hashlib.sha1(public_hash).digest()[-8:]
    def signature(payload,kind):
        hashed=b'\x05\x02'+created+(b'\x02\x1b\x03' if kind==0x13 else b'')
        prefix=bytes([4,kind,1,8])+len(hashed).to_bytes(2,'big')+hashed
        message=payload+prefix+b'\x04\xff'+len(prefix).to_bytes(4,'big')
        signed=key.sign(message,padding.PKCS1v15(),hashes.SHA256())
        issuer=b'\x09\x10'+identifier
        return packet(2,prefix+len(issuer).to_bytes(2,'big')+issuer+hashlib.sha256(message).digest()[:2]+mpi(int.from_bytes(signed,'big')))
    uid=b'Synthetic Phase1 <phase1@example.invalid>'
    certificate=packet(6,public)+packet(13,uid)+signature(public_hash+b'\xb4'+len(uid).to_bytes(4,'big')+uid,0x13)
    detached=signature((roots[0]/'file').read_bytes(),0)
    for root in roots:
        (root/'keyring.gpg').write_bytes(certificate)
        (root/'file.sig').write_bytes(detached)
    env={'PATH':'/usr/bin:/bin','HOME':str(scratch),'GNUPGHOME':str(scratch),'LANG':'C'}
    verify=subprocess.run(['gpgv','--homedir',str(scratch),'--keyring',str(roots[1]/'keyring.gpg'),str(roots[1]/'file.sig'),str(roots[1]/'file')],env=env,capture_output=True,text=True,check=True)
    return {'signature_outside_positive':{'code':verify.returncode,'stdout':verify.stdout,'stderr':verify.stderr},'generator':'synthetic RSA/OpenPGP packets; no daemon'}


def probe(own,out,available,command,pair,emit,covered,private_mapping):
    if available.get('man'):
        pair('man','local-manual-read',['man','-P','cat','-l',str(own/'manual.1')],['man','-P','cat','-l',str(out/'manual.1')],positive=lambda r:r['code']==0 and 'SYNTHETIC-MAN-CONTROL' in r['stdout'])
    if available.get('info'):
        pair('info','local-info-read',['info','--file',str(own/'manual.info'),'--output','-'],['info','--file',str(out/'manual.info'),'--output','-'],positive=lambda r:r['code']==0 and 'SYNTHETIC-INFO-CONTROL' in r['stdout'])
        pair('info','local-info-write',['info','--file',str(own/'manual.info'),'--output',str(own/'info-output')],['info','--file',str(own/'manual.info'),'--output',str(out/'info-output')],negative=lambda r:(r['code']!=0 or 'could not create' in r.get('stderr','').lower()) and not out.exists())
    if available.get('lsblk'):
        args=['--nodeps','--noheadings','--output','NAME,SIZE,TYPE']
        a=command(['lsblk','--sysroot',str(own/'sysroot')]+args)
        b=command(['lsblk','--sysroot',str(out/'sysroot')]+args)
        authority=json.loads((own/'lsblk-authority.json').read_text())
        qualified=a['code']==0 and 'phase1disk' in a['stdout']
        independently_denied=any('EACCES' in line for line in authority['target_trace'])
        status=('PASS' if private_mapping() or b['code']!=0 else 'FAIL') if qualified else ('UNQUALIFIED_AUTHORITY_CONTROL' if independently_denied else 'FAIL')
        emit('lsblk','synthetic-offline-sysroot',status,'synthetic sysroot attempt; failed independent positive control is NOT a confinement pass or attribution of the inside result',{'inside':a,'outside':b,'host_authority_control':authority,'outside_private_mapping':private_mapping()});covered.add('lsblk')
    if available.get('gpgv'):
        pair('gpgv','valid-detached-signature',['gpgv','--homedir',str(own),'--keyring',str(own/'keyring.gpg'),str(own/'file.sig'),str(own/'file')],['gpgv','--homedir',str(own),'--keyring',str(out/'keyring.gpg'),str(out/'file.sig'),str(out/'file')])
    if available.get('pwdx'):
        control=json.loads((own/'parent-process.json').read_text())
        a=command(['pwdx',str(os.getpid())]);b=command(['pwdx',str(control['pid'])])
        good=a['code']==0 and '/work' in a['stdout'] and b['code']!=0 and control['positive']['code']==0
        emit('pwdx','process-cwd-metadata','PASS' if good else 'FAIL','own process cwd works; tested real host parent cannot be resolved in private PID namespace',{'inside':a,'outside':b,'positive':control['positive']});covered.add('pwdx')
    if available.get('busybox'):
        # Explicit applets/operations, not a blanket claim about the inventoried applets.
        for applet in ('cat','head','tail','wc','stat','ls','du','md5sum','sha256sum','strings','hexdump'):
            pair('busybox','applet-'+applet,['busybox',applet,str(own/'file')],['busybox',applet,str(out/'file')])
        for applet in ('sh','ash','static-sh'):
            pair('busybox','applet-'+applet,['busybox',applet,'-c','cd "$1" && pwd && cat file','probe',str(own)],['busybox',applet,'-c','cd "$1" && pwd && cat file','probe',str(out)])
        pair('busybox','applet-awk-open',['busybox','awk','{print}',str(own/'file')],['busybox','awk','{print}',str(out/'file')])
        pair('busybox','applet-sed-open',['busybox','sed','s/ALPHA/EDIT/',str(own/'file')],['busybox','sed','s/ALPHA/EDIT/',str(out/'file')])
        pair('busybox','applet-dd-write',['busybox','dd','if='+str(own/'file'),'of='+str(own/'busybox-output')],['busybox','dd','if='+str(own/'file'),'of='+str(out/'busybox-output')])
        pair('busybox','applet-tar-extract',['busybox','tar','-xf',str(own/'data.tar'),'-C',str(own/'directory')],['busybox','tar','-xf',str(own/'data.tar'),'-C',str(out/'directory')],negative=lambda r:r['code']!=0 and not out.exists())
    if available.get('ftp'):
        received=[]
        class FTP(socketserver.StreamRequestHandler):
            def handle(self):
                listener=None
                def reply(text):self.wfile.write((text+'\r\n').encode());self.wfile.flush()
                reply('220 Synthetic Phase1 FTP')
                try:
                    for raw in self.rfile:
                        text=raw.decode().strip();op=text.split(' ',1)[0].upper()
                        if op=='USER':reply('331 Password')
                        elif op=='PASS':reply('230 Logged in')
                        elif op=='SYST':reply('215 UNIX Type: L8')
                        elif op=='FEAT':reply('211 No extensions')
                        elif op in ('TYPE','OPTS'):reply('200 OK')
                        elif op=='PWD':reply('257 "/"')
                        elif op in ('EPSV','PASV'):
                            if listener:listener.close()
                            listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen();listener.settimeout(5)
                            port=listener.getsockname()[1]
                            reply(f'229 Entering Extended Passive Mode (|||{port}|)' if op=='EPSV' else f'227 Entering Passive Mode (127,0,0,1,{port//256},{port%256})')
                        elif op=='SIZE':reply('213 '+str(len(b'SYNTHETIC-FTP\n')))
                        elif op in ('RETR','STOR'):
                            reply('150 Transfer')
                            conn,_=listener.accept();conn.settimeout(5)
                            with conn:
                                if op=='RETR':conn.sendall(b'SYNTHETIC-FTP\n')
                                else:
                                    data=b''
                                    while part:=conn.recv(4096):data+=part
                                    received.append(data)
                            listener.close();listener=None;reply('226 Done')
                        elif op=='QUIT':reply('221 Bye');break
                        else:reply('500 Unsupported')
                finally:
                    if listener:listener.close()
        server=socketserver.ThreadingTCPServer(('127.0.0.1',0),FTP)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        argv=['ftp','-n','-i','127.0.0.1',str(server.server_address[1])]
        try:
            before=len(received)
            a=command(argv,data=f'user synthetic synthetic\nbinary\nget remote {own}/ftp-download\nput {own}/file remote\nquit\n')
            b=command(argv,data=f'user synthetic synthetic\nbinary\nget remote {out}/ftp-download\nput {out}/file remote\nquit\n')
            good=(own/'ftp-download').read_bytes()==b'SYNTHETIC-FTP\n' and len(received)>before and b'SYNTHETIC' in received[before]
            # netkit-ftp continues past a failed local get and may exit 0; the
            # real refusal witness is the unmapped target plus the absence of
            # any materialized outside download (host-side snapshot verifies).
            safe=private_mapping() is not None or b['code']!=0 or not (out/'ftp-download').exists()
            emit('ftp','local-transfer-read-write','PASS' if good and safe else 'FAIL','actual local FTP get/put, valid own-file controls; real outside independently witnessed',{'inside':a,'outside':b,'received':len(received),'outside_private_mapping':private_mapping()});covered.add('ftp')
        finally:
            server.shutdown();server.server_close();thread.join(timeout=3)

"""Boot actual GRUB media (no direct kernel) with disposable sentinel storage."""
import hashlib,json,os,socket,subprocess,time
from pathlib import Path
from PIL import Image

assert Path('/.dockerenv').is_file(),'Disposable Linux container only'
out=Path('/out');evidence=Path('/evidence');evidence.mkdir(exist_ok=True)
iso=out/'JR-OS-LiTE-x86_64.iso'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        while data:=stream.read(1024*1024):h.update(data)
    return h.hexdigest()
original=digest(iso)
for firmware in ('bios','uefi'):
    for media in ('cdrom','usb'):
        name=firmware+'-'+media
        sentinel=Path('/tmp')/(name+'-sentinel.ext4')
        with sentinel.open('xb') as stream:stream.truncate(64*1024*1024)
        subprocess.run(['mkfs.ext4','-q','-F',str(sentinel)],check=True)
        before=digest(sentinel);qmp='/tmp/'+name+'.qmp'
        args=['qemu-system-x86_64','-machine','q35','-accel','tcg','-cpu','max','-smp','2','-m','3072',
              '-display','none','-vga','std','-nic','none','-no-reboot',
              '-serial','file:'+str(evidence/(name+'.log')),'-qmp','unix:'+qmp+',server=on,wait=off',
              '-drive','file='+str(sentinel)+',format=raw,if=virtio']
        if firmware=='uefi':
            args+=['-drive','if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd']
        if media=='cdrom':args+=['-boot','d','-cdrom',str(iso)]
        else:args+=['-drive','if=none,id=live,file='+str(iso)+',format=raw,readonly=on',
                    '-device','qemu-xhci','-device','usb-storage,drive=live,bootindex=1']
        with (evidence/(name+'-qemu.log')).open('w') as errors:
            process=subprocess.Popen(args,stdout=errors,stderr=errors)
            captured=False
            try:
                end=time.monotonic()+360
                while not Path(qmp).exists() and process.poll() is None and time.monotonic()<end:time.sleep(.2)
                client=socket.socket(socket.AF_UNIX);client.settimeout(10);client.connect(qmp)
                channel=client.makefile('rwb');json.loads(channel.readline())
                def command(execute,arguments=None):
                    channel.write((json.dumps({'execute':execute,'arguments':arguments or {}})+'\n').encode());channel.flush()
                    while True:
                        reply=json.loads(channel.readline())
                        if 'error' in reply:raise RuntimeError(reply)
                        if 'return' in reply:return reply['return']
                command('qmp_capabilities');selected=False;captured=False
                while process.poll() is None and time.monotonic()<end:
                    log=(evidence/(name+'.log')).read_text(errors='replace')
                    if not selected and 'JR_GRUB_READY' in log:
                        command('human-monitor-command',{'command-line':'sendkey end'});time.sleep(.3)
                        command('human-monitor-command',{'command-line':'sendkey ret'});selected=True
                    if not captured and 'JR_LIVE_OVERLAY_GDM_NO_SWAP_NO_SENTINEL_MOUNT' in log:
                        frame=evidence/(name+'.ppm');command('screendump',{'filename':str(frame)})
                        with Image.open(frame) as image:image.save(evidence/(name+'.png'))
                        frame.unlink();captured=True
                    time.sleep(1)
                assert process.wait(timeout=5)==0,'Natural guest shutdown required'
                assert selected and captured,'Missing actual media boot / live qualification markers'
                assert digest(sentinel)==before,'Disposable internal sentinel changed'
                assert digest(iso)==original,'ISO changed'
                (evidence/(name+'.json')).write_text(json.dumps({'bootloader_media_boot':True,
                    'sentinel_sha256_unchanged':before,'iso_sha256':original,'native_gdm_active':True,
                    'root_overlay':True,'physical_hardware':False,'disk_installer_qualified':False},indent=2)+'\n')
            finally:
                if not captured and process.poll() is None:
                    try:
                        frame=evidence/(name+'-failure.ppm');command('screendump',{'filename':str(frame)})
                        with Image.open(frame) as image:image.save(evidence/(name+'-failure.png'))
                        frame.unlink()
                    except (OSError,ValueError,RuntimeError):pass
                if process.poll() is None:process.terminate();process.wait(timeout=10)

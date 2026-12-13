"""Isolated signed-live prototype. Reports only; never a release qualification.

Uses authenticated Debian boot assets and the unchanged qualified JR kernel.
An official unsigned Debian kernel is a negative input, never patched code.
"""
import argparse,datetime,hashlib,json,os,re,shutil,socket,stat,subprocess,time,uuid
from pathlib import Path

BASE_SHA='9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996'
ASSETS={
 'BOOTX64.EFI':('usr/lib/shim/shimx64.efi.signed','e103c5d02657879f141b086ed703584d28bb9e2721b423333be085ee1b4d397b'),
 'grubx64.efi':('usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed','2e779e683969feb7bc2c37ac1f6b0dd3472bad0106798f291383b59ffd5a6f63'),
 'mmx64.efi':('usr/lib/shim/mmx64.efi.signed','30ea13138310f0819c1d875fcf3a6cdce8a1607cfd7578053a2df894a41630ae')}
EPOCH=1796083200

def digest(path):
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):raise ValueError('Regular input required')
    value=hashlib.sha256()
    with path.open('rb') as stream:
        while block:=stream.read(1024*1024):value.update(block)
    return value.hexdigest()

def run(args,clock=False):
    env=dict(os.environ)
    if clock:
        env.update(TZ='UTC',FAKETIME_DONT_FAKE_MONOTONIC='1',SOURCE_DATE_EPOCH=str(EPOCH))
        args=['faketime','-f','2026-11-30 00:00:00',*args]
    subprocess.run(list(map(str,args)),check=True,env=env)

def signed_asset(path,expected):
    if digest(path)!=expected:raise ValueError('Signed asset differs from authenticated pinned package')
    if path.stat().st_size>32*1024*1024 or path.read_bytes()[:2]!=b'MZ':raise ValueError('Unexpected EFI asset')

def prepare(base,assets,work,evidence):
    if digest(base)!=BASE_SHA:raise ValueError('Unqualified source ISO')
    if work.exists():raise FileExistsError('Separate empty work path required')
    work.mkdir();evidence.mkdir(exist_ok=True)
    if shutil.disk_usage(work).free<10*1024**3:raise RuntimeError('Prototype requires10GiB free temporary storage')
    boot=work/'EFI/BOOT';boot.mkdir(parents=True)
    for name,(member,expected) in ASSETS.items():
        path=assets/member;signed_asset(path,expected);shutil.copy2(path,boot/name)
    licenses=work/'licenses';licenses.mkdir()
    for name in ('shim-signed','grub-efi-amd64-signed','shim-helpers-amd64-signed'):
        shutil.copy2(assets/'usr/share/doc'/name/'copyright',licenses/(name+'-copyright.txt'))
    squash=work/'source.squashfs'
    run(['xorriso','-osirrox','on','-indev',base,'-extract','/live/filesystem.squashfs',squash])
    root=work/'private-root'
    run(['unsquashfs','-no-progress','-processors','2','-d',root,squash])
    qa=root/'usr/lib/jr-qa';qa.mkdir()
    observer=qa/'secureboot.py'
    observer.write_text("""import json,subprocess
from pathlib import Path
assert subprocess.check_output(['systemd-detect-virt'],text=True).strip()=='qemu'
base=Path('/sys/firmware/efi/efivars')
values={}
for name in ('SecureBoot','SetupMode'):
 data=(base/(name+'-8be4df61-93ca-11d2-aa0d-00e098032b8c')).read_bytes()
 assert len(data)==5
 values[name]=data[4]
assert values=={'SecureBoot':1,'SetupMode':0}
lock=Path('/sys/kernel/security/lockdown').read_text().strip()
assert '[integrity]' in lock or '[confidentiality]' in lock
values['lockdown']=lock
print('JR_NATIVE_SECUREBOOT_STATE',json.dumps(values),flush=True)
""")
    check=root/'usr/bin/jr-live-self-test';text=check.read_text()
    assert text.count('set -eu\n')==1
    text=text.replace('set -eu\n','set -eu\npython3 /usr/lib/jr-qa/secureboot.py || { echo JR_NATIVE_SECUREBOOT_FAILED; systemctl poweroff; exit 1; }\n',1)
    check.write_text(text)
    modified=work/'private.squashfs'
    run(['mksquashfs',root,modified,'-noappend','-comp','zstd','-Xcompression-level','6','-processors','2','-mem','256M','-all-time',EPOCH,'-mkfs-time',EPOCH])
    fat=work/'signed-efi.img'
    with fat.open('xb') as stream:stream.truncate(16*1024*1024)
    run(['mkfs.fat','-F16','-i','4a525342','-n','JR_SB_EFI',fat],True)
    run(['mmd','-i',fat,'::EFI'],True);run(['mmd','-i',fat,'::EFI/BOOT'],True)
    for name in ASSETS:run(['mcopy','-m','-i',fat,boot/name,'::EFI/BOOT/'+name],True)
    positive=work/'signed-private.iso'
    identity=str(uuid.uuid5(uuid.NAMESPACE_URL,BASE_SHA+'-signed-live-prototype'))
    # Replay after mappings: its GPT/El Torito extents must describe the new
    # larger FAT payload, not the imported image's original partition ranges.
    run(['xorriso','-indev',base,'-outdev',positive,
        '-map',fat,'/efi.img','-map',modified,'/live/filesystem.squashfs',
        '-map',boot,'/EFI/BOOT','-map',licenses,'/licenses/secureboot',
        '-boot_image','any','replay','-boot_image','any','gpt_disk_guid='+identity,'-volume_date','all_file_dates','2026113000000000'],True)
    unsigned=assets/'boot/vmlinuz-6.12.121+deb13-amd64'
    # The downloaded -unsigned package is a separate official negative input.
    listed=subprocess.check_output(['sbverify','--list',str(unsigned)],text=True,stderr=subprocess.STDOUT)
    if 'No signature table present' not in listed:raise ValueError('Negative kernel is not unsigned')
    cfg=work/'negative-grub.cfg'
    cfg.write_text("""serial --unit=0 --speed=115200
terminal_input console serial
terminal_output console serial
set timeout=15
set default=0
echo JR_SB_NEGATIVE_READY
menuentry 'Unsigned kernel rejection test' {
 if linux /live/unsigned-vmlinuz; then
  echo JR_SB_UNEXPECTED_UNSIGNED_ACCEPTANCE
 else
  echo JR_SB_LINUX_DENIED
 fi
 sleep 5
 halt
}
""")
    negative=work/'unsigned-negative.iso'
    run(['xorriso','-indev',positive,'-outdev',negative,
        '-map',unsigned,'/live/unsigned-vmlinuz','-map',cfg,'/boot/grub/grub.cfg',
        '-boot_image','any','replay'],True)
    if digest(base)!=BASE_SHA:raise ValueError('Original source changed')
    (evidence/'signed-prototype-inputs.json').write_text(json.dumps({'source_iso_sha256':BASE_SHA,
        'positive_iso_sha256':digest(positive),'negative_iso_sha256':digest(negative),
        'official_unsigned_kernel_sha256':digest(unsigned),'pinned_signed_assets':ASSETS,
        'private_readonly_observer':True,'boot_qualified':False,'installer_qualified':False,
        'physical_hardware':False,'binary_publication':False},indent=2)+'\n')

def boot(work,evidence):
    from PIL import Image
    source_vars=Path('/usr/share/OVMF/OVMF_VARS_4M.ms.fd')
    code=Path('/usr/share/OVMF/OVMF_CODE_4M.secboot.fd')
    results=[]
    for name,media,negative in [('secure-cd','cdrom',False),('secure-usb','usb',False),('unsigned-kernel','cdrom',True)]:
        image=work/('unsigned-negative.iso' if negative else 'signed-private.iso')
        original=digest(image);vars=work/(name+'.vars');shutil.copyfile(source_vars,vars)
        sentinel=work/(name+'.ext4')
        with sentinel.open('xb') as stream:stream.truncate(64*1024*1024)
        run(['mkfs.ext4','-q','-F',sentinel]);before=digest(sentinel)
        log=evidence/(name+'.log');endpoint=work/(name+'.qmp')
        args=['qemu-system-x86_64','-machine','q35,smm=on','-accel','tcg','-cpu','max','-smp','2','-m','3072',
            '-global','driver=cfi.pflash01,property=secure,value=on','-display','none','-vga','std','-nic','none','-no-reboot',
            '-drive','if=pflash,format=raw,readonly=on,file='+str(code),
            '-drive','if=pflash,format=raw,file='+str(vars),'-serial','file:'+str(log),
            '-qmp','unix:'+str(endpoint)+',server=on,wait=off','-drive','file='+str(sentinel)+',format=raw,if=virtio']
        if media=='cdrom':args+=['-boot','d','-cdrom',str(image)]
        else:args+=['-drive','if=none,id=live,file='+str(image)+',format=raw,readonly=on','-device','qemu-xhci','-device','usb-storage,drive=live,bootindex=1']
        with (evidence/(name+'-qemu.log')).open('w') as errors:
            process=subprocess.Popen(args,stdout=errors,stderr=errors)
            try:
                end=time.monotonic()+360
                while not endpoint.exists() and process.poll() is None and time.monotonic()<end:time.sleep(.2)
                client=socket.socket(socket.AF_UNIX);client.settimeout(10);client.connect(str(endpoint))
                channel=client.makefile('rwb');json.loads(channel.readline())
                def command(execute,arguments=None):
                    channel.write((json.dumps({'execute':execute,'arguments':arguments or {}})+'\n').encode());channel.flush()
                    while True:
                        line=channel.readline()
                        if not line:raise EOFError('QMP ended')
                        reply=json.loads(line)
                        if 'error' in reply:raise RuntimeError(reply)
                        if 'return' in reply:return reply['return']
                command('qmp_capabilities');selected=False;captured=False
                while process.poll() is None and time.monotonic()<end:
                    text=log.read_text(errors='replace')
                    marker='JR_SB_NEGATIVE_READY' if negative else 'JR_GRUB_READY'
                    if not selected and marker in text:
                        for key in (['ret'] if negative else ['end','ret']):
                            command('human-monitor-command',{'command-line':'sendkey '+key});time.sleep(.3)
                        selected=True
                    ready='JR_SB_LINUX_DENIED' if negative else 'JR_LIVE_OVERLAY_GDM_NO_SWAP_NO_SENTINEL_MOUNT'
                    if not captured and ready in text:
                        frame=evidence/(name+'.ppm');command('screendump',{'filename':str(frame)})
                        with Image.open(frame) as pixels:pixels.save(evidence/(name+'.png'))
                        frame.unlink();captured=True
                    time.sleep(1)
                assert process.wait(timeout=5)==0,'Natural guest halt/shutdown required'
                text=log.read_text(errors='replace')
                assert selected and captured,'Missing actual media/recording evidence'
                if negative:
                    assert 'JR_SB_UNEXPECTED_UNSIGNED_ACCEPTANCE' not in text
                    assert any(reason in text.lower() for reason in ('bad shim signature','invalid signature','verification failed','prohibited by secure boot policy'))
                    assert 'JR_NATIVE_SECUREBOOT_STATE' not in text,'Negative kernel reached userspace'
                else:
                    row=next(line.split('JR_NATIVE_SECUREBOOT_STATE ',1)[1] for line in text.splitlines() if 'JR_NATIVE_SECUREBOOT_STATE ' in line)
                    state=json.loads(row);assert state['SecureBoot']==1 and state['SetupMode']==0
                    assert '[integrity]' in state['lockdown'] or '[confidentiality]' in state['lockdown']
                    assert 'JR_NATIVE_SECUREBOOT_FAILED' not in text
                assert digest(sentinel)==before and digest(image)==original
                results.append({'case':name,'secure_boot_component_pass':True,'sentinel_unchanged':True})
            finally:
                if process.poll() is None:process.terminate();process.wait(timeout=10)
    (evidence/'secureboot-component-result.json').write_text(json.dumps({'cases':results,
        'firmware_code_sha256':digest(code),'factory_variables_sha256':digest(source_vars),
        'signed_installer_qualified':False,'production_release_qualified':False,
        'physical_hardware':False,'binary_publication':False},indent=2)+'\n')

if __name__=='__main__':
    if not Path('/.dockerenv').is_file():raise PermissionError('Disposable Linux container only')
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=['prepare','boot'])
    parser.add_argument('--base',type=Path);parser.add_argument('--assets',type=Path)
    parser.add_argument('--work',type=Path,required=True);parser.add_argument('--evidence',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='prepare':prepare(args.base,args.assets,args.work,args.evidence)
    else:boot(args.work,args.evidence)

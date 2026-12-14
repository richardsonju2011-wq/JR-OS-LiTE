"""Add observation to the exact preview without kernel/config/security changes."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
BASE_SHA='9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996'
KERNEL_SHA='1d041a799fbe403db42d6f7f5b446bf8f8ae61266b7884690fab0d84dcb144b0'
CONFIG_SHA='d96e674f79ad41f80ecd0762287998757c49ade31643037262913f5fc4912083'

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1024*1024):h.update(b)
    return h.hexdigest()

def run(*args):subprocess.run(list(map(str,args)),check=True)

def hook(stage):
    return '''#!/bin/sh
case "${1:-}" in prereqs) exit 0 ;; esac
case " $(cat /proc/cmdline) " in *" jr.boottrace "*) ;; *) exit 0 ;; esac
mkdir -p /run
{
 echo 'JR_BARLA_STAGE @STAGE@'
 echo 'Expected live label resolution:'
 ls -l /dev/disk/by-label/JR_LITE_020 2>/dev/null || true
 echo 'Live/overlay mounts:'
 awk '$3=="overlay" || $2 ~ /live\\/medium/ {print $2,$3}' /proc/mounts
} > /run/jr-stage-@STAGE@.txt
cat /run/jr-stage-@STAGE@.txt >> /run/jr-boottrace.log
cat /run/jr-stage-@STAGE@.txt > /dev/console
echo 'JR_BARLA_STAGE @STAGE@' > /dev/kmsg
exit 0
'''.replace('@STAGE@',stage)

def menus():
    common='boot=live live-media=/dev/disk/by-label/JR_LITE_020 nopersistence noswap systemd.gpt_auto=0 rd.systemd.gpt_auto=0'
    cases=[('BARLA text diagnostics - stays on, no desktop',common+' console=tty1 jr.boottrace plymouth.enable=0 systemd.unit=multi-user.target loglevel=7 systemd.show_status=1'),
      ('BARLA graphical startup trace - stays on',common+' console=tty1 jr.boottrace plymouth.enable=0 loglevel=7 systemd.show_status=1'),
      ('Original preview startup - unchanged control','boot=live live-media=/dev/disk/by-label/JR_LITE_020 nopersistence noswap console=tty0 console=ttyS0,115200'),
      ('VM text qualification - test operator power button',common+' console=tty0 console=ttyS0,115200 jr.boottrace plymouth.enable=0 systemd.unit=multi-user.target'),
      ('VM graphical qualification - POWERS OFF',common+' console=tty0 console=ttyS0,115200 jr.boottrace jr.selftest')]
    text="serial --unit=0 --speed=115200\nterminal_input console serial\nterminal_output console serial\nset timeout=20\nset default=0\necho JR_GRUB_READY\n"
    for name,cmd in cases:text+=f"menuentry '{name}' {{\n linux /live/vmlinuz {cmd}\n initrd /live/initrd\n}}\n"
    return text


def add_graphics_firmware(root,out):
    """Authenticated Debian package; no kernel, policy or host installation."""
    source=Path('/etc/apt/sources.list.d/jr-barla-firmware.list')
    source.write_text('deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261211T000000Z/ trixie non-free-firmware\n')
    try:
        run('apt-get','-o','APT::Update::Error-Mode=any','update')
        subprocess.run(['apt-get','download','firmware-amd-graphics=20250410-2'],cwd=out,check=True)
    finally:
        source.unlink(missing_ok=True)
    package=next(out.glob('firmware-amd-graphics_20250410-2_all.deb'))
    (out/'AMD-package-SHA256SUMS.txt').write_text(digest(package)+'  '+package.name+'\n')
    local=root/'tmp'/package.name
    shutil.copyfile(package,local)
    try:run('chroot',root,'dpkg','--install','/tmp/'+package.name)
    finally:local.unlink(missing_ok=True)
    copyright=root/'usr/share/doc/firmware-amd-graphics/copyright'
    if not copyright.is_file():raise ValueError('Firmware redistribution license missing')
    shutil.copyfile(copyright,out/'AMD-firmware-copyright.txt')
    firmware=root/'usr/lib/firmware/amdgpu'
    files=sorted(p for p in firmware.rglob('*') if p.is_file())
    if not files:raise ValueError('AMD firmware installation empty')
    (out/'AMD-firmware-SHA256SUMS.txt').write_text(''.join(digest(p)+'  '+str(p.relative_to(root))+'\n' for p in files))
    (out/'graphics-packages.txt').write_text(subprocess.check_output(['chroot',str(root),'dpkg-query','-W','-f=${Package} ${Version}\n','firmware-amd-graphics','libgl1-mesa-dri','xserver-xorg-core'],text=True))

def build(source,out,tools):
    if not Path('/.dockerenv').is_file() or os.geteuid()!=0:raise PermissionError('Disposable Linux build container only')
    if source.is_symlink() or not source.is_file() or digest(source)!=BASE_SHA:raise ValueError('Exact original preview required')
    if out.exists():raise FileExistsError('Fresh diagnostic output required')
    out.mkdir();root=out/'root';tree=out/'iso';(tree/'live').mkdir(parents=True);(tree/'boot/grub').mkdir(parents=True)
    run('xorriso','-osirrox','on','-indev',source,'-extract','/live/filesystem.squashfs',out/'original.squashfs')
    run('xorriso','-osirrox','on','-indev',source,'-extract','/live/vmlinuz',tree/'live/vmlinuz')
    run('xorriso','-osirrox','on','-indev',source,'-extract','/live/initrd',out/'original.initrd')
    run('unsquashfs','-no-progress','-processors','2','-d',root,out/'original.squashfs')
    config=next((root/'boot').glob('config-*'));version=config.name.removeprefix('config-')
    if digest(config)!=CONFIG_SHA or digest(tree/'live/vmlinuz')!=KERNEL_SHA:raise ValueError('Kernel/config identity differs')
    protected=['etc/shadow','etc/gdm3/daemon.conf','etc/pam.d/gdm-password','usr/share/glib-2.0/schemas/99-jr-live.gschema.override']
    protected += ['etc/systemd/system/'+u+'.d/20-jr-live-storage.conf' for u in ('e2scrub_all.timer','e2scrub_all.service','e2scrub_reap.service')]
    guards={p:digest(root/p) for p in protected}
    graphics=os.environ.get('JR_BARLA_GRAPHICS')=='1'
    if graphics:add_graphics_firmware(root,out)
    before=subprocess.check_output(['lsinitramfs',str(out/'original.initrd')],text=True)
    (out/'original-initramfs-files.txt').write_text(before)
    stages=('init-top','init-premount','live-top','live-premount','live-bottom','init-bottom')
    for stage in stages:
        p=root/'etc/initramfs-tools/scripts'/stage/'00-jr-boottrace';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(hook(stage));p.chmod(0o755)
    observer=root/'usr/lib/jr-os-lite/boottrace020.sh';observer.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(tools/'release/boottrace020.sh',observer);observer.chmod(0o755)
    unit=root/'etc/systemd/system/jr-boottrace.service'
    unit.write_text('[Unit]\nDescription=Read-only volatile boot-stage observation\nDefaultDependencies=no\nAfter=systemd-journald.socket\nConditionKernelCommandLine=jr.boottrace\n[Service]\nType=simple\nExecStart=/usr/lib/jr-os-lite/boottrace020.sh\nStandardOutput=journal+console\nStandardError=inherit\nRuntimeMaxSec=180\n[Install]\nWantedBy=sysinit.target\n')
    wants=root/'etc/systemd/system/sysinit.target.wants';wants.mkdir(exist_ok=True);(wants/'jr-boottrace.service').symlink_to('../jr-boottrace.service')
    run('chroot',root,'update-initramfs','-u','-k',version)
    shutil.copyfile(root/'boot'/('initrd.img-'+version),tree/'live/initrd')
    after=subprocess.check_output(['lsinitramfs',str(tree/'live/initrd')],text=True)
    if graphics and not any('/firmware/amdgpu/' in l for l in after.splitlines()):raise ValueError('AMD firmware missing from early graphics initramfs')
    original_drivers={l for l in before.splitlines() if '.ko' in l or '/firmware/' in l}
    if not original_drivers.issubset(set(after.splitlines())):raise ValueError('Original initramfs driver/firmware member lost')
    for stage in stages:
        if f'scripts/{stage}/00-jr-boottrace' not in after:raise ValueError('Missing initramfs stage observer')
    (out/'diagnostic-initramfs-files.txt').write_text(after)
    for p,sha in guards.items():
        if digest(root/p)!=sha:raise ValueError('Protected authentication/storage file changed: '+p)
    if digest(config)!=CONFIG_SHA or digest(tree/'live/vmlinuz')!=KERNEL_SHA:raise ValueError('Kernel/config changed')
    run('mksquashfs',root,tree/'live/filesystem.squashfs','-noappend','-comp','zstd','-Xcompression-level','6','-processors','2','-mem','256M','-all-time','1796083200','-mkfs-time','1796083200')
    (tree/'boot/grub/grub.cfg').write_text(menus())
    image=out/('JR-OS-LiTE-x86_64-BARLA-Graphics.iso' if graphics else 'JR-OS-LiTE-x86_64-BARLA-Diagnostic.iso')
    run('bash',tools/'release/master-live-iso.sh',tree,image,'60b6830b-1128-558e-9d42-b9185885dc3d')
    audit={'original_sha256':BASE_SHA,'diagnostic_sha256':digest(image),'kernel_sha256':KERNEL_SHA,'config_sha256':CONFIG_SHA,'protected_files_unchanged':guards,
      'initramfs_stages':list(stages),'automatic_shutdown_on_physical_diagnostic_entries':False,'physical_boot_fixed':False,'physical_hardware_qualified':False,'amd_firmware_added':graphics,
      'original_initramfs_driver_firmware_members_preserved':True,
      'amdgpu_firmware_files':len(list((root/'usr/lib/firmware/amdgpu').glob('*'))),'initramfs_driver_members':[l for l in after.splitlines() if any(s in l for s in ('usb-storage.ko','xhci-pci.ko','sd_mod.ko','squashfs.ko','isofs.ko','vfat.ko','overlay.ko','amdgpu.ko','sdhci','cros_ec'))]}
    (out/'diagnostic-build.json').write_text(json.dumps(audit,indent=2)+'\n')
    (out/'diagnostic-SHA256SUMS').write_text(digest(image)+'  '+image.name+'\n')

if __name__=='__main__':build(*map(Path,sys.argv[1:]))

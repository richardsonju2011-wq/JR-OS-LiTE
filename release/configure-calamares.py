"""Configure the genuine Debian graphical installer in a staged amd64 live tree.

No installer is executed here. Physical/virtual installation remains separately
gated. Debian package licenses and original module code stay in the image.
"""
import argparse,json,os,subprocess
from pathlib import Path
from xml.etree import ElementTree

def configure(root,divert=False):
    root=root.resolve(strict=True)
    if root==Path('/') or not (root/'usr/bin/calamares').is_file():raise ValueError('Expected a staged installer tree')
    launcher=root/'usr/bin/dbus-launch'
    if not launcher.is_file() or launcher.is_symlink():raise ValueError('Missing native D-Bus X11 helper')
    for name in ('mke2fs', 'e2fsck', 'resize2fs', 'mkfs.fat', 'fsck.fat'):
        tool=root/'usr/sbin'/name
        if not tool.is_file() or tool.is_symlink():raise ValueError('Missing native filesystem tool: '+name)
    modules='/usr/lib/x86_64-linux-gnu/calamares/modules'
    if not (root/modules.lstrip('/')).is_dir():raise ValueError('Only native amd64 installation is supported by this profile')
    policy=root/'usr/share/polkit-1/actions/com.github.calamares.calamares.policy'
    action=ElementTree.parse(policy).find("action[@id='com.github.calamares.calamares.pkexec.run']")
    if action is None or [action.findtext('defaults/'+key) for key in ('allow_any','allow_inactive','allow_active')]!=['no','no','auth_admin']:
        raise ValueError('Native administrator authentication policy differs')
    annotation=action.find("annotate[@key='org.freedesktop.policykit.exec.path']")
    if annotation is None or annotation.text!='/usr/bin/calamares':raise ValueError('Unexpected native privileged executable')
    def write(name,data,mode=0o644):
        path=root/name.lstrip('/');path.parent.mkdir(parents=True,exist_ok=True)
        if path.is_symlink():raise ValueError('Refuse configuration through a symlink')
        path.write_text(data,encoding='utf-8',newline='\n');path.chmod(mode)
    def config(name,data):write('etc/calamares/'+name,json.dumps(data,indent=2)+'\n')
    config('settings.conf',{
        'modules-search':['/etc/calamares/modules','local',modules,'/usr/lib/calamares/modules'],
        'oem-setup':False,'disable-cancel':False,'disable-cancel-during-exec':False,
        'quit-at-end':False,'prompt-install':True,'dont-chroot':False,'branding':'jr',
        'sequence':[{'show':['welcome','locale','keyboard','partition','users','summary']},
                    {'exec':['partition','mount','unpackfs','luksbootkeyfile','machineid','fstab',
                             'locale','keyboard','localecfg','users','displaymanager','networkcfg',
                             'services-systemd','bootloader-config','grubcfg','bootloader','packages',
                             'plymouthcfg','initramfscfg','initramfs','shellprocess','umount']},
                    {'show':['finished']}]})
    # The Debian unsafe-I/O and hardware-clock/source-remount steps are not
    # used. Keep runtime signed sources, compatibility pins and fsync behavior.
    config('modules/unpackfs.conf',{'unpack':[{'source':'/run/live/medium/live/filesystem.squashfs','sourcefs':'squashfs','destination':''}]})
    # Debian's helper expects an ISO package pool and installs grub-pc online.
    # Our native GRUB binaries are already staged from the signed snapshot.
    # Keep the real grubcfg/bootloader jobs; replace only that pool-specific hook.
    config('modules/bootloader-config/module.desc',{'type':'job','name':'bootloader-config',
        'interface':'process','command':'/usr/lib/jr-installer/check-offline-bootloader020',
        'timeout':600})
    preflight=Path(__file__).with_name('check-offline-bootloader020.py').read_text(encoding='utf-8')
    write('usr/lib/jr-installer/check-offline-bootloader020.py',preflight)
    write('usr/lib/jr-installer/check-offline-bootloader020',
          '#!/bin/sh\nexec /usr/bin/python3 -s -E -B /usr/lib/jr-installer/check-offline-bootloader020.py\n',0o755)
    if not (root/'etc/default/grub').exists():
        write('etc/default/grub','GRUB_DEFAULT=0\nGRUB_TIMEOUT=5\nGRUB_DISTRIBUTOR="JR OS Lite"\nGRUB_CMDLINE_LINUX_DEFAULT="quiet splash"\nGRUB_CMDLINE_LINUX=""\nGRUB_DISABLE_OS_PROBER=true\n')
    config('modules/partition.conf',{'efi':{'mountPoint':'/boot/efi','recommendedSize':'512MiB','minimumSize':'300MiB'},
        'initialPartitioningChoice':'none','initialSwapChoice':'none','userSwapChoices':['none'],
        'defaultFileSystemType':'ext4','allowManualPartitioning':False})
    config('modules/bootloader.conf',{'efiBootLoader':'grub','efiBootloaderId':'debian',
        'grubInstall':'/usr/lib/jr-installer/grub-install','grubMkconfig':'grub-mkconfig',
        'grubCfg':'/boot/grub/grub.cfg','grubProbe':'grub-probe',
        'efiBootMgr':'/usr/lib/jr-installer/efi-readonly','installEFIFallback':True})
    config('modules/welcome.conf',{'requirements':{'requiredStorage':12.0,'requiredRam':2.0,
        'check':['storage','ram','power','root'],'required':['storage','ram','root']}})
    config('modules/packages.conf',{'backend':'apt','operations':[{'remove':['live-boot','live-boot-initramfs-tools',
        'calamares','calamares-settings-debian']}]})
    config('modules/shellprocess.conf',{'dontChroot':False,'timeout':30,'script':[
        'cp -- /usr/share/jr-installer/upstream-jr-welcome.desktop /usr/share/applications/jr-welcome.desktop',
        'rm -f -- /usr/share/applications/jr-install-system.desktop /usr/share/applications/jr-live-welcome.desktop /usr/share/jr-installer/live-mode /usr/share/jr-installer/welcome.py /etc/systemd/system/graphical.target.wants/jr-live-self-test.service /etc/systemd/system/jr-live-self-test.service /etc/systemd/system/graphical.target.wants/jr-live-diagnostics.service /etc/systemd/system/jr-live-diagnostics.service /etc/systemd/system/graphical.target.wants/jr-live-splash-handoff.service /etc/systemd/system/jr-live-splash-handoff.service /usr/bin/jr-live-splash-handoff.py']})
    config('branding/jr/branding.desc',{'componentName':'jr','strings':{
        'productName':'JR OS Lite','shortProductName':'JR OS Lite','version':'Build 020 RC1',
        'shortVersion':'020','versionedName':'JR OS Lite Build 020 RC1',
        'shortVersionedName':'JR OS Lite 020','bootloaderEntryName':'JR OS Lite',
        'productUrl':'https://github.com/richardsonju2011-wq/JR-OS-LiTE',
        'supportUrl':'','knownIssuesUrl':'','releaseNotesUrl':'','donateUrl':''},
        'windowExpanding':'normal','windowPlacement':'center','windowSize':'900px,600px',
        'sidebar':'widget','navigation':'widget',
        'images':{'productLogo':'jr.svg','productIcon':'jr.svg','productWelcome':'jr.svg'},
        'style':{'SidebarBackground':'#101923','SidebarText':'#e6f2f4',
                 'SidebarBackgroundCurrent':'#61ddca','SidebarTextCurrent':'#101923'},
        'slideshow':['jr.svg'],'uploadServer':{'type':'none','url':'','sizeLimit':0}})
    # Branding lives under /etc/calamares/branding, not the modules directory.
    write('etc/calamares/branding/jr/jr.svg','<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128"><rect width="128" height="128" rx="24" fill="#101923"/><text x="15" y="89" font-family="sans-serif" font-size="78" fill="#61ddca">JR</text></svg>\n')
    write('usr/lib/jr-installer/grub-install',r'''#!/bin/bash
set -euo pipefail
test "$(uname -m)" = x86_64
args=(); efi=false
for arg in "$@"; do
    case "$arg" in --force) continue;; --target=*efi) efi=true;; esac
    args+=("$arg")
done
if "$efi"; then args+=(--no-nvram --removable); fi
exec /usr/sbin/grub-install "${args[@]}"
''',0o755)
    write('usr/lib/jr-installer/efi-readonly','#!/bin/sh\n[ "$#" -eq 0 ] || { echo "JR installer refuses EFI variable writes" >&2; exit 1; }\nexec /usr/bin/efibootmgr\n',0o755)
    # Never mount unrelated filesystems for OS discovery in live mode.
    write('etc/default/grub.d/99-jr-no-prober.cfg','GRUB_DISABLE_OS_PROBER=true\n')
    # e2fsprogs is required for installation, but its automatic all-filesystem
    # maintenance must not inspect unrelated storage from a live session.
    # The marker is removed by the existing installed-system cleanup below;
    # ordinary installed maintenance therefore retains the package defaults.
    for unit in ('e2scrub_all.timer','e2scrub_all.service','e2scrub_reap.service'):
        write('etc/systemd/system/'+unit+'.d/20-jr-live-storage.conf',
              '[Unit]\nConditionPathExists=!/usr/share/jr-installer/live-mode\n')
    if divert:
        upstream=root/'usr/bin/os-prober'
        if upstream.is_symlink() or not upstream.is_file():raise ValueError('Unexpected OS-prober executable')
        subprocess.run(['chroot',str(root),'dpkg-divert','--local','--rename',
            '--divert','/usr/lib/jr-installer/upstream-os-prober','--add','/usr/bin/os-prober'],check=True)
        write('usr/bin/os-prober','#!/bin/sh\n# Automatic foreign-OS probing is disabled in JR live media.\nexit 0\n',0o755)
    write('usr/share/jr-installer/live-mode','x86 Calamares candidate; publication requires qualification\n')
    original_entry=root/'usr/share/applications/jr-welcome.desktop'
    if original_entry.is_symlink() or not original_entry.is_file():raise ValueError('Expected original JR welcome launcher')
    write('usr/share/jr-installer/upstream-jr-welcome.desktop',original_entry.read_text())
    write('usr/share/applications/jr-welcome.desktop','[Desktop Entry]\nType=Application\nName=Try / Install JR OS Lite\nExec=/usr/bin/python3 -s -E -B /usr/share/jr-installer/welcome.py\nIcon=system-software-install\nCategories=System;\n')
    write('usr/share/applications/jr-install-system.desktop','[Desktop Entry]\nType=Application\nName=Install JR OS Lite\nComment=Review and confirm a disk installation\nExec=pkexec /usr/bin/calamares\nIcon=system-software-install\nCategories=System;\n')
    return {'configuration_only':True,'native_installer':'Debian Calamares','authentication':'unchanged auth_admin',
        'explicit_install_confirmation':True,'unsafe_io_steps':False,'nvram_write_policy':'refuse',
        'physical_install_qualified':False,'virtual_install_qualified':False}

if __name__=='__main__':
    if not Path('/.dockerenv').is_file() or os.geteuid()!=0:raise PermissionError('Disposable build container only')
    parser=argparse.ArgumentParser();parser.add_argument('root',type=Path);args=parser.parse_args()
    print(json.dumps(configure(args.root,divert=True),indent=2))

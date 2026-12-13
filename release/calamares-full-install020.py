"""Actual native installation onto the explicitly named disposable QEMU disk."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time


def installation_page(page,running):
    """A bounded read-only observer timeout is not an installer transaction exit."""
    try:return page()
    except subprocess.TimeoutExpired:
        if not running():raise RuntimeError('Native installer exited during status observation')
        print('JR_NATIVE_INSTALL_READ_ONLY_PROBE_TIMEOUT_RETRY_WITHIN_EXISTING_DEADLINE',flush=True)
        return None


def install(call, widgets, activate, wait, running, target, live, password):
    assert Path('/etc/jr-test-installer-full').is_file()
    assert subprocess.check_output(['systemd-detect-virt'], text=True).strip() == 'qemu'
    # Check the actual private credential, not merely the public construction
    # probe. Never print it or change password/account policy.
    import ctypes
    library = ctypes.CDLL('libcrack.so.2')
    check = library.FascistCheck
    check.argtypes = (ctypes.c_char_p, ctypes.c_char_p)
    check.restype = ctypes.c_char_p
    if check(password.encode(), b'/var/cache/cracklib/cracklib_dict'):
        raise RuntimeError('Private fixture credential rejected by native dictionary before UI')
    print('JR_NATIVE_PRIVATE_CREDENTIAL_DICTIONARY_ACCEPTED', flush=True)
    firmware=Path('/etc/jr-test-install-firmware').read_text().strip()
    assert firmware in ('bios','uefi')
    assert Path('/sys/firmware/efi').is_dir()==(firmware=='uefi'),'Private source firmware mismatch'
    medium = Path('/run/live/medium')
    medium.mkdir(parents=True, exist_ok=True)
    assert not medium.is_mount()
    cd = Path('/dev/disk/by-label/JR_LITE_020').resolve(strict=True)
    assert subprocess.check_output(['blockdev', '--getro', str(cd)], text=True).strip() == '1'
    subprocess.run(['mount', '-o', 'ro,nodev,nosuid,noexec', str(cd), str(medium)], check=True)
    source = medium / 'live/filesystem.squashfs'
    assert source.is_file()
    from prepare_squashfs_source020 import prepare
    prepare(source)

    def page():
        return widgets('--installer')

    def button(name):
        def probe():
            found = [w for w in page() if w['name'].replace('&', '') == name
                     and w['role'] in ('button', 'push button') and w['enabled']]
            return found[0] if len(found) == 1 else None
        return wait(probe, 'native installer ' + name)

    # Select the actual serial-resolved disk through its native list item.
    combos = [w for w in page() if w['role'] == 'combo box' and w['enabled']]
    assert len(combos) == 1, 'Ambiguous partition device selector'
    activate(combos[0])
    def target_item():
        found = [w for w in page() if str(target) in w['name']
                 and w['role'] in ('list item', 'menu item') and w['enabled']]
        return found[0] if len(found) == 1 else None
    activate(wait(target_item, 'exact native target disk item'))
    erase = [w for w in page() if w['role'] == 'radio button'
             and 'erase' in w['name'].lower() and w['enabled']]
    assert len(erase) == 1
    activate(erase[0])
    activate(button('Next'))
    def user_fields():
        current = page()
        fields = [w for w in current if w['editable'] and w['focusable'] and w['enabled']]
        plain = sorted([w for w in fields if not w['password']], key=lambda w: (w['y'], w['x']))
        secret = sorted([w for w in fields if w['password']], key=lambda w: (w['y'], w['x']))
        return (plain, secret) if len(plain) == 3 and len(secret) in (2, 4) else None
    plain, secret = wait(user_fields, 'native target account fields')
    def enter(field, value):
        call('python3', '-B', '/usr/bin/qemu-accessible-widgets.py', '--focus', input=json.dumps(field))
        call('xdotool', 'key', 'ctrl+a')
        call('xdotool', 'type', '--delay', '80', '--clearmodifiers', '--file', '-', input=value)
    for index, value in enumerate(('JR Target Test', 'jr-target', 'jr-installed')):
        current, unused = wait(user_fields, 'fresh native account fields')
        enter(current[index], value)
    for index in range(len(secret)):
        unused, current = wait(user_fields, 'fresh native weak-password fields')
        enter(current[index], 'password')
    def weak_rejected():
        current = page()
        next_buttons = [w for w in current if w['name'].replace('&', '') == 'Next'
                        and w['role'] in ('button', 'push button')]
        return (len(next_buttons) == 1 and not next_buttons[0]['enabled']
                and any('dictionary check' in w['name'].lower() for w in current)
                and not any('error loading dictionary' in w['name'].lower() for w in current))
    wait(weak_rejected, 'native weak-password rejection with functional dictionary')
    print('JR_NATIVE_WEAK_PASSWORD_REJECTED', flush=True)
    for index in range(len(secret)):
        unused, current = wait(user_fields, 'fresh native password fields')
        enter(current[index], password)
    for field in page():
        if field['role'] == 'check box' and 'log in automatically' in field['name'].lower() and field['checked']:
            activate(field)
    activate(button('Next'))
    button('Install')
    summary = page()
    assert any(str(target) in w['name'] for w in summary), 'Summary does not identify the actual target'
    assert not any(str(live) in w['name'] for w in summary), 'Summary includes the mounted live source'
    print('JR_NATIVE_INSTALL_SUMMARY_TARGET_VERIFIED', str(target), flush=True)
    time.sleep(6)
    activate(button('Install'))
    confirmation = button('Install Now')
    assert any(w['role'] in ('dialog', 'alert') for w in page()), 'No native final confirmation dialog'
    def finished():
        current = installation_page(page,running)
        if current is None:return None
        if any('installation failed' in w['name'].lower() for w in current):
            try:
                details = widgets('--installer-error')
                print('JR_NATIVE_INSTALL_FAILURE_DETAILS', json.dumps([
                    {key: w[key] for key in ('name', 'role', 'error_text') if key in w}
                    for w in details if w['role'] in ('dialog', 'label', 'text')]), flush=True)
            except Exception as error:
                print('JR_NATIVE_INSTALL_FAILURE_DETAILS_UNAVAILABLE', type(error).__name__, flush=True)
            raise RuntimeError('Actual native installer reported installation failure')
        controls = [w for w in current if w['name'].replace('&', '') in ('Done', 'Finish')
                    and w['role'] in ('button', 'push button') and w['enabled']]
        return (current, controls[0]) if len(controls) == 1 else None
    from capture_kpm020 import Capture
    with Capture():
        activate(confirmation)
        print('JR_NATIVE_FINAL_INSTALL_CONFIRMATION_ACCEPTED', flush=True)
        final, done = wait(finished, 'actual native disk installation completion', seconds=900)
    for field in final:
        if field['role'] == 'check box' and any(s in field['name'].lower() for s in ('reboot', 'restart')) and field['checked']:
            activate(field)

    # Inspect only this serial-bound disk after the real installer unmounted it.
    block = json.loads(subprocess.check_output(['lsblk', '-J', '-p', '-o', 'NAME,FSTYPE,TYPE,MOUNTPOINTS', str(target)], text=True))
    parts = [p for p in block['blockdevices'][0].get('children', []) if p['type'] == 'part' and p['fstype'] == 'ext4']
    assert len(parts) == 1 and not any(parts[0].get('mountpoints') or [])
    installed = Path('/run/jr-installed-qa')
    installed.mkdir(exist_ok=False)
    subprocess.run(['mount', parts[0]['name'], str(installed)], check=True)
    try:
        verified = {}
        if firmware=='uefi':
            esps=[p for p in block['blockdevices'][0].get('children',[]) if p['type']=='part' and p['fstype']=='vfat']
            assert len(esps)==1 and not any(esps[0].get('mountpoints') or [])
            esp=Path('/run/jr-installed-esp-check');esp.mkdir(exist_ok=False)
            subprocess.run(['mount','-o','ro,nodev,nosuid,noexec',esps[0]['name'],str(esp)],check=True)
            try:
                vendor=esp/'EFI/debian/grubx64.efi'
                assert vendor.read_bytes()[:2]==b'MZ','Missing native vendor EFI loader'
                fallback=esp/'EFI/BOOT/BOOTX64.EFI'
                data=fallback.read_bytes();assert data[:2]==b'MZ','Missing native removable EFI loader'
                assert data==vendor.read_bytes(),'Native vendor/fallback EFI loaders differ'
                verified['esp/EFI/BOOT/BOOTX64.EFI']=hashlib.sha256(data).hexdigest()
            finally:subprocess.run(['umount',str(esp)],check=True)

        for name in ('shell.py', 'desktop_mode.py', 'installer.py', 'app_center.py', 'package_policy.py'):
            member = 'usr/share/jr-os-lite/' + name
            expected = hashlib.sha256(subprocess.check_output(['unsquashfs', '-cat', str(source), member])).hexdigest()
            actual = hashlib.sha256((installed / member).read_bytes()).hexdigest()
            assert actual == expected, 'Installed product bytes differ: ' + member
            verified[member] = actual
        kernels=list((installed/'boot').glob('vmlinuz-*'))
        assert len(kernels)==1,'Ambiguous installed kernel'
        for path in (kernels[0],installed/'boot'/('config-'+kernels[0].name.removeprefix('vmlinuz-'))):
            member=path.relative_to(installed).as_posix()
            expected=hashlib.sha256(subprocess.check_output(['unsquashfs','-cat',str(source),member])).hexdigest()
            actual=hashlib.sha256(path.read_bytes()).hexdigest()
            assert actual==expected,'Installed kernel/config differs from qualified source'
            verified[member]=actual
        assert not (installed / 'usr/share/jr-installer/live-mode').exists()
        assert not (installed / 'root/jr-ci-password').exists()
        # Explicit QA-only observer; no account/PAM/auto-login changes. Never
        # distribute this instrumented test disk as a release artifact.
        directory = installed / 'usr/local/lib/jr-qa'
        directory.mkdir(parents=True, exist_ok=False)
        (directory/'virtual-firmware').write_text(firmware+'\n')
        shutil.copyfile('/usr/bin/installed-gdm020.py', directory / 'installed-gdm020.py')
        shutil.copyfile('/usr/bin/installed-auth020.py', directory / 'installed_auth020.py')
        helper=Path('/usr/bin/qemu-user-command.py').read_text()
        (directory/'qemu-user-command.py').write_text(helper.replace("'jr-test'", "'jr-target'"))
        shutil.copyfile('/usr/bin/qemu-gdm-widget.py', directory/'qemu-gdm-widget.py')
        shutil.copy2('/usr/bin/xdotool', installed/'usr/bin/xdotool')
        assert (installed/'usr/bin/xdotool').stat().st_mode & 0o111
        for library in Path('/usr/lib/x86_64-linux-gnu').glob('libxdo.so*'):
            shutil.copyfile(library,installed/'usr/lib/x86_64-linux-gnu'/library.name)
        linked=subprocess.check_output(['chroot',str(installed),'ldd','/usr/bin/xdotool'],text=True,timeout=15)
        assert 'not found' not in linked,'Private installed input-tool dependency missing'
        # Supported Xorg/a11y observation only in this private target copy.
        # Preserve all PAM, locking, autologin and packaged dconf locks.
        import configparser
        gdm=installed/'etc/gdm3/daemon.conf'
        settings=configparser.ConfigParser();settings.optionxform=str;settings.read(gdm)
        if not settings.has_section('daemon'):settings.add_section('daemon')
        settings.set('daemon','WaylandEnable','false')
        with gdm.open('w') as stream:settings.write(stream)
        (installed/'usr/share/gdm/dconf/99-jr-accessibility-test').write_text('[org/gnome/desktop/interface]\ntoolkit-accessibility=true\n')

        unit = installed / 'etc/systemd/system/jr-installed-qualification.service'
        unit.write_text('[Unit]\nAfter=gdm.service\n[Service]\nType=simple\nExecStart=/usr/bin/python3 -B /usr/local/lib/jr-qa/installed-gdm020.py\nNoNewPrivileges=yes\nStandardOutput=tty\nStandardError=tty\nTTYPath=/dev/ttyS0\n[Install]\nWantedBy=graphical.target\n')
        subprocess.run(['systemctl', '--root=' + str(installed), 'enable', unit.name], check=True)
        values=subprocess.check_output(['df','-B1','--output=size,used,avail',str(installed)],text=True).splitlines()[-1].split()
        usage=dict(zip(('total_bytes','used_bytes','available_bytes'),map(int,values)))
        Path('/run/jr-native-install-result.json').write_text(json.dumps({'actual_native_installation': True,
            'target': str(target), 'virtual_firmware':firmware,'secure_boot_qualified':False,'verified_product_files': verified, 'source_squashfs_bytes': source.stat().st_size, 'actual_target_filesystem_usage': usage,
            'qa_observer_added_after_install': True, 'desktop_login_qualified': False,
            'physical_target': False, 'publish_binary': False}, indent=2) + '\n')
    finally:
        subprocess.run(['umount', str(installed)], check=True)
    activate(done)
    wait(lambda: not running(), 'native installer normal finish')
    print('JR_NATIVE_ACTUAL_DISK_INSTALL_SOURCE_PHASE_PASSED', flush=True)

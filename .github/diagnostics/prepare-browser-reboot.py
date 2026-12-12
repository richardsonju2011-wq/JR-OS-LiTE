"""Actual browser installation/setup, real reboot and native GDM authentication.

Reuse the qualified native account-resume controller without claiming a new
account was provisioned by this existing-account fixture. No runtime overlay.
"""
import ast,difflib,hashlib,json,subprocess,sys
from pathlib import Path
source,destination,reports=map(Path,sys.argv[1:4]);browser=sys.argv[4]
if browser not in ('firefox','chromium'):raise ValueError('Unknown browser')
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-browser-trial.py')),
    str(source),str(destination),str(reports),'installed',browser],check=True)
record=json.loads((reports/'fixture-provenance.json').read_text())
def write(name,updated,original):
    path=destination/name
    if name.endswith('.py'):ast.parse(updated)
    path.write_text(updated,encoding='utf-8',newline='\n')
    record['fixtures'][name]={'before_reboot_profile_sha256':hashlib.sha256(original.encode()).hexdigest(),
        'reboot_profile_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    (reports/(name+'.reboot.patch')).write_text(''.join(difflib.unified_diff(original.splitlines(True),updated.splitlines(True),fromfile='original',tofile='reboot-profile')),encoding='utf-8',newline='\n')

name='qemu-app-center.py';original=(destination/name).read_text()
needle='    # Run as the actual ordinary user. Never disable Firefox\'s sandbox.'
if browser=='chromium':needle=needle.replace('Firefox','Chromium')
assert original.count(needle)==1
hook='''    import hashlib,pwd
    account=pwd.getpwnam('jr-test');home=Path(account.pw_dir)
    wait_for(lambda:call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from app_center_lifecycle import packagekit_idle;print(packagekit_idle())").stdout.strip()=='True','idle package manager before actual browser reboot')
    files={relative:hashlib.sha256((home/relative).read_bytes()).hexdigest() for relative in
        ('.config/jr-os-lite/setup.json','.config/jr-os-lite/desktop-mode.json')}
    assert '\\nSession=jr-lite\\n' in Path('/var/lib/AccountsService/users/jr-test').read_text()
    state=Path('/var/lib/jr-browser-reboot.json');assert not state.exists()
    state.write_text(json.dumps({'uid':account.pw_uid,'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text(),
        'files':files,'package':PACKAGE,'application':APPLICATION,'xsession':'jr-lite',
        'package_version':subprocess.check_output(['dpkg-query','-W','-f=${Version}',PACKAGE],text=True)})+'\\n');state.chmod(0o600)
    Path('/run/jr-browser-reboot-requested').touch()
    print('JR_BROWSER_NATIVE_INSTALL_SETUP_BEFORE_REBOOT_PASSED',flush=True)
    raise SystemExit(0)
'''
write(name,original.replace(needle,hook+needle),original)

name='qemu-desktop-check';original=(destination/name).read_text()
needle='        python3 -B /usr/bin/qemu-app-center.py > "$serial" 2>&1\n'
assert original.count(needle)==1
updated=original.replace(needle,needle+'''        if [ -e /run/jr-browser-reboot-requested ]; then
            systemctl reboot
            exit 0
        fi
''')
needle='\ni=0\nwhile '
assert updated.count(needle)==1
updated=updated.replace(needle,'''\nif [ -e /var/lib/jr-browser-reboot.json ]; then
    python3 -B /usr/bin/qemu-browser-resume.py > "$serial" 2>&1
    exit 0
fi
i=0
while ''')
write(name,updated,original)

original=(source/'qemu-onboarding-resume.py').read_text()
updated=original.replace('/var/lib/jr-onboarding-test.json','/var/lib/jr-browser-reboot.json')
selector="    window=wait_for(selector,'remembered JR desktop selector after password login')\n    call('xdotool','windowfocus','--sync',window,'key','Return')\n"
assert updated.count(selector)==1
updated=updated.replace(selector,"    assert state['xsession']=='jr-lite','Unexpected fixture GDM session'\n    def remembered_session():\n        context=json.loads(call('--describe').stdout)\n        return context['environment'].get('XDG_SESSION_DESKTOP')==state['xsession']\n    wait_for(remembered_session,'explicit remembered JR Lite GDM session')\n")
needle="    print('JR_SETUP_AUTHENTICATED_REBOOT_PERSISTENCE_PASSED',flush=True)"
assert updated.count(needle)==1
binary='firefox-esr' if browser=='firefox' else 'chromium'
hook='''    assert call('xdg-settings','get','default-web-browser').stdout.strip()==state['application']
    assert subprocess.check_output(['dpkg-query','-W','-f=${db:Status-Status}',state['package']],text=True)=='installed'
    assert subprocess.check_output(['dpkg-query','-W','-f=${Version}',state['package']],text=True)==state['package_version']
    call('python3','-B','/usr/share/jr-os-lite/package_policy.py')
    browser_process=subprocess.Popen([*HELPER,BINARY,'--new-window','about:blank'])
    def browser_windows():
        result=call('xdotool','search','--onlyvisible','--class','^'+BINARY+'$',check=False)
        return result.stdout.splitlines() if result.returncode==0 else []
    wait_for(lambda:browser_process.poll() is None and bool(browser_windows()),'actual installed browser window after reboot',seconds=90)
    print('JR_BROWSER_NATIVE_SANDBOX_AFTER_AUTHENTICATED_REBOOT_WINDOW_VISIBLE',flush=True)
    for window in browser_windows():call('wmctrl','-ic',window)
    wait_for(lambda:browser_process.poll() is not None and not browser_windows(),'ordinary browser close after reboot',seconds=60)
    print('JR_BROWSER_AUTHENTICATED_REBOOT_PERSISTENCE_PASSED',flush=True)
    print('JR_DEBIAN_DESKTOP_READY',flush=True)
'''.replace('BINARY',repr(binary))
if browser=='chromium':
    hook=hook.replace('    def browser_windows():\n',"    from qemu_keyring import create_native_keyring\n    keyring_requested=False\n    def browser_windows():\n        global keyring_requested\n        if not keyring_requested:keyring_requested=create_native_keyring(call,password)\n")
write('qemu-browser-resume.py',updated.replace(needle,needle+'\n'+hook),original)

name='test-qemu.sh';original=(destination/name).read_text()
needle='tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"\n'
assert original.count(needle)==1
updated=original.replace(needle,needle+'install -m 0644 /input/debian/qemu-browser-resume.py "$root/usr/bin/qemu-browser-resume.py"\n')
assert updated.count('reboot_policy=(-no-reboot)')==1
updated=updated.replace('reboot_policy=(-no-reboot)','reboot_policy=()')
updated=updated.replace('JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED','JR_BROWSER_AUTHENTICATED_REBOOT_PERSISTENCE_PASSED')
write(name,updated,original)
record['scope']='Actual existing-account browser installation/setup then real reboot, unchanged native GDM wrong/correct authentication, persisted hashes/default browser and actual browser launch/close, shutdown/fsck. Does not qualify new account creation, package removal or an upgrade.'
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')

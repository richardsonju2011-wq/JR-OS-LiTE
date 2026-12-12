"""Exercise Firefox's existing JR store/setup path in disposable VM fixtures."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import sys

source, destination, reports = map(Path, sys.argv[1:4])
mode = sys.argv[4] if len(sys.argv)==5 else 'identity-trial'
if len(sys.argv)==6:mode=sys.argv[4]
browser=sys.argv[5] if len(sys.argv)==6 else 'firefox'
if len(sys.argv) not in (4,5,6) or mode not in ('identity-trial','installed') or browser not in ('firefox','chromium'):
    raise ValueError('Unknown browser qualification mode')
if browser!='firefox' and mode!='installed':raise ValueError('Chromium requires actual installed-product qualification')
reports.mkdir(parents=True, exist_ok=False)
records = {}
for name in ('qemu-app-center.py', 'qemu-setup-ui.py'):
    original = (source/name).read_bytes()
    target = destination/name
    if target.resolve() == (source/name).resolve() or target.read_bytes() != original:
        raise ValueError('Requires an exact separate disposable fixture copy')
    text = original.decode('utf-8').replace('\r\n', '\n')
    updated = text
    if name == 'qemu-setup-ui.py':
        replacements = {
            "parser.add_argument('--desktop-mode',choices=('lite','gnome'))":
                "parser.add_argument('--desktop-mode',choices=('lite','gnome'))\nparser.add_argument('--browser',choices=('later','firefox'),default='later')",
            'wizard.automatic.set(options.enable_automatic_login)':
                'wizard.automatic.set(options.enable_automatic_login)\nwizard.browser.set(options.browser)',
            "assert values.browser=='later' and": "assert values.browser==options.browser and",
        }
    else:
        replacements = {
            "PACKAGE='gnome-calculator'": "PACKAGE='firefox-esr'",
            "SEARCH_QUERY='GNOME Calculator'": "# Browser entry qualification; catalog search is covered separately.",
            "APPLICATION='org.gnome.Calculator.desktop'": "APPLICATION='firefox-esr.desktop'",
            "'/usr/share/jr-os-lite/app_center.py'],stdout=log,stderr=log)":
                "'/usr/share/jr-os-lite/app_center.py','--browser','firefox'],stdout=log,stderr=log)",
        }
        start = updated.index('    search_started=time.monotonic()')
        end = updated.index('    def transaction(removing):', start)
        updated = updated[:start]+"    wait_for(lambda:any('firefox' in w['name'].lower() for w in widgets(find_name='Firefox ESR')),'actual selected Firefox package details',seconds=240)\n    print('JR_FIREFOX_EXISTING_BROWSER_STORE_ENTRY_VISIBLE',flush=True)\n"+updated[end:]
        start = updated.index('    # Native app launch proves more than a changed package status.')
        end = updated.index('    # Regress the observed removal failure:',start)
        updated = updated[:start]+"""    native_task('qemu-setup-ui.py','firefox-selection-setup','--browser','firefox')
    assert call('xdg-settings','get','default-web-browser').stdout.strip()==APPLICATION
    assert call('python3','-c',"import sys;sys.path.insert(0,'/usr/share/jr-os-lite');from first_setup import read_preferences;p,complete=read_preferences();assert complete and p.browser=='firefox';print('saved')").stdout.strip()=='saved'
    print('JR_FIREFOX_REAL_SETUP_DEFAULT_AND_PREFERENCES_PASSED',flush=True)
    # Run as the actual ordinary user. Never disable Firefox's sandbox.
    app=subprocess.Popen([*HELPER,'firefox-esr','--no-remote','--new-window','about:blank'],
                         stdout=log,stderr=log)
    browser_started=time.monotonic()
    print('JR_FIREFOX_LAUNCH_STARTED',json.dumps({'pid':app.pid,'monotonic':browser_started}),flush=True)
    def browser_windows():
        result=call('xdotool','search','--onlyvisible','--class','^firefox-esr$',check=False)
        return result.stdout.splitlines() if result.returncode==0 else []
    try:
        wait_for(lambda:app.poll() is None and bool(browser_windows()),'actual installed Firefox window',seconds=90)
    except Exception:
        # Observe the original failure, never retry or make it a pass. Publish
        # the native log before any potentially slow failure-cleanup queries.
        log.flush()
        print('JR_FIREFOX_FAILED_LAUNCH',json.dumps({'pid':app.pid,'returncode':app.poll(),
            'elapsed':time.monotonic()-browser_started}),flush=True)
        print('JR_FIREFOX_NATIVE_LOG_BEFORE_CLEANUP',Path('/tmp/jr-app-center-test.log').read_text()[-16000:],flush=True)
        for arguments in [('wmctrl','-lpGx'),('xprop','-root','_NET_CLIENT_LIST'),
                          ('xwininfo','-root','-tree'),('ps','-eo','pid,ppid,comm,stat,pcpu,rss,wchan:24'),
                          ('dpkg-query','-W','-f=${Package} ${Version}\\n','firefox-esr')]:
            try:
                observation=call(*arguments,check=False,timeout=10)
                print('JR_FIREFOX_FAILED_LAUNCH_READ_ONLY',json.dumps({'command':arguments,
                    'elapsed':time.monotonic()-browser_started,'status':observation.returncode,
                    'stdout':observation.stdout[-12000:],'stderr':observation.stderr[-2000:]}),flush=True)
            except (RuntimeError,subprocess.TimeoutExpired) as error:
                print('JR_FIREFOX_LAUNCH_DIAGNOSTIC_UNAVAILABLE',arguments,type(error).__name__,flush=True)
        raise
    print('JR_FIREFOX_NATIVE_SANDBOX_NOT_DISABLED_WINDOW_VISIBLE',flush=True)
    for window in browser_windows():call('wmctrl','-ic',window)
    wait_for(lambda:app.poll() is not None and not browser_windows(),'ordinary Firefox window close',seconds=60)
"""+updated[end:]
        updated = updated.replace("    print('JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED',flush=True)",
            "    print('JR_FIREFOX_SELECTION_INSTALL_LAUNCH_REMOVE_PASSED',flush=True)\n    print('JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED',flush=True)")
    for needle, replacement in replacements.items():
        expected = 1
        if name == 'qemu-app-center.py' and needle == "call('gnome-software','--details='+APPLICATION)":
            expected = 1  # The initial catalog navigation was deliberately removed.
        if updated.count(needle) != expected:
            raise ValueError('Original qualification fixture changed: '+name)
        updated = updated.replace(needle, replacement)
    if browser=='chromium':
        # Same native workflow and assertions, actual Debian package/browser;
        # Chromium has no Firefox remote-instance option. Never alter sandbox.
        updated=updated.replace("'--no-remote',",'').replace('firefox-esr','chromium')
        updated=updated.replace('Firefox ESR','Chromium').replace('Firefox','Chromium')
        updated=updated.replace('FIREFOX','CHROMIUM').replace('firefox','chromium')
        if name=='qemu-app-center.py':
            needle='    def browser_windows():\n'
            assert updated.count(needle)==1
            updated=updated.replace(needle,"    from qemu_keyring import create_native_keyring\n    keyring_requested=False\n"+needle+"        global keyring_requested\n        if not keyring_requested:keyring_requested=create_native_keyring(call,password)\n")
    ast.parse(updated)
    target.write_text(updated, encoding='utf-8', newline='\n')
    (reports/(name+'.patch')).write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),
        fromfile='qualified-'+name,tofile='firefox-trial-'+name)),encoding='utf-8',newline='\n')
    records[name] = {'original_sha256':hashlib.sha256(original).hexdigest(),
                     'trial_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
# Installed mode qualifies the actual product: verify source identity without
# replacing any App Center or package/cache policy in the guest image.
if mode=='installed':
    controller=destination/'qemu-app-center.py';before=controller.read_bytes();text=before.decode('utf-8')
    forced="[*APP_HELPER,'env','GSK_RENDERER=cairo','python3'"
    if text.count(forced)!=1:raise ValueError('Review the existing store renderer fixture')
    # Exercise the deployed session's actual renderer environment. Earlier
    # experiments explicitly qualified the software-rendering Cairo path.
    updated=text.replace(forced,"[*APP_HELPER,'python3'")
    ast.parse(updated);controller.write_text(updated,encoding='utf-8',newline='\n')
    records['qemu-app-center.py']['before_default_renderer_sha256']=hashlib.sha256(before).hexdigest()
    records['qemu-app-center.py']['trial_sha256']=hashlib.sha256(controller.read_bytes()).hexdigest()
    (reports/'default-renderer.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='software-renderer-browser-fixture',tofile='actual-session-renderer-fixture')),encoding='utf-8',newline='\n')
    product=source.parent/'scripts/app_center.py';original=product.read_bytes()
    if original.decode('utf-8').count("'--details='+BROWSERS[browser][1]")!=1:
        raise ValueError('Installed browser identity implementation changed; review it')
    product_sha=hashlib.sha256(original).hexdigest()
    target=destination/'test-qemu.sh';original=(source/'test-qemu.sh').read_bytes()
    if target.read_bytes()!=original:raise ValueError('Requires unchanged installed-product fixture')
    text=original.decode('utf-8').replace('\r\n','\n')
    needle='tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"\n'
    if text.count(needle)!=1:raise ValueError('Extraction changed')
    check=('test "$(sha256sum "$root/usr/share/jr-os-lite/app_center.py" | cut -d \' \' -f1)" = "'+product_sha+'"\n'
           'sha256sum "$root/usr/share/jr-os-lite/app_center.py" > /evidence/app-center-installed-SHA256SUMS\n')
    if browser=='chromium':check+='install -m 0644 /input/debian/qemu_keyring.py "$root/usr/bin/qemu_keyring.py"\n'
    updated=text.replace(needle,needle+check);target.write_text(updated,encoding='utf-8',newline='\n')
    records['test-qemu.sh']={'original_sha256':hashlib.sha256(original).hexdigest(),'trial_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    (reports/'test-qemu.sh.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),fromfile='ordinary-fixture',tofile='installed-browser-verification')),encoding='utf-8',newline='\n')
    (reports/'fixture-provenance.json').write_text(json.dumps({'browser':browser,'fixtures':records,'actual_installed_app_center_sha256':product_sha,'scope':'Actual installed '+browser+' entry using the deployed session renderer environment (no fixture-forced Cairo), native setup/default preferences, normal-user browser window and removal; original PAM/locking/protected-package/cleanup/fsck assertions retained. No App Center/cache/kernel/Android overlay or production policy changes in this VM fixture. Reboot persistence, Chromium and actual package upgrades are separate gates.'},indent=2)+'\n',encoding='utf-8',newline='\n')
    raise SystemExit(0)

# Propose only a browser-entry identity fix in the disposable disk. The base
# archive remains frozen and every original byte is checked before replacement.
product_source = source.parent/'scripts/app_center.py'
original = product_source.read_bytes()
text = original.decode('utf-8').replace('\r\n', '\n')
needle = "'--details-pkg='+BROWSERS[browser][0]"
if text.count(needle)!=1:raise ValueError('Browser entry source changed; review again')
updated = text.replace(needle,"'--details='+BROWSERS[browser][1]")
ast.parse(updated)
trial = destination/'app-center-browser-trial.py'
trial.write_text(updated,encoding='utf-8',newline='\n')
(records_key, original_sha) = ('app_center.py',hashlib.sha256(original).hexdigest())
records[records_key] = {'original_sha256':original_sha,
                       'trial_sha256':hashlib.sha256(trial.read_bytes()).hexdigest()}
(reports/'app_center.py.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),
    fromfile='product-app-center',tofile='disposable-browser-identity-trial')),encoding='utf-8',newline='\n')
target = destination/'test-qemu.sh'
original = (source/'test-qemu.sh').read_bytes()
if target.read_bytes()!=original:raise ValueError('Requires unchanged test-qemu.sh fixture')
text = original.decode('utf-8').replace('\r\n','\n')
needle = 'tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"\n'
if text.count(needle)!=1:raise ValueError('Original extraction step changed')
overlay = ('# Explicit one-line App Center identity experiment, disposable disk only.\n'
           'test "$(sha256sum "$root/usr/share/jr-os-lite/app_center.py" | cut -d \' \' -f1)" = "'+original_sha+'"\n'
           'sha256sum "$root/usr/share/jr-os-lite/app_center.py" /input/debian/app-center-browser-trial.py > /evidence/app-center-overlay-SHA256SUMS\n'
           'install -m 0644 /input/debian/app-center-browser-trial.py "$root/usr/share/jr-os-lite/app_center.py"\n')
updated = text.replace(needle,needle+overlay)
target.write_text(updated,encoding='utf-8',newline='\n')
records['test-qemu.sh'] = {'original_sha256':hashlib.sha256(original).hexdigest(),
                          'trial_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
(reports/'test-qemu.sh.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),
    fromfile='original-fixture',tofile='disposable-browser-identity-fixture')),encoding='utf-8',newline='\n')
(reports/'fixture-provenance.json').write_text(json.dumps({'fixtures':records,
    'scope':'Actual Firefox browser-entry installation, real JR setup selection/default preferences, browser launch and removal in disposable QEMU. Original PAM/locking/protected-package/cleanup/fsck controls retained. One explicit pre-boot App Center browser identity overlay; base archive remains unchanged. No production or Android changes. Browser reboot persistence and actual package upgrades are not covered.'},indent=2)+'\n',encoding='utf-8',newline='\n')

"""Exercise Firefox's existing JR store/setup path in disposable VM fixtures."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import sys

source, destination, reports = map(Path, sys.argv[1:])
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
            "call('gnome-software','--details='+APPLICATION)":
                "call('gnome-software','--details-pkg='+PACKAGE)",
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
    def browser_windows():
        result=call('xdotool','search','--onlyvisible','--class','^firefox-esr$',check=False)
        return result.stdout.splitlines() if result.returncode==0 else []
    wait_for(lambda:app.poll() is None and bool(browser_windows()),'actual installed Firefox window',seconds=90)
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
    ast.parse(updated)
    target.write_text(updated, encoding='utf-8', newline='\n')
    (reports/(name+'.patch')).write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),
        fromfile='qualified-'+name,tofile='firefox-trial-'+name)),encoding='utf-8',newline='\n')
    records[name] = {'original_sha256':hashlib.sha256(original).hexdigest(),
                     'trial_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
(reports/'fixture-provenance.json').write_text(json.dumps({'fixtures':records,
    'scope':'Actual Firefox browser-entry installation, real JR setup selection/default preferences, browser launch and removal in disposable QEMU. Original PAM/locking/protected-package/cleanup/fsck controls retained. No production or Android changes. Browser reboot persistence and actual package upgrades are not covered.'},indent=2)+'\n',encoding='utf-8',newline='\n')

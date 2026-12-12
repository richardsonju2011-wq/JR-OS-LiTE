"""Private virtual-test observer, never part of the distributable image.

This first disk-boot gate proves GDM/account/product startup, not human desktop
login. It deliberately does not provision an account or bypass authentication.
"""
import configparser
from pathlib import Path
import pwd
import subprocess
import time
import traceback

try:
    assert subprocess.check_output(['systemd-detect-virt'], text=True).strip() == 'qemu'
    end = time.monotonic() + 180
    while time.monotonic() < end:
        if all(subprocess.run(['systemctl', 'is-active', '--quiet', name]).returncode == 0
               for name in ('gdm.service', 'graphical.target')):
            break
        time.sleep(2)
    else:
        raise RuntimeError('Installed GDM/graphical target did not start')
    account = pwd.getpwnam('jr-target')
    assert account.pw_uid >= 1000
    assert subprocess.check_output(['passwd', '-S', 'jr-target'], text=True).split()[1] == 'P'
    assert 'sudo' in subprocess.check_output(['id', '-nG', 'jr-target'], text=True).split()
    assert not Path('/usr/share/jr-installer/live-mode').exists()
    assert not Path('/root/jr-ci-password').exists(), 'Source fixture secret entered installed product'
    config = configparser.ConfigParser()
    config.read('/etc/gdm3/daemon.conf')
    assert not config.getboolean('daemon', 'AutomaticLoginEnable', fallback=False)
    automatic=subprocess.check_output(['gdbus','call','--system','--dest','org.freedesktop.Accounts',
        '--object-path','/org/freedesktop/Accounts/User'+str(account.pw_uid),'--method',
        'org.freedesktop.DBus.Properties.Get','org.freedesktop.Accounts.User','AutomaticLogin'],text=True,timeout=15)
    assert '<false>' in automatic,'Installed account unexpectedly permits automatic login'
    assert Path('/usr/share/jr-os-lite/shell.py').is_file()
    print('JR_ACTUAL_INSTALLED_GDM_ACCOUNT_READY', flush=True)
    time.sleep(10)  # Preserve an actual installed-system screenshot.
except Exception:
    traceback.print_exc()
    print('JR_ACTUAL_INSTALLED_GDM_ACCOUNT_FAILED', flush=True)
    subprocess.run(['journalctl', '-b', '-u', 'gdm', '--no-pager', '-n', '100'])
    raise
finally:
    subprocess.run(['systemctl', 'poweroff'])

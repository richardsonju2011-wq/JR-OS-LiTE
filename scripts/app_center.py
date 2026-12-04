"""JR App Center launches the genuine Debian GNOME Software/PackageKit UI."""
import argparse
import os
import subprocess
import tkinter as tk
from tkinter import messagebox
from package_policy import verify_installed_policy
from app_center_lifecycle import supervise
from repository_refresh import catalog_metadata_present, refresh_catalog

BROWSERS = {'firefox': ('firefox-esr', 'firefox-esr.desktop'),
            'chromium': ('chromium', 'chromium.desktop')}


def launch(mode='overview', browser=None, refresh=False):
    if os.name != 'posix':
        raise RuntimeError('JR App Center requires the installed Linux image')
    verify_installed_policy()
    if refresh or not catalog_metadata_present():
        if not refresh_catalog():return 0
    # No privileged commands, repositories or unattended transactions are added.
    # PackageKit/Polkit handle authorization and safe transaction cancellation.
    if subprocess.check_output(['gsettings','get','org.gnome.software','download-updates'],text=True).strip() != 'false':
        subprocess.run(['gsettings','set','org.gnome.software','download-updates','false'],check=True)
    arguments = ['/usr/bin/gnome-software', '--mode='+mode]
    if browser:
        arguments = ['/usr/bin/gnome-software', '--details-pkg='+BROWSERS[browser][0]]
    return supervise(arguments)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=('overview','installed','updates'),default='overview')
    parser.add_argument('--browser',choices=BROWSERS)
    parser.add_argument('--refresh',action='store_true',help='Manually refresh repository metadata before opening the store')
    args=parser.parse_args()
    try: launch(args.mode,args.browser,args.refresh)
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as error:
        root=tk.Tk();root.withdraw()
        messagebox.showerror('JR App Center',str(error),parent=root);root.destroy()
        raise SystemExit(1)


if __name__=='__main__':main()

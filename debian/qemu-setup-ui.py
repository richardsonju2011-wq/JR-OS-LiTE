"""Drive real Tk buttons and the real Linux setup backend, without mocks."""
from pathlib import Path
import sys
import argparse
import tkinter as tk
import time
sys.path.insert(0,'/usr/share/jr-os-lite')
from first_setup import SetupWizard, read_preferences, save_preferences

# A disposable existing-account fixture can have a previously complete record.
# Make the real backend prove completion again rather than accepting that record.
values,_=read_preferences()
save_preferences(values,complete=False)

parser=argparse.ArgumentParser()
parser.add_argument('--allow-authentication-retry',action='store_true')
parser.add_argument('--enable-automatic-login',action='store_true')
parser.add_argument('--desktop-mode',choices=('lite','gnome'))
options=parser.parse_args()
root=tk.Tk();wizard=SetupWizard(root)
if options.desktop_mode:wizard.desktop.set(options.desktop_mode)
wizard.automatic.set(options.enable_automatic_login)
deadline=time.monotonic()+(180 if options.allow_authentication_retry else 90)
def drive():
    if time.monotonic()>deadline:
        print('JR_SETUP_UI_TIMEOUT',wizard.status.get(),flush=True);root.destroy();return
    # Invoke the actual success dialog's OK button; never replace its function.
    try:
        if root.tk.call('winfo','exists','.__tk__messagebox.ok'):
            root.tk.call('.__tk__messagebox.ok','invoke');return
    except tk.TclError:pass
    if wizard.busy:
        root.after(100,drive);return
    print('JR_SETUP_REAL_UI_PAGE',wizard.index,wizard.status.get(),flush=True)
    if wizard.index==3 and options.enable_automatic_login:
        assert any('anyone with physical access' in child.cget('text') for child in wizard.body.winfo_children() if child.winfo_class()=='TLabel'),'Automatic-login warning was not drawn'
        print('JR_OPTIONAL_AUTOLOGIN_SECURITY_WARNING_VISIBLE',flush=True)
    if wizard.index==5 and wizard.status.get().startswith('Setup incomplete:'):
        root.destroy();return
    wizard.next.invoke()
    root.after(3000 if wizard.index<5 else 100,drive)
root.after(3000,drive);root.mainloop()
values,complete=read_preferences()
assert complete,'Real setup backend did not complete'
assert values.browser=='later' and values.automatic_login is options.enable_automatic_login and values.updates=='manual'
assert values.performance=='maximum'
if options.desktop_mode:assert values.desktop==options.desktop_mode
import subprocess
assert subprocess.check_output(['gsettings','get','org.gnome.desktop.interface','enable-animations'],text=True).strip()=='false'
assert Path.home().joinpath('.config/autostart/jr-first-setup.desktop').is_file()
print('JR_REAL_SETUP_UI_AND_PERSISTENCE_PASSED',flush=True)

"""JR user preferences after GDM's standard secure first-account provisioning.

No passwords are collected or stored here. AccountsService/Polkit authorize
login-policy changes; GNOME Software handles browser installation separately.
"""
import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import re
import subprocess
import sys
import tempfile
from threading import Thread
import tkinter as tk
from tkinter import messagebox, ttk

from app_center import BROWSERS
from desktop_mode import remember, selected, save_login_selection
from package_policy import verify_installed_policy

BG, FG, ACCENT = '#101923', '#e6f2f4', '#61ddca'


@dataclass(frozen=True)
class Preferences:
    desktop: str = 'lite'
    browser: str = 'later'
    automatic_login: bool = False
    performance: str = 'maximum'
    updates: str = 'manual'

    def validate(self):
        if (self.desktop not in ('lite','gnome') or self.browser not in (*BROWSERS,'later')
                or type(self.automatic_login) is not bool or self.performance not in ('maximum','balanced')
                or self.updates != 'manual'):
            raise ValueError('Unsupported JR setup preference')
        return self


def preference_path(home=None):
    return (home or Path.home())/'.config/jr-os-lite/setup.json'


def read_preferences(home=None):
    defaults=Preferences(desktop=selected(home) or 'lite')
    try:
        with preference_path(home).open('rb') as stream:
            data=stream.read(32769)
        if len(data)>32768:return defaults,False
        record=json.loads(data)
        values=Preferences(**record['preferences']).validate()
        return values,record.get('complete') is True
    except (OSError,TypeError,ValueError,KeyError):return defaults,False


def save_preferences(values,*,complete,applied=(),home=None):
    values.validate()
    path=preference_path(home);path.parent.mkdir(parents=True,exist_ok=True)
    descriptor,name=tempfile.mkstemp(prefix='.setup-',dir=path.parent)
    try:
        with os.fdopen(descriptor,'w',encoding='utf-8') as stream:
            json.dump({'schema':1,'preferences':asdict(values),'complete':bool(complete),
                       'applied':list(applied)},stream,indent=2)
            stream.flush();os.fsync(stream.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)


def browser_installed(browser,applications=Path('/usr/share/applications')):
    return browser=='later' or (applications/BROWSERS[browser][1]).is_file()


def command(arguments,*,timeout=120):
    result=subprocess.run(arguments,capture_output=True,text=True,timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f'{arguments[0]} exited {result.returncode}')
    return result.stdout.strip()


def account_property(name):
    return command(['gdbus','call','--system','--dest','org.freedesktop.Accounts',
        '--object-path',f'/org/freedesktop/Accounts/User{os.getuid()}',
        '--method','org.freedesktop.DBus.Properties.Get','org.freedesktop.Accounts.User',name])


def apply_preferences(values,home=None):
    values.validate()
    if os.name!='posix' or os.getuid()==0:
        raise RuntimeError('Apply setup as the signed-in JR user in the Linux image')
    if not browser_installed(values.browser):
        raise ValueError('Install the selected browser through App Center, or choose Install later')
    verify_installed_policy()
    if not re.search(r'<(?:uint32 |int32 )?0>',account_property('PasswordMode')):
        raise RuntimeError('Set an account password in GNOME Settings before completing setup')
    applied=[]
    save_preferences(values,complete=False,applied=applied,home=home)
    try:
        command(['gsettings','set','org.gnome.software','download-updates','false'])
        applied.append('manual updates')
        command(['gsettings','set','org.gnome.desktop.interface','enable-animations',
                 'false' if values.performance=='maximum' else 'true'])
        applied.append('performance appearance')
        if values.browser!='later':
            command(['xdg-settings','set','default-web-browser',BROWSERS[values.browser][1]])
            applied.append('default browser')
        current=account_property('AutomaticLogin')
        match=re.search(r'<(true|false)>',current)
        if not match:raise RuntimeError('Cannot verify current automatic-login policy')
        desired='true' if values.automatic_login else 'false'
        if match[1]!=desired:
            # Native password entry/retry needs a human-length finite request.
            # Keep the child deadline shorter than its outer process bound.
            command(['gdbus','call','--system','--interactive','--timeout','120','--dest','org.freedesktop.Accounts',
                '--object-path',f'/org/freedesktop/Accounts/User{os.getuid()}',
                '--method','org.freedesktop.Accounts.User.SetAutomaticLogin',desired],timeout=150)
        if f'<{desired}>' not in account_property('AutomaticLogin'):
            raise RuntimeError('Login change was not applied; authorization may have been cancelled')
        applied.append('authenticated login policy')
        save_login_selection(values.desktop,home)
        applied.append('desktop selection')
    except Exception:
        save_preferences(values,complete=False,applied=applied,home=home)
        raise
    save_preferences(values,complete=True,applied=applied,home=home)
    # XDG autostart no longer starts Python once onboarding is complete.
    autostart=(home or Path.home())/'.config/autostart/jr-first-setup.desktop'
    autostart.parent.mkdir(parents=True,exist_ok=True)
    autostart.write_text('[Desktop Entry]\nType=Application\nHidden=true\n')
    return applied


class SetupWizard:
    TITLES=('Welcome','Desktop','Browser','Login','Updates & performance','Review')
    def __init__(self,root,home=None):
        self.root,self.home=root,home
        self.saved,_=read_preferences(home)
        self.desktop=tk.StringVar(value=self.saved.desktop)
        self.browser=tk.StringVar(value=self.saved.browser)
        self.automatic=tk.BooleanVar(value=self.saved.automatic_login)
        self.performance=tk.StringVar(value=self.saved.performance)
        self.status=tk.StringVar();self.messages=SimpleQueue();self.busy=False;self.index=0;self.previews=[]
        root.title('Welcome to JR OS Lite');root.geometry('920x660');root.configure(bg=BG)
        style=ttk.Style(root);style.theme_use('clam')
        style.configure('.',background=BG,foreground=FG)
        style.configure('TButton',padding=(12,8),foreground=ACCENT,background='#1c2b38')
        ttk.Label(root,text='JR  /  OS Lite',foreground=ACCENT,font=('DejaVu Sans',24,'bold')).pack(anchor='w',padx=30,pady=18)
        self.heading=ttk.Label(root,font=('DejaVu Sans',19,'bold'));self.heading.pack(anchor='w',padx=30)
        self.body=ttk.Frame(root,padding=30);self.body.pack(fill='both',expand=True)
        ttk.Label(root,textvariable=self.status,wraplength=850).pack(fill='x',padx=30,pady=8)
        navigation=ttk.Frame(root,padding=(30,10));navigation.pack(fill='x')
        self.back=ttk.Button(navigation,text='Back',command=lambda:self.show(self.index-1));self.back.pack(side='left')
        self.next=ttk.Button(navigation,text='Next',command=self.advance);self.next.pack(side='right')
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.show(0)

    def text(self,text):ttk.Label(self.body,text=text,wraplength=820,justify='left').pack(anchor='w',pady=12)
    def show(self,index):
        self.index=index;self.previews=[]
        for widget in self.body.winfo_children():widget.destroy()
        self.heading.configure(text=f'{index+1} / 6   {self.TITLES[index]}')
        self.status.set('');self.back.state(['disabled' if index==0 else '!disabled'])
        self.next.configure(text='Apply reviewed preferences' if index==5 else 'Next')
        if index==0:
            self.text('Your desktop, your choice. Both JR desktops share your files, applications and Android controls.')
            self.text('Keep your account password private. This wizard never asks for or stores it. Login-policy changes use the normal system authentication dialog.')
            self.text('Android stays off until requested. Physical Chromebook qualification is pending; this RC1 does not authorize a hardware trial.')
        elif index==1:
            self.text('Lite is recommended for low-memory devices. Changing an active desktop requires logout, not a reboot.')
            for mode,title in [('lite','JR Lite — optimized Openbox'),('gnome','JR Desktop — genuine GNOME / Yaru')]:
                ttk.Radiobutton(self.body,text=title,variable=self.desktop,value=mode).pack(anchor='w',pady=5)
            previews=ttk.Frame(self.body);previews.pack(fill='both',expand=True)
            source=Path('/usr/share/jr-os-lite/setup-previews')
            if not source.is_dir():source=Path(__file__).resolve().parents[1]/'debian/setup-previews'
            for mode in ('lite','gnome'):
                panel=ttk.Frame(previews);panel.pack(side='left',padx=10)
                try:
                    original=tk.PhotoImage(file=source/f'{mode}.png')
                    factor=max(1,(original.width()+359)//360,(original.height()+219)//220)
                    image=original.subsample(factor,factor)
                    self.previews.append(image);ttk.Label(panel,image=image).pack()
                except (OSError,tk.TclError):ttk.Label(panel,text='Capture unavailable').pack()
                ttk.Label(panel,text=mode.upper()+' · actual virtual-session capture').pack()
            self.text('Previews are genuine captured interfaces; wallpaper and build labels can differ. They are not target-hardware evidence.')
        elif index==2:
            for value,title in [('firefox','Firefox ESR'),('chromium','Chromium'),('later','Install a browser later')]:
                ttk.Radiobutton(self.body,text=title,variable=self.browser,value=value).pack(anchor='w',pady=8)
            self.text('If your choice is not installed, open its Debian package in App Center, review installation and authorize it there. Choose Install later to proceed without downloading a browser.')
            ttk.Button(self.body,text='Open selected browser in App Center',command=self.install_browser).pack(anchor='w',pady=15)
        elif index==3:
            ttk.Checkbutton(self.body,text='Enable automatic login (optional)',variable=self.automatic).pack(anchor='w',pady=12)
            self.text('Password login is the default. Automatic login lets anyone with physical access enter your account after startup without your password. Screen locking still requires your account password. Changing login policy requires system authorization.')
            ttk.Button(self.body,text='Open GNOME account settings',command=self.account_settings).pack(anchor='w',pady=12)
        elif index==4:
            self.text('Updates are manual. Use App Center → Updates or normal APT terminal commands. JR boot-critical systemd packages are protected until a compatible, security-reviewed JR update is available.')
            for value,title in [('maximum','Maximum performance — reduce animations'),('balanced','GNOME animations — desktop default')]:
                ttk.Radiobutton(self.body,text=title,variable=self.performance,value=value).pack(anchor='w',pady=10)
            self.text('Neither choice disables kernel security, thermal protection, power management or essential services. No Android runtime starts automatically.')
        else:
            values=self.values()
            self.text(f'Desktop: {values.desktop}\nBrowser: {values.browser}\nLogin: '+
                      ('Automatic (authorization required)' if values.automatic_login else 'Password')+
                      f'\nUpdates: manual\nPerformance: {values.performance}\nAndroid: off at startup')
            self.text('Apply only after reviewing these choices. If authorization is cancelled, setup remains incomplete and reports which changes have already applied. No password is written into JR preferences.')

    def values(self):return Preferences(self.desktop.get(),self.browser.get(),self.automatic.get(),self.performance.get()).validate()
    def advance(self):
        if self.index==2 and not browser_installed(self.browser.get()):
            self.status.set('Install the selected browser first, or choose Install later.');return
        if self.index<5:self.show(self.index+1);return
        values=self.values();self.busy=True;self.next.state(['disabled']);self.back.state(['disabled'])
        self.status.set('Applying reviewed choices. Complete or cancel any system authorization dialog.')
        def worker():
            try:self.messages.put(('success',apply_preferences(values,self.home)))
            except Exception as error:self.messages.put(('error',str(error)))
        Thread(target=worker,name='jr-setup-apply').start();self.root.after(80,self.poll)
    def poll(self):
        try:kind,payload=self.messages.get_nowait()
        except Empty:self.root.after(80,self.poll);return
        self.busy=False
        if kind=='error':
            self.next.state(['!disabled']);self.back.state(['!disabled'])
            self.status.set('Setup incomplete: '+str(payload)+' Some earlier choices may already have applied.');return
        messagebox.showinfo('JR setup saved','Preferences are saved. A desktop change takes effect after logging out and selecting the remembered session.',parent=self.root)
        self.root.destroy()
    def install_browser(self):
        if self.browser.get()=='later':self.status.set('No browser selected for installation.');return
        try:subprocess.Popen([sys.executable,'-s','-E','-B',str(Path(__file__).with_name('app_center.py')),'--browser',self.browser.get()])
        except OSError as error:self.status.set(str(error))
    def account_settings(self):
        try:subprocess.Popen(['gnome-control-center'])
        except OSError as error:self.status.set(str(error))
    def close(self):
        if self.busy:self.status.set('Finish or cancel the authorization dialog before closing setup.');return
        self.root.destroy()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--autostart',action='store_true')
    args=parser.parse_args()
    if args.autostart:
        if os.name!='posix' or os.getuid()<1000 or os.environ.get('XDG_SESSION_CLASS')=='greeter':return
        if read_preferences()[1]:return
    root=tk.Tk();SetupWizard(root);root.mainloop()


if __name__=='__main__':main()

"""Select an exclusive desktop for the next JR login. Never starts a second WM."""
import argparse
import configparser
import os
import json
import time
from pathlib import Path
import subprocess
import tkinter as tk

SESSIONS = {'lite':'jr-lite', 'gnome':'jr-gnome'}
NATIVE_SESSIONS = {'lite':('jr-os-lite','x11'), 'gnome':('jr-wayland','wayland')}
WAYLAND_ENTRY = Path('/usr/share/wayland-sessions/jr-wayland.desktop')


def selected(home=None):
    home=home or Path.home()
    try:
        mode=json.loads((home/'.config/jr-os-lite/desktop-mode.json').read_text())['mode']
        if mode in SESSIONS:return mode
    except (OSError,ValueError,KeyError,TypeError):pass
    parser=configparser.ConfigParser()
    try:parser.read(home/'.dmrc')
    except configparser.Error:return None
    value=parser.get('Desktop','Session',fallback='')
    return next((mode for mode,session in SESSIONS.items()
                 if value in (session,NATIVE_SESSIONS[mode][0])),None)


def remember(mode,home=None,*,session='jr-os-lite'):
    if mode not in SESSIONS: raise ValueError('Unknown JR desktop mode')
    if session not in ('jr-os-lite',NATIVE_SESSIONS[mode][0]):raise ValueError('Wrong desktop session')
    home=home or Path.home()
    path=home/'.dmrc'
    if path.is_symlink(): raise ValueError('Refusing symbolic-link login preferences')
    parser=configparser.ConfigParser()
    parser.read(path)
    if not parser.has_section('Desktop'): parser.add_section('Desktop')
    # Keep the independent preference even when GDM rewrites its session file.
    parser.set('Desktop','Session',session)
    import tempfile
    descriptor,name=tempfile.mkstemp(prefix='.jr-mode-',dir=home)
    try:
        with os.fdopen(descriptor,'w') as stream: parser.write(stream)
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)
    settings=home/'.config/jr-os-lite'
    settings.mkdir(parents=True,exist_ok=True)
    descriptor,name=tempfile.mkstemp(prefix='.desktop-mode-',dir=settings)
    try:
        with os.fdopen(descriptor,'w') as stream: json.dump({'mode':mode},stream)
        os.replace(name,settings/'desktop-mode.json')
    finally:
        if os.path.exists(name): os.unlink(name)


def save_login_selection(mode,home=None):
    """Save only this signed-in user's native GDM preference; no root helper."""
    if mode not in NATIVE_SESSIONS:raise ValueError('Unknown JR desktop mode')
    if not WAYLAND_ENTRY.is_file():
        # Older images and development previews retain the existing chooser.
        remember(mode,home)
        return
    if os.name!='posix' or os.getuid()==0:
        raise RuntimeError('Select the desktop as the signed-in JR user')
    session,kind=NATIVE_SESSIONS[mode]
    base=['/usr/bin/gdbus','call','--system','--dest','org.freedesktop.Accounts',
          '--object-path',f'/org/freedesktop/Accounts/User{os.getuid()}','--method']
    def invoke(method,*values):
        result=subprocess.run([*base,method,*values],capture_output=True,text=True,timeout=30)
        if result.returncode:raise RuntimeError('Unable to save login desktop: '+result.stderr.strip())
        return result.stdout.strip()
    for method,value in [('SetXSession',session),('SetSession',session),('SetSessionType',kind)]:
        invoke('org.freedesktop.Accounts.User.'+method,value)
    for key,value in [('Session',session),('XSession',session),('SessionType',kind)]:
        if invoke('org.freedesktop.DBus.Properties.Get','org.freedesktop.Accounts.User',key)!="(<'"+value+"'>,)":
            raise RuntimeError('Login desktop preference did not persist; remain signed in and retry')
    remember(mode,home,session=session)


def choose(first=False):
    root=tk.Tk(); root.title('JR desktop mode'); root.configure(bg='#101923')
    root.geometry('610x390')
    result=[]
    tk.Label(root,text='Choose your JR desktop',bg='#101923',fg='#61ddca',font=('DejaVu Sans',22,'bold')).pack(pady=24)
    memory=0
    try:
        memory=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemTotal:')))//1024
    except (OSError,StopIteration): pass
    tk.Label(root,text=f'RAM detected: {memory} MiB\nLite is recommended on low-memory devices.\n'
             'Both modes share your files and applications.\nSave your work before logging out to switch modes.',
             bg='#101923',fg='#e6f2f4',justify='left').pack(pady=12)
    def select(mode):
        from tkinter import messagebox
        try:save_login_selection(mode)
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:
            messagebox.showerror('Desktop selection',str(error),parent=root)
            return
        result.append(mode); root.destroy()
    previous=selected()
    root.bind('<Return>',lambda event:select(previous or 'lite'))
    for mode,text in [('lite','JR Lite — optimized Openbox'),('gnome','JR Desktop — GNOME / Yaru')]:
        if mode==previous:text+=' (remembered)'
        tk.Button(root,text=text,command=lambda m=mode:select(m),bg='#1c2b38',fg='#61ddca',padx=20,pady=10).pack(pady=8)
    root.mainloop()
    return result[0] if result else None


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--launch',action='store_true')
    parser.add_argument('--mode',choices=SESSIONS)
    args=parser.parse_args()
    mode=args.mode
    if args.launch:
        mode=mode or choose(first=selected() is None)
        if not mode:return
        # A display manager must start Wayland before Mutter is launched.
        # An already-running X11 chooser cannot convert itself into Wayland.
        if not args.mode and mode=='gnome' and WAYLAND_ENTRY.is_file() and os.environ.get('XDG_SESSION_TYPE')!='wayland':
            from tkinter import messagebox
            prompt=tk.Tk();prompt.withdraw()
            messagebox.showinfo('JR Desktop selected',
                'GNOME Wayland is selected. Sign in again to start it. No reboot is needed.',parent=prompt)
            prompt.destroy()
            return
        remember(mode,session=NATIVE_SESSIONS[mode][0] if WAYLAND_ENTRY.is_file() else 'jr-os-lite')
        runtime=os.environ.get('XDG_RUNTIME_DIR')
        if runtime:
            import tempfile
            descriptor,name=tempfile.mkstemp(prefix='.jr-start-',dir=runtime)
            with os.fdopen(descriptor,'w') as stream:
                json.dump({'mode':mode,'monotonic':time.monotonic()},stream)
            os.replace(name,Path(runtime)/'jr-desktop-start.json')
        executable='/usr/bin/jr-lite-session' if mode=='lite' else '/usr/bin/jr-gnome-session'
        os.execv(executable,[executable])
    else:
        mode=choose()
        if mode:
            # Choosing never kills a session or discards applications. Logout is
            # an explicit standard desktop action after saving work.
            print('Saved next desktop mode:',mode)
            from tkinter import messagebox
            prompt=tk.Tk(); prompt.withdraw()
            if messagebox.askyesno('Switch desktop','Saved. Save your work before proceeding. Log out now?',parent=prompt):
                if 'GNOME' in os.environ.get('XDG_CURRENT_DESKTOP',''):
                    subprocess.run(['gnome-session-quit','--logout'],check=True)
                else: subprocess.run(['openbox','--exit'],check=True)
            prompt.destroy()


if __name__=='__main__':main()

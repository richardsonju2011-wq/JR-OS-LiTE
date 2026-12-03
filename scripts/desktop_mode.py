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
    return next((mode for mode,session in SESSIONS.items() if session==value),None)


def remember(mode,home=None):
    if mode not in SESSIONS: raise ValueError('Unknown JR desktop mode')
    home=home or Path.home()
    path=home/'.dmrc'
    if path.is_symlink(): raise ValueError('Refusing symbolic-link login preferences')
    parser=configparser.ConfigParser()
    parser.read(path)
    if not parser.has_section('Desktop'): parser.add_section('Desktop')
    # The display manager always starts JR's chooser. The mode itself belongs
    # in our independent preference file, not a disposable CI session ID.
    parser.set('Desktop','Session','jr-os-lite')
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
        remember(mode); result.append(mode); root.destroy()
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
        remember(mode)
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

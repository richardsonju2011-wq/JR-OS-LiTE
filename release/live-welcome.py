"""Real live-session chooser; disk operations stay in authenticated Calamares."""
import subprocess,tkinter as tk
from pathlib import Path
from tkinter import ttk

def main():
    if not Path('/usr/share/jr-installer/live-mode').is_file():raise RuntimeError('Not a native installer live image')
    root=tk.Tk();root.title('Try or install JR OS Lite');root.geometry('640x340')
    root.configure(bg='#101923');root.resizable(False,False)
    tk.Label(root,text='JR OS Lite',font=('DejaVu Sans',30,'bold'),fg='#61ddca',bg='#101923').pack(pady=(25,10))
    tk.Label(root,text='Try your desktop, then install when you are ready.',fg='#e6f2f4',bg='#101923').pack(pady=8)
    tk.Label(root,text='Installation can erase the selected disk.\nReview the destination and explicitly confirm inside the installer.\nAdministrator authentication is required.',fg='#e6f2f4',bg='#101923',justify='center').pack(pady=14)
    status=tk.StringVar();task=None
    def poll():
        nonlocal task
        if task is not None and task.poll() is None:root.after(500,poll);return
        status.set('Installer closed.' if task.returncode==0 else 'Installer was not authorized or could not start.')
        install.state(['!disabled']);task=None
    def start():
        nonlocal task
        install.state(['disabled']);status.set('Complete native administrator authentication to open the installer.')
        try:task=subprocess.Popen(['/usr/bin/pkexec','/usr/bin/calamares'])
        except OSError as error:status.set(str(error));install.state(['!disabled']);return
        root.after(500,poll)
    buttons=ttk.Frame(root);buttons.pack(pady=10)
    ttk.Button(buttons,text='Try JR OS Lite',command=root.destroy).pack(side='left',padx=10)
    install=ttk.Button(buttons,text='Install JR OS Lite',command=start);install.pack(side='left',padx=10)
    tk.Label(root,textvariable=status,fg='#e6f2f4',bg='#101923',wraplength=600).pack(pady=8)
    root.mainloop()
if __name__=='__main__':main()

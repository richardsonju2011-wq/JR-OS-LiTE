"""User-requested signed Debian catalog refresh through native PackageKit."""
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import re
import subprocess
from threading import Thread
import tkinter as tk
from tkinter import ttk


def catalog_metadata_present(directory=Path('/var/lib/apt/lists')):
    # Cheap launch-path hint only, not package/integrity qualification. Actual
    # candidate validation runs in the refresh worker after PackageKit finishes.
    return any(path.is_file() and path.stat().st_size>0 for path in directory.glob('*_Packages*')
               if path.name.endswith(('_Packages','_Packages.lz4','_Packages.gz','_Packages.xz')))


def catalog_available():
    result=subprocess.run(['apt-cache','policy','gnome-calculator'],capture_output=True,
        text=True,timeout=60,env=dict(os.environ,LC_ALL='C'))
    return (result.returncode==0 and 'Candidate: (none)' not in result.stdout
            and re.search(r'^\s+\d+\s+(?:https?://|file:)',result.stdout,re.M) is not None)


class RepositoryRefresh:
    def __init__(self,root):
        self.root=root;self.messages=SimpleQueue();self.running=False
        self.allow_cancel=False;self.cancellable=None;self.success=False;self.outcome=None
        root.title('Refresh JR application catalog');root.geometry('650x300')
        root.configure(bg='#101923');style=ttk.Style(root);style.theme_use('clam')
        style.configure('.',background='#101923',foreground='#e6f2f4')
        style.configure('TButton',background='#1c2b38',foreground='#61ddca',padding=8)
        frame=ttk.Frame(root,padding=24);frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Prepare applications and updates',font=('DejaVu Sans',18,'bold')).pack(anchor='w',pady=10)
        ttk.Label(frame,text='Download current metadata from your configured Debian repositories.\n'
            'No applications or updates are installed by this refresh.\n'
            'Complete any normal system authorization dialog.',wraplength=590).pack(anchor='w',pady=8)
        self.status=tk.StringVar(value='Preparing PackageKit…')
        ttk.Label(frame,textvariable=self.status,wraplength=590).pack(fill='x',pady=8)
        self.progress=ttk.Progressbar(frame,mode='indeterminate');self.progress.pack(fill='x',pady=8)
        buttons=ttk.Frame(frame);buttons.pack(fill='x')
        self.retry=ttk.Button(buttons,text='Retry',command=self.start);self.retry.pack(side='left')
        self.cancel=ttk.Button(buttons,text='Cancel',command=self.close);self.cancel.pack(side='right')
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.bind('<Return>',lambda event:self.start() if not self.running else None)
        root.after(50,self.start)

    def start(self):
        if self.running:return
        self.running=True;self.allow_cancel=False;self.cancellable=None;self.outcome=None
        self.retry.state(['disabled']);self.cancel.state(['disabled'])
        self.cancel.configure(text='Cancel')
        self.status.set('Refreshing trusted repository metadata…')
        self.progress.configure(mode='indeterminate');self.progress.start(30)
        def worker():
            try:
                import gi
                gi.require_version('PackageKitGlib','1.0')
                from gi.repository import PackageKitGlib as Pk, Gio, GLib
                cancellable=Gio.Cancellable();self.messages.put(('cancellable',cancellable))
                client=Pk.Client();client.set_interactive(True);client.set_background(False)
                def progress(value,kind,*unused):
                    self.messages.put(('progress',(value.get_percentage(),value.get_allow_cancel())))
                result=client.refresh_cache(True,cancellable,progress,None)
                error=result.get_error_code()
                if (result.get_exit_code()==Pk.ExitEnum.CANCELLED or
                        (error is not None and error.get_code()==Pk.ErrorEnum.TRANSACTION_CANCELLED)):
                    self.messages.put(('cancelled',None));return
                if error is not None:raise RuntimeError(error.get_details())
                if result.get_exit_code()!=Pk.ExitEnum.SUCCESS:
                    raise RuntimeError('PackageKit did not complete the refresh')
                if not catalog_available():
                    raise RuntimeError('Repository refresh finished, but no Debian application candidate is available. Check the connection and repository configuration, then retry.')
                self.messages.put(('success',None))
            except Exception as error:
                # A request is not proof of cancellation. Only acknowledge the
                # backend's cancellation result or its native cancelled error.
                if ('GLib' in locals() and isinstance(error,GLib.Error) and
                        error.matches(Gio.io_error_quark(),Gio.IOErrorEnum.CANCELLED)):
                    self.messages.put(('cancelled',None));return
                self.messages.put(('error',str(error)))
        Thread(target=worker,name='jr-catalog-refresh').start()
        self.root.after(80,self.poll)

    def poll(self):
        try:
            while True:
                kind,value=self.messages.get_nowait()
                if kind=='cancellable':self.cancellable=value
                elif kind=='progress':
                    percentage,self.allow_cancel=value
                    self.cancel.state(['!disabled' if self.allow_cancel else 'disabled'])
                    if 0<=percentage<=100:
                        self.progress.stop();self.progress.configure(mode='determinate',value=percentage)
                        self.status.set(f'Refreshing repository metadata: {percentage}%')
                elif kind=='success':
                    self.running=False;self.success=True;self.outcome='success';self.progress.stop();self.root.destroy();return
                elif kind in ('error','cancelled'):
                    self.running=False;self.allow_cancel=False;self.progress.stop()
                    self.outcome=kind
                    self.status.set('Refresh cancelled safely. Retry when ready.' if kind=='cancelled' else 'Refresh incomplete: '+value)
                    self.retry.state(['!disabled']);self.cancel.state(['!disabled'])
                    self.cancel.configure(text='Close')
                    print('JR_CATALOG_REFRESH_RESULT',kind,value,flush=True)
                    return
        except Empty:self.root.after(100,self.poll)

    def close(self):
        if self.running:
            if self.allow_cancel and self.cancellable is not None:
                self.cancellable.cancel();self.cancel.state(['disabled'])
                self.status.set('Cancellation requested. Waiting for PackageKit to stop safely…')
            else:self.status.set('PackageKit cannot safely cancel at this stage. Wait for it to finish.')
            return
        self.root.destroy()


def refresh_catalog():
    root=tk.Tk();dialog=RepositoryRefresh(root);root.mainloop();return dialog.success

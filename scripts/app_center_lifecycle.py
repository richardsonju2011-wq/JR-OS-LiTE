"""On-demand X11 store lifetime; never terminate PackageKit transactions."""
import os
from pathlib import Path
import re
import selectors
import shutil
import subprocess
import time


def store_windows():
    result=subprocess.run(['xprop','-root','-notype','_NET_CLIENT_LIST'],
                          capture_output=True,text=True,timeout=2,check=True)
    windows=[]
    for identity in re.findall(r'0x[0-9a-fA-F]+',result.stdout)[:128]:
        entry=subprocess.run(['xprop','-id',identity,'-notype','WM_CLASS'],
                             capture_output=True,text=True,timeout=.5)
        if any(name in entry.stdout.lower() for name in ('gnome-software','org.gnome.software')):
            windows.append(identity)
    return windows


def packagekit_idle():
    result=subprocess.run(['gdbus','call','--system','--dest','org.freedesktop.PackageKit',
        '--object-path','/org/freedesktop/PackageKit','--method',
        'org.freedesktop.PackageKit.GetTransactionList'],capture_output=True,text=True,timeout=8,check=True)
    # GVariant object paths always begin /. A parse failure is never idle.
    value=result.stdout.strip()
    if not re.fullmatch(r'\(\s*(?:@ao\s*)?\[.*\],?\s*\)',value,re.S):
        raise RuntimeError('Cannot verify PackageKit transaction state')
    return re.fullmatch(r'\(\s*(?:@ao\s*)?\[\s*\],?\s*\)',value) is not None


def supervise(arguments):
    if not os.environ.get('DISPLAY') or not shutil.which('xprop'):
        # Existing JR sessions are X11. Preserve upstream operation elsewhere;
        # Wayland automatic cleanup is explicitly not qualified.
        os.execv(arguments[0],arguments)
    import fcntl
    runtime=Path(os.environ['XDG_RUNTIME_DIR'])
    descriptor=os.open(runtime/'jr-app-center.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        try:fcntl.flock(descriptor,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            return subprocess.run(arguments,check=True).returncode
        # First xprop output is the current client list; subsequent lines are
        # event-driven. Minimized windows remain clients and must not quit.
        observer=subprocess.Popen(['xprop','-spy','-root','-notype','_NET_CLIENT_LIST'],
                                  stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
        selector=selectors.DefaultSelector()
        selector.register(observer.stdout,selectors.EVENT_READ)
        process=subprocess.Popen(arguments)
        seen=False;closed=None;started=time.monotonic();idle_observations=0
        try:
            while True:
                event=selector.select(timeout=1 if closed is not None else 2)
                if observer.poll() is not None:
                    raise RuntimeError('App Center window observer stopped; use native Quit')
                # Reconcile the current client list even when X11 events are missed.
                # Keep the existing transaction-idle and native quit guards.
                for unused,mask in event:
                    line=observer.stdout.readline()
                    if not line:raise RuntimeError('App Center window observer disconnected')
                windows=store_windows()
                if windows:
                    seen=True;closed=None;idle_observations=0
                elif seen and closed is None:closed=time.monotonic()
                if not seen:
                    if process.poll() not in (None,0):
                        raise RuntimeError('GNOME Software exited before opening its window')
                    if time.monotonic()-started>90:
                        raise RuntimeError('App Center window did not appear; use native Quit')
                if closed is not None and time.monotonic()-closed>=2:
                    # Do not interrupt an install/removal just because its UI
                    # was closed. Observe two empty daemon lists, not a PID guess.
                    if packagekit_idle():idle_observations+=1
                    else:idle_observations=0
                    if idle_observations>=2:
                        subprocess.run(['/usr/bin/gnome-software','--quit'],check=True,timeout=15)
                        if process.poll() is None:process.wait(timeout=20)
                        return 0
        finally:
            selector.close();observer.terminate()
            try:observer.wait(timeout=5)
            except subprocess.TimeoutExpired:observer.kill();observer.wait()
            # Never kill the store or package daemon on observer failure.
    finally:os.close(descriptor)

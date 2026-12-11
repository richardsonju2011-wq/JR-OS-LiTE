"""On-demand X11 store lifetime; never terminate PackageKit transactions."""
import os
from pathlib import Path
import re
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
        # Poll the authoritative client list without a blocking event pipe.
        # Minimized windows remain clients and must not quit.
        process=subprocess.Popen(arguments)
        return watch_store(process)
    finally:os.close(descriptor)


def watch_store(process):
    seen=False;closed=None;started=time.monotonic();idle_observations=0
    quit_process=None
    while True:
        time.sleep(1 if closed is not None else 2)
        if quit_process is not None:
            # Native Quit can complete its D-Bus request before its original
            # process drains outstanding callbacks. Reap both without a blocking
            # wait deadline or further PackageKit activation during shutdown.
            request_status=quit_process.poll()
            owner_status=process.poll()
            if request_status not in (None,0):
                raise RuntimeError('GNOME Software rejected native Quit')
            if request_status==0 and owner_status is not None:
                if owner_status!=0:raise RuntimeError('GNOME Software failed during shutdown')
                print('JR_APP_CENTER_NATIVE_QUIT_REAPED',flush=True)
                return 0
            continue
        try:
            windows=store_windows()
        except subprocess.TimeoutExpired:
            # A bounded read probe can miss its CPU slot during application
            # startup. Unknown is neither a closed window nor a fatal store
            # error. Invalidate accumulated idle observations, then resample.
            closed=None;idle_observations=0
            if not seen and time.monotonic()-started>90:
                raise RuntimeError('App Center window state remained unavailable during startup')
            continue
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
                print('JR_APP_CENTER_NATIVE_QUIT_REQUESTED_AFTER_TWO_IDLE_OBSERVATIONS',flush=True)
                quit_process=subprocess.Popen(['/usr/bin/gnome-software','--quit'])

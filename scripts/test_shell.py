"""Actual X11 shell interaction, captures and bounded Linux resource samples."""
import json
import os
from pathlib import Path
import subprocess
import time
import tkinter as tk
from unittest.mock import patch
from shell import Shell, applications

out=Path('/out')
root=tk.Tk()
wm=subprocess.Popen(['openbox'])
try:
    with patch('subprocess.Popen', wraps=subprocess.Popen) as spawn:
        shell=Shell(root)
        root.update()
        assert all(call.args[0][0] in ('wmctrl','amixer') for call in spawn.call_args_list), 'Shell autostarted an application'
    def settle(seconds=.8):
        until=time.monotonic()+seconds
        while time.monotonic()<until: root.update(); time.sleep(.03)
    def capture(name):
        settle()
        subprocess.run(['scrot',str(out/(name+'.png'))],check=True)
    capture('desktop')
    assert shell.notification_server is not None, shell.notes
    sender=subprocess.Popen(['python3','-c',
        "import dbus; s=dbus.SessionBus().get_object('org.freedesktop.Notifications','/org/freedesktop/Notifications'); "
        "dbus.Interface(s,'org.freedesktop.Notifications').Notify('Qualification',0,'','Actual D-Bus message','Notification delivery passed',[],{},-1)"])
    for unused in range(30):
        settle(.1)
        if sender.poll() is not None: break
    assert sender.wait(timeout=3)==0
    assert any('Notification delivery passed' in note for note in shell.notes)
    shell.notifications(); capture('notifications')
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    assert applications(), 'No installed desktop applications discovered'
    shell.launcher(); capture('launcher')
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    shell.settings(); capture('settings')
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    shell.controls('Android'); capture('android-controls')
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    ui=shell.controls('Home'); capture('try-install')
    ui.install(); settle(2); capture('installer')
    assert ui.installer is not None and ui.installer.poll() is None
    ui.installer.terminate(); ui.installer.wait(timeout=5)
    shell.spawn(['xterm','-title','JR terminal qualification'])
    settle(2)
    windows=subprocess.check_output(['wmctrl','-l'],text=True)
    assert 'JR terminal qualification' in windows
    capture('terminal')
    before=os.times(); start=time.monotonic(); rss=[]
    for unused in range(31):
        settle(.2)
        status=Path('/proc/self/status').read_text()
        rss.append(int(next(l.split()[1] for l in status.splitlines() if l.startswith('VmRSS:'))))
    after=os.times(); elapsed=time.monotonic()-start
    report={'native_x11':True,'screen':[root.winfo_screenwidth(),root.winfo_screenheight()],
            'desktop_rss_kib_max':max(rss),'desktop_below_100_mib':max(rss)<102400,
            'cpu_one_core_percent':100*((after.user+after.system)-(before.user+before.system))/elapsed,
            'sample_seconds':elapsed,'scope':'JR Python/Tk shell plus opened JR panels; excludes Openbox and launched terminal',
            'android_started':False,'physical_hardware_tested':False,'window_manager':'Openbox',
            'external_notifications_integrated':True}
    (out/'desktop-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    assert report['desktop_below_100_mib'],report
finally:
    for process in getattr(locals().get('shell'), 'children', []):
        if process.poll() is None: process.terminate(); process.wait(timeout=5)
    root.destroy(); wm.terminate(); wm.wait(timeout=5)

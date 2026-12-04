"""Actual X11 shell interaction, captures and bounded Linux resource samples."""
import json
import os
from pathlib import Path
import subprocess
import time
import tkinter as tk
from unittest.mock import patch
from shell import Shell, applications, window_entries

out=Path('/out')
root=tk.Tk()
wm=subprocess.Popen(['openbox'])
try:
    with patch('subprocess.Popen', wraps=subprocess.Popen) as spawn:
        shell=Shell(root)
        root.update()
        assert all(call.args[0][0] in ('xprop','amixer') for call in spawn.call_args_list), 'Shell autostarted an application'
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
    launcher=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel) and w.title()=='Applications')
    entry=next(w for w in launcher.winfo_children() if isinstance(w,tk.Entry))
    listing=next(w for w in launcher.winfo_children() if isinstance(w,tk.Listbox))
    entry.insert(0,'XTerm'); settle(.2)
    assert listing.size()>0 and all('xterm' in row.lower() for row in listing.get(0,'end'))
    listing.selection_set(0)
    next(w for w in launcher.winfo_children() if isinstance(w,tk.Button) and w.cget('text')=='Open selected').invoke()
    settle(1)
    assert not launcher.winfo_exists()
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    shell.settings(); capture('settings')
    with patch('shell.colorchooser.askcolor',return_value=((16,25,35),'#101923')): shell.appearance()
    assert json.loads(shell.config.read_text())['color']=='#101923'
    wallpaper=tk.PhotoImage(width=2,height=2); wallpaper.put('#61ddca',to=(0,0,2,2))
    wallpaper.write('/tmp/jr-wallpaper.png',format='png')
    shell.load_wallpaper('/tmp/jr-wallpaper.png'); shell.save('/tmp/jr-wallpaper.png'); shell.paint()
    assert json.loads(shell.config.read_text())['wallpaper']=='/tmp/jr-wallpaper.png'
    shell.wallpaper=None; shell.save(); shell.paint()
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    shell.controls('Android'); capture('android-controls')
    for window in list(root.winfo_children()):
        if isinstance(window,tk.Toplevel) and window is not shell.dock: window.destroy()
    welcome=shell.welcome(); capture('try-install')
    rows=subprocess.check_output(['wmctrl','-l'],text=True).splitlines()
    identity=next(row.split()[0] for row in rows if row.endswith('Welcome to JR OS Lite'))
    subprocess.run(['wmctrl','-ic',identity],check=True)
    settle(1)
    assert not welcome.winfo_exists(), 'Normal window-manager close left Try/Install open'
    assert root.winfo_exists(), 'Normal popup close terminated the desktop'
    shell.tick();settle(.2)
    capture('desktop-after-try-install-close')
    ui=shell.install(); settle(2); capture('installer')
    assert ui.installer is not None and ui.installer.poll() is None
    ui.installer.terminate(); ui.installer.wait(timeout=5)
    shell.spawn(['xterm','-title','JR terminal qualification'])
    shell.spawn(['pcmanfm','/tmp/home'])
    settle(2)
    windows=subprocess.check_output(['wmctrl','-l'],text=True)
    assert 'JR terminal qualification' in windows
    assert 'home' in windows.lower(), windows
    terminal = next(identity for identity,title in window_entries() if title=='JR terminal qualification')
    # GDM/X11 clients need not publish WM_CLIENT_MACHINE. The taskbar must still
    # enumerate such a real window, without relying on wmctrl's hostname parser.
    subprocess.run(['xprop','-id',terminal,'-remove','WM_CLIENT_MACHINE'],check=True)
    assert (terminal,'JR terminal qualification') in window_entries()
    shell.tick(); settle(.3)
    assert (terminal,'JR terminal qualification') in shell.windows
    capture('terminal')
    before=os.times(); start=time.monotonic(); rss=[]; wm_rss=[]
    for unused in range(31):
        settle(.2)
        status=Path('/proc/self/status').read_text()
        rss.append(int(next(l.split()[1] for l in status.splitlines() if l.startswith('VmRSS:'))))
        wm_status=Path(f'/proc/{wm.pid}/status').read_text()
        wm_rss.append(int(next(l.split()[1] for l in wm_status.splitlines() if l.startswith('VmRSS:'))))
    after=os.times(); elapsed=time.monotonic()-start
    report={'native_x11':True,'screen':[root.winfo_screenwidth(),root.winfo_screenheight()],
            'desktop_rss_kib_max':max(rss),'desktop_below_100_mib':max(rss)<102400,
            'shell_plus_openbox_rss_kib_max':max(a+b for a,b in zip(rss,wm_rss)),
            'cpu_one_core_percent':100*((after.user+after.system)-(before.user+before.system))/elapsed,
            'sample_seconds':elapsed,'scope':'JR Python/Tk shell plus opened JR panels; excludes Openbox and launched terminal',
            'android_started':False,'physical_hardware_tested':False,'window_manager':'Openbox',
            'external_notifications_integrated':True}
    (out/'desktop-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    assert report['desktop_below_100_mib'],report
    assert report['shell_plus_openbox_rss_kib_max']<102400,report
finally:
    for process in getattr(locals().get('shell'), 'children', []):
        if process.poll() is None: process.terminate(); process.wait(timeout=5)
    root.destroy(); wm.terminate(); wm.wait(timeout=5)

"""JR's software-rendered X11 desktop. Openbox retains window ownership."""
import configparser
import ast
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import time
import tkinter as tk
import re
import struct
import zlib
from queue import Empty, SimpleQueue
from threading import Thread
from tkinter import colorchooser, filedialog, ttk
from build_metadata import label

BG, PANEL, FG, ACCENT = '#101923', '#1c2b38', '#e6f2f4', '#61ddca'
WALLPAPER_FILE_LIMIT = 16 * 1024**2
WALLPAPER_PIXEL_LIMIT = 16 * 1024**2


def validate_wallpaper(path):
    """Bound compressed and decoded PNG size before Tk allocates image memory."""
    if not isinstance(path, (str, Path)):
        raise TypeError('Wallpaper must be a file path')
    with Path(path).open('rb') as stream:
        info = os.fstat(stream.fileno())
        if info.st_size > WALLPAPER_FILE_LIMIT:
            raise ValueError('Wallpaper exceeds 16 MiB')
        payload = stream.read(WALLPAPER_FILE_LIMIT+1)
    if len(payload) > WALLPAPER_FILE_LIMIT:
        raise ValueError('Wallpaper exceeds 16 MiB')
    header = payload[:33]
    if (len(header) != 33 or header[:8] != b'\x89PNG\r\n\x1a\n'
            or header[8:16] != b'\x00\x00\x00\rIHDR'):
        raise ValueError('Wallpaper must have a complete PNG IHDR header')
    if zlib.crc32(header[12:29]) & 0xffffffff != struct.unpack('>I', header[29:33])[0]:
        raise ValueError('Invalid PNG IHDR checksum')
    width, height, depth, color, compression, filtering, interlace = struct.unpack('>IIBBBBB', header[16:29])
    depths = {0:(1,2,4,8,16),2:(8,16),3:(1,2,4,8),4:(8,16),6:(8,16)}
    if (not width or not height or width*height > WALLPAPER_PIXEL_LIMIT
            or width > 0x7fffffff or height > 0x7fffffff):
        raise ValueError('Wallpaper dimensions exceed the 16 megapixel budget or are zero')
    if depth not in depths.get(color, ()) or compression or filtering or interlace not in (0,1):
        raise ValueError('Invalid PNG IHDR format')
    return payload


def load_appearance(shell):
    try:
        data = json.loads(shell.config.read_text())
    except (TypeError, ValueError, OSError):
        return
    if not isinstance(data, dict):
        return
    color = data.get('color')
    if isinstance(color, str):
        try:
            shell.root.winfo_rgb(color)
        except (TypeError, ValueError, OSError, tk.TclError):
            pass
        else:
            shell.color = color
    wallpaper = data.get('wallpaper')
    if isinstance(wallpaper, str) and wallpaper:
        try:
            shell.load_wallpaper(wallpaper)
        except (TypeError, ValueError, OSError, tk.TclError):
            pass


def window_entries():
    """Read EWMH titles without assuming every X client publishes a hostname."""
    deadline=time.monotonic()+2
    properties = subprocess.run(['xprop', '-root', '-notype', '_NET_CLIENT_LIST'],
                                capture_output=True, text=True, timeout=.5)
    result = []
    for identity in re.findall(r'0x[0-9a-fA-F]+', properties.stdout)[:32]:
        if time.monotonic()>=deadline or len(result)>=5:break
        names = subprocess.run(['xprop', '-id', identity, '-notype', '_NET_WM_NAME', 'WM_NAME'],
                               capture_output=True, text=True, timeout=min(.4,max(.01,deadline-time.monotonic())))
        for line in names.stdout.splitlines():
            if ' = ' not in line:
                continue
            try:
                title = ast.literal_eval(line.split(' = ', 1)[1])
            except (SyntaxError, ValueError):
                continue
            if isinstance(title, str):
                if title not in ('JR OS Lite Desktop', 'JR Taskbar'):
                    result.append((identity, title))
                break
    return result[:5]


def collect_status():
    """Bounded OS probes only; the worker must never read or write a Tk object."""
    battery='Bat: n/a'
    for path in Path('/sys/class/power_supply').glob('*/capacity'):
        try:
            if (path.parent/'type').read_text().strip()!='Battery':continue
            battery='Bat: '+path.read_text().strip()+'%';break
        except OSError:pass
    network='Net: n/a'
    for path in Path('/sys/class/net').glob('*/operstate'):
        try:
            if path.parent.name!='lo' and path.read_text().strip()=='up':
                network=('Wi-Fi link: ' if (path.parent/'wireless').exists() else 'Link up: ')+path.parent.name
                break
        except OSError:pass
    volume='Vol: n/a'
    if shutil.which('amixer'):
        try:
            result=subprocess.run(['amixer','get','Master'],capture_output=True,text=True,timeout=.3)
            match=re.search(r'\[([0-9]+%)\]',result.stdout)
            if match:volume='Volume '+match[1]
        except (OSError,subprocess.SubprocessError):pass
    windows=None
    if shutil.which('xprop'):
        try:windows=window_entries()
        except (OSError,subprocess.SubprocessError):pass
    return network,battery,volume,windows


def applications(directories=None):
    result = {}
    for folder in directories or [Path('/usr/share/applications'), Path.home()/'.local/share/applications']:
        for path in sorted(folder.glob('*.desktop')):
            parser = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                parser.read(path, encoding='utf-8')
                entry = parser['Desktop Entry']
                if entry.get('Type') != 'Application' or entry.get('Hidden') == 'true' or entry.get('NoDisplay') == 'true': continue
                args = [x for x in shlex.split(entry['Exec']) if not x.startswith('%')]
                if args and not entry.get('Terminal') == 'true': result[path.name] = (entry['Name'], args)
            except (OSError, ValueError, KeyError, configparser.Error): continue
    return sorted(result.values(), key=lambda row: row[0].lower())


class Shell:
    def __init__(self, root, profile=None, runtime_dir=None):
        self.root, self.profile, self.runtime_dir = root, profile, runtime_dir
        self.children, self.windows, self.notes = [], [], []
        self._status_pending=False
        self._status_messages=SimpleQueue()
        self.config = Path.home()/'.config/jr-os-lite/appearance.json'
        self.wallpaper = None
        self.color = BG
        load_appearance(self)
        root.title('JR OS Lite Desktop')
        root.geometry(f'{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0')
        try: root.attributes('-type', 'desktop')
        except tk.TclError: pass
        self.canvas = tk.Canvas(root, bg=self.color, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.canvas.bind('<Configure>', self.paint)
        self.canvas.bind('<Button-3>', lambda e: self.settings())
        self.dock = tk.Toplevel(root)
        self.dock.title('JR Taskbar')
        self.dock.configure(bg=PANEL)
        self.dock.geometry(f'{root.winfo_screenwidth()}x52+0+{root.winfo_screenheight()-52}')
        try: self.dock.attributes('-type', 'dock')
        except tk.TclError: pass
        for text, action in [('JR',self.launcher),('Files',lambda:self.spawn(['pcmanfm'])),
                             ('Terminal',lambda:self.spawn(['xterm','-bg',BG,'-fg',FG,'-fa','DejaVu Sans Mono'])),('Android',lambda:self.controls('Android')),
                             ('Try / Install',self.welcome),('Settings',self.settings)]:
            self.button(self.dock,text,action).pack(side='left',padx=4,pady=8)
        self.window_box = tk.Frame(self.dock,bg=PANEL); self.window_box.pack(side='left',fill='x',expand=True)
        self.indicators = tk.StringVar()
        self.indicators.set('Checking session status…')
        self.button(self.dock,'Notifications',self.notifications).pack(side='right',padx=6)
        self.button(self.dock,'Quick settings',self.settings).pack(side='right',padx=6)
        tk.Label(self.dock,textvariable=self.indicators,bg=PANEL,fg=FG).pack(side='right',padx=8)
        self.tick()
        self.notification_server = None
        try:
            import dbus
            import dbus.service
            from dbus.mainloop.glib import DBusGMainLoop
            import ctypes
            glib = ctypes.CDLL('libglib-2.0.so.0')
            glib.g_main_context_default.argtypes = []
            glib.g_main_context_default.restype = ctypes.c_void_p
            glib.g_main_context_pending.argtypes = [ctypes.c_void_p]
            glib.g_main_context_pending.restype = ctypes.c_int
            glib.g_main_context_iteration.argtypes = [ctypes.c_void_p, ctypes.c_int]
            glib.g_main_context_iteration.restype = ctypes.c_int
            DBusGMainLoop(set_as_default=True)
            owner = self
            class Notifications(dbus.service.Object):
                def __init__(self):
                    self.name = dbus.service.BusName('org.freedesktop.Notifications', bus=dbus.SessionBus(), do_not_queue=True)
                    super().__init__(self.name, '/org/freedesktop/Notifications')
                    self.serial = 0
                @dbus.service.method('org.freedesktop.Notifications', in_signature='', out_signature='as')
                def GetCapabilities(self): return ['body']
                @dbus.service.method('org.freedesktop.Notifications', in_signature='', out_signature='ssss')
                def GetServerInformation(self): return ('JR notifications','JR OS Lite','019','1.2')
                @dbus.service.method('org.freedesktop.Notifications', in_signature='susssasa{sv}i', out_signature='u')
                def Notify(self, app, replaces, icon, summary, body, actions, hints, timeout):
                    self.serial = self.serial % 4294967294 + 1
                    owner.notify((str(app)+': '+str(summary)+' — '+str(body))[:4096])
                    return self.serial
                @dbus.service.method('org.freedesktop.Notifications', in_signature='u', out_signature='')
                def CloseNotification(self, identity): self.NotificationClosed(identity, 3)
                @dbus.service.signal('org.freedesktop.Notifications', signature='uu')
                def NotificationClosed(self, identity, reason): pass
            self.notification_server = Notifications()
            # Borrow the global default context; GLib owns it. The dispatch
            # closure retains the library handle for the context's lifetime.
            context=glib.g_main_context_default()
            if not context: raise RuntimeError('GLib default context unavailable')
            def dispatch():
                for unused in range(32):
                    if not glib.g_main_context_pending(context): break
                    glib.g_main_context_iteration(context,0)
                self.root.after(250,dispatch)
            dispatch()
        except Exception as error:
            self.notify('Session notification service unavailable: '+str(error)[:150])

    def button(self,parent,text,action):
        return tk.Button(parent,text=text,command=action,bg=PANEL,fg=FG,activebackground='#325360',
                         activeforeground=ACCENT,relief='flat',padx=8,pady=5)

    def paint(self,event=None):
        self.canvas.delete('all')
        self.canvas.configure(bg=self.color)
        if self.wallpaper: self.canvas.create_image(0,0,image=self.wallpaper,anchor='nw')
        self.canvas.create_text(48,70,text='JR',anchor='nw',fill=ACCENT,font=('DejaVu Sans',56,'bold'))
        self.canvas.create_text(53,154,text='OS LITE',anchor='nw',fill=FG,font=('DejaVu Sans',18))
        self.canvas.create_text(53,201,text=label(),anchor='nw',fill='#91a9b7',font=('DejaVu Sans',10))
        self.canvas.create_text(53,235,text='A lighter place to work.',anchor='nw',fill=FG,font=('DejaVu Sans',14))

    def panel(self,title):
        window=tk.Toplevel(self.root); window.title(title); window.configure(bg=BG)
        window.geometry('620x460+100+90')
        tk.Label(window,text=title,bg=BG,fg=ACCENT,font=('DejaVu Sans',22,'bold')).pack(anchor='w',padx=22,pady=18)
        return window

    def notify(self,text):
        self.notes.append(time.strftime('%H:%M')+'  '+text)
        self.notes=self.notes[-50:]

    def spawn(self,args):
        if not shutil.which(args[0]):
            self.notify(args[0]+' is unavailable in this session'); self.notifications(); return
        try: self.children.append(subprocess.Popen(args,stdin=subprocess.DEVNULL))
        except OSError as error: self.notify(str(error)); self.notifications()

    def controls(self,page):
        import desktop
        window=tk.Toplevel(self.root)
        ui=desktop.Desktop(window,self.profile,self.runtime_dir); ui.show(page)
        return ui

    def welcome(self):
        if Path('/usr/share/jr-installer/live-mode').is_file():
            self.spawn(['python3','-s','-E','-B','/usr/share/jr-installer/welcome.py'])
            return
        window=self.panel('Welcome to JR OS Lite')
        tk.Label(window,text='Try your desktop. Keep your options open.',bg=BG,fg=FG,
                 font=('DejaVu Sans',16)).pack(anchor='w',padx=22,pady=18)
        tk.Label(window,text='Explore JR without installing. Android starts only when requested.\n\n'
                 'Installation currently creates a verified virtual disk image.\n'
                 'Physical disks and Chromebook internal storage remain unavailable.',
                 bg=BG,fg=FG,justify='left').pack(anchor='w',padx=22,pady=16)
        self.button(window,'Try JR OS — continue to desktop',window.destroy).pack(anchor='w',padx=22,pady=12)
        self.button(window,'Install JR OS — create virtual image',self.install).pack(anchor='w',padx=22,pady=12)
        return window

    def install(self):
        if Path('/usr/share/jr-installer/live-mode').is_file():
            self.spawn(['/usr/bin/pkexec','/usr/bin/calamares'])
            return
        ui=self.controls('Home')
        ui.root.withdraw()
        ui.install()
        def closed():
            if ui.installer is None: ui.root.destroy()
            else: self.root.after(1000,closed)
        self.root.after(1000,closed)
        return ui

    def launcher(self):
        window=self.panel('Applications')
        query=tk.StringVar(); entry=tk.Entry(window,textvariable=query,bg=PANEL,fg=FG,insertbackground=ACCENT)
        entry.pack(fill='x',padx=22,pady=8); entry.focus_set()
        listing=tk.Listbox(window,bg=PANEL,fg=FG,selectbackground='#32675e',height=14)
        listing.pack(fill='both',expand=True,padx=22,pady=10)
        apps=applications(); selected=[]
        def refresh(*unused):
            selected[:]=[row for row in apps if query.get().lower() in row[0].lower()]
            listing.delete(0,'end')
            for name,args in selected: listing.insert('end',name)
        def launch(event=None):
            if listing.curselection(): self.spawn(selected[listing.curselection()[0]][1]); window.destroy()
        query.trace_add('write',refresh); refresh()
        listing.bind('<Double-Button-1>',launch); listing.bind('<Return>',launch)
        self.button(window,'Open selected',launch).pack(pady=8)

    def load_wallpaper(self,path):
        # Tk decodes PNG without a GPU or a resident wallpaper daemon.
        # Decode exactly the bounded, validated bytes; a path replacement cannot
        # substitute an oversized header between validation and Tk decoding.
        payload=validate_wallpaper(path)
        replacement=tk.PhotoImage(data=payload,format='png')
        self.wallpaper=replacement

    def appearance(self):
        color=colorchooser.askcolor(self.color,parent=self.root)[1]
        if color:
            self.color=color; self.wallpaper=None; self.save(); self.paint()

    def choose_wallpaper(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[('PNG wallpaper','*.png')])
        if not path:return
        try: self.load_wallpaper(path); self.save(path); self.paint()
        except (TypeError,OSError,ValueError,tk.TclError) as error: self.notify(str(error)); self.notifications()

    def save(self,path=None):
        self.config.parent.mkdir(parents=True,exist_ok=True)
        temporary=self.config.with_suffix('.tmp')
        temporary.write_text(json.dumps({'color':self.color,'wallpaper':path}))
        temporary.replace(self.config)

    def settings(self):
        window=self.panel('Settings & quick controls')
        for title,action in [('Appearance: desktop color',self.appearance),('Choose PNG wallpaper',self.choose_wallpaper),
                             ('Lock screen',self.lock_screen),
                             ('Desktop mode for next login',lambda:self.spawn(['/usr/bin/python3','-s','-E','-B',str(Path(__file__).parent/'desktop_mode.py')])),
                             ('JR setup & preferences',lambda:self.spawn(['/usr/bin/python3','-s','-E','-B',str(Path(__file__).parent/'first_setup.py')])),
                             ('JR App Center / manual updates',lambda:self.spawn(['/usr/bin/python3','-s','-E','-B',str(Path(__file__).parent/'app_center.py')])),
                             ('Display layout (ARandR)',lambda:self.spawn(['arandr'])),
                             ('Audio controls (PulseAudio required)',lambda:self.spawn(['pavucontrol'])),
                             ('Network connections (NetworkManager required)',lambda:self.spawn(['nm-connection-editor'])),
                             ('System information / JR controls',lambda:self.controls('System'))]:
            self.button(window,title,action).pack(anchor='w',padx=22,pady=4)
        tk.Label(window,text='Backends must be available; unsupported controls report an error.\n'
                 'Android ARM64 framework boot and Mali acceleration remain unqualified.',bg=BG,fg=FG,justify='left').pack(padx=22,pady=12)

    def notifications(self):
        window=self.panel('JR notifications')
        tk.Label(window,text='Application notification history' if self.notification_server else 'Local JR activity; session notification service unavailable',bg=BG,fg=FG).pack(padx=12)
        listing=tk.Listbox(window,bg=PANEL,fg=FG)
        listing.pack(fill='both',expand=True,padx=22,pady=14)
        for note in self.notes: listing.insert('end',note)
        self.button(window,'Clear',lambda:(self.notes.clear(),listing.delete(0,'end'))).pack(pady=8)

    def lock_screen(self):
        session=os.environ.get('XDG_SESSION_ID')
        if not session:
            self.notify('Locking requires a registered Linux login session.'); self.notifications(); return
        self.spawn(['loginctl','lock-session',session])

    def tick(self):
        if self._status_pending:return
        self.children[:]=[p for p in self.children if p.poll() is None]
        self._status_pending=True
        def worker():
            try:self._status_messages.put((collect_status(),None))
            except Exception as error:self._status_messages.put((None,str(error)))
        Thread(target=worker,name='jr-status-probe',daemon=True).start()
        self.root.after(50,self.status_result)

    def status_result(self):
        try:values,error=self._status_messages.get_nowait()
        except Empty:
            self.root.after(100,self.status_result);return
        self._status_pending=False
        if error:self.notify('Status probe failed: '+error[:150])
        else:
            network,battery,volume,keys=values
            self.indicators.set(f'{network}  |  {battery}  |  {volume}  |  '+time.strftime('%H:%M'))
            if keys is not None and keys!=self.windows:
                self.windows=keys
                for child in self.window_box.winfo_children():child.destroy()
                for identity,title in keys:
                    self.button(self.window_box,title[:14],lambda i=identity:self.spawn(['wmctrl','-ia',i])).pack(side='left')
        self.root.after(5000,self.tick)

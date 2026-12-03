"""Review regressions. Large sizes are simulated preflight metadata, not copies.

GUI unit tests execute launch_installer's real review/start/worker/poll callbacks
with widget/thread doubles; they are not screenshots or native-GUI qualification.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zlib
import tkinter as tk
import installer
import shell
from test_inspect_image import raw_image


def png(width=2,height=2):
    data=struct.pack('>IIBBBBB',width,height,8,6,0,0,0)
    result=b'\x89PNG\r\n\x1a\n'+struct.pack('>I',13)+b'IHDR'+data+struct.pack('>I',zlib.crc32(b'IHDR'+data))
    if width==height==2:
        for kind,content in [(b'IDAT',zlib.compress((b'\0'+b'\0'*8)*2)),(b'IEND',b'')]:
            result+=struct.pack('>I',len(content))+kind+content+struct.pack('>I',zlib.crc32(kind+content))
    return result


class AppearanceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.home=Path(self.temp.name); self.image=self.home/'wallpaper.png';self.image.write_bytes(png())
        self.ui=shell.Shell.__new__(shell.Shell)
        self.ui.config=self.home/'appearance.json';self.ui.color=shell.BG;self.ui.wallpaper=None
        self.ui.root=Mock()
        def color(value):
            if value!='#123456':raise tk.TclError('bad color')
            return (1,2,3)
        self.ui.root.winfo_rgb.side_effect=color

    def test_independent_appearance_values_and_malformed_settings(self):
        for config,color,wallpaper in [
            ({'color':'#123456','wallpaper':str(self.home/'missing.png')},'#123456',False),
            ({'color':'#123456','wallpaper':42},'#123456',False),
            ({'color':'bad','wallpaper':str(self.image)},shell.BG,True),
            ({'color':[],'wallpaper':str(self.image)},shell.BG,True),
            ('malformed-json',shell.BG,False),([1,2],shell.BG,False),
            ({'color':'#123456','wallpaper':str(self.image)},'#123456',True)]:
            with self.subTest(config=config):
                self.ui.color=shell.BG;self.ui.wallpaper=None
                self.ui.config.write_text('{' if config=='malformed-json' else json.dumps(config))
                with patch('shell.tk.PhotoImage',return_value='decoded'):
                    shell.load_appearance(self.ui)
                self.assertEqual(self.ui.color,color)
                self.assertEqual(self.ui.wallpaper,'decoded' if wallpaper else None)

    def test_invalid_png_never_decodes_or_replaces_existing_wallpaper(self):
        for data in [png(100000,100000),b'not PNG!',png()[:20],png(0,1),png(1,0),
                     png(4096,4097),png()[:29]+b'bad!']:
            with self.subTest(header=data[:29]):
                self.image.write_bytes(data);self.ui.wallpaper='existing'
                with patch('shell.tk.PhotoImage') as decode:
                    with self.assertRaises(ValueError):self.ui.load_wallpaper(self.image)
                    decode.assert_not_called()
                self.assertEqual(self.ui.wallpaper,'existing')

    def test_ordinary_png_pixel_boundary_and_decoder_failure(self):
        for data in [png(),png(4096,4096)]:
            self.image.write_bytes(data)
            with patch('shell.tk.PhotoImage',return_value='new') as decode:
                self.ui.load_wallpaper(self.image)
                decode.assert_called_once_with(data=data,format='png')
            self.assertEqual(self.ui.wallpaper,'new')
        with patch('shell.tk.PhotoImage',side_effect=tk.TclError('invalid IDAT')):
            with self.assertRaises(tk.TclError):self.ui.load_wallpaper(self.image)
        self.assertEqual(self.ui.wallpaper,'new')

    def test_compressed_file_size_limit_precedes_decode(self):
        with self.image.open('wb') as stream:
            stream.write(png());stream.truncate(shell.WALLPAPER_FILE_LIMIT+1)
        with patch('shell.tk.PhotoImage') as decode:
            with self.assertRaisesRegex(ValueError,'16 MiB'):self.ui.load_wallpaper(self.image)
            decode.assert_not_called()


class LinkPreflightTests(unittest.TestCase):
    def test_unsupported_links_cleanup_and_no_source_open(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'source.bin';source.write_bytes(raw_image())
            checksum=hashlib.sha256(source.read_bytes()).hexdigest();target=root/'copy.img'
            with patch('installer.os.link',side_effect=OSError('unsupported')),patch('installer.open',create=True) as opened:
                with self.assertRaisesRegex(OSError,'hard-link support'):
                    installer.install_image(source,target,checksum)
                opened.assert_not_called()
            self.assertFalse(target.exists());self.assertEqual(list(root.glob('.jr-install-*')),[])
    def test_supported_link_publication_and_cleanup(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'source.bin';source.write_bytes(raw_image())
            checksum=hashlib.sha256(source.read_bytes()).hexdigest();target=root/'copy.img'
            try:
                installer.install_image(source,target,checksum)
            except OSError as error:
                if isinstance(error.__cause__,PermissionError):
                    self.skipTest('Sandbox denies hard-link creation; requires Linux CI qualification')
                raise
            self.assertEqual(target.read_bytes(),source.read_bytes())
            self.assertEqual(list(root.glob('.jr-install-*')),[])


class Var:
    def __init__(self,value=''):self.value=value
    def get(self):return self.value
    def set(self,value):self.value=value


@unittest.skipUnless(os.environ.get('JR_TEST_GUI')=='1','real Tk qualification requires an explicit GUI test session')
class NativeReviewTests(unittest.TestCase):
    def test_native_png_decode_and_independent_appearance(self):
        root=tk.Tk();root.withdraw();self.addCleanup(root.destroy)
        with tempfile.TemporaryDirectory() as folder:
            ui=shell.Shell.__new__(shell.Shell);ui.root=root;ui.color=shell.BG;ui.wallpaper=None
            ui.config=Path(folder)/'appearance.json'
            image=Path(folder)/'real.png';image.write_bytes(png())
            ui.config.write_text(json.dumps({'color':'invalid-color','wallpaper':str(image)}))
            shell.load_appearance(ui)
            self.assertEqual(ui.color,shell.BG)
            self.assertEqual((ui.wallpaper.width(),ui.wallpaper.height()),(2,2))
            previous=ui.wallpaper
            ui.config.write_text(json.dumps({'color':'#123456','wallpaper':str(Path(folder)/'absent.png')}))
            shell.load_appearance(ui)
            self.assertEqual(ui.color,'#123456');self.assertIs(ui.wallpaper,previous)

    def test_actual_tk_gui_worker_forwards_both_policies(self):
        # Real Tk widgets/event loop and real worker thread; installation is a
        # contract spy, not a real image copy or a screenshot qualification.
        from tkinter import ttk
        for policy in (False,True):
            window=tk.Tk();window.withdraw()
            observed=[];errors=[]
            def walk(parent):
                for child in parent.winfo_children():
                    yield child;yield from walk(child)
            def invoke():
                try:
                    widgets=list(walk(window))
                    next(w for w in widgets if isinstance(w,ttk.Button) and w.cget('text')=='Review selection').invoke()
                    next(w for w in widgets if isinstance(w,ttk.Button) and w.cget('text')=='Create image file').invoke()
                except Exception as error:errors.append(error);window.quit()
            def install(*args,**kwargs):
                observed.append(kwargs['volatile'])
                return {'destination':'simulated.img'}
            def poll():
                if observed:window.quit()
                else:window.after(10,poll)
            window.after(0,invoke);window.after(20,poll)
            timer=window.after(3000,window.quit)
            try:
                with patch('tkinter.Tk',return_value=window),patch('installer.install_image',side_effect=install):
                    installer.launch_installer('source.img','target.img','a'*64,volatile=policy)
                self.assertFalse(errors,errors);self.assertEqual(observed,[policy])
            finally:
                window.after_cancel(timer);window.destroy()


class InstallerParityTests(unittest.TestCase):
    def test_empty_effective_output_root_rejects_both_entry_paths(self):
        for environment in [{'JR_INSTALLER_VOLATILE_ROOT':''},
                            {'JR_INSTALLER_OUTPUT_ROOT':''},
                            {'JR_INSTALLER_OUTPUT_ROOT':'','JR_INSTALLER_VOLATILE_ROOT':'valid'}]:
            for gui in (False,True):
                with self.subTest(environment=environment,gui=gui), \
                     patch.dict(os.environ,environment,clear=True), \
                     patch.object(sys,'argv',['installer']+([] if gui else ['--headless'])), \
                     patch('installer.launch_installer') as launch,patch('installer.install_image') as install:
                    with self.assertRaises(SystemExit):installer.main()
                    launch.assert_not_called();install.assert_not_called()

    def test_desktop_launcher_preserves_persistent_root_precedence(self):
        import desktop
        ui=desktop.Desktop.__new__(desktop.Desktop)
        ui.installer=None;ui.message=Mock();ui.root=Mock()
        with patch.dict(os.environ,{'JR_INSTALLER_VOLATILE_ROOT':'','JR_INSTALLER_OUTPUT_ROOT':'valid'},clear=True), \
             patch('desktop.subprocess.Popen') as launch:
            ui.install()
            launch.assert_called_once_with(desktop.script_command('installer.py'))

    def invoke(self,gui,environment,size,free):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'source.bin';source.write_bytes(raw_image());target=root/'copy.img'
            checksum=hashlib.sha256(source.read_bytes()).hexdigest()
            environment={key:str(root) for key in environment}
            original_stat=Path.lstat; original_install=installer.install_image
            actual=original_stat(source)
            observed=[];buttons={};variables=[];window=Mock()
            class AcceptedPreflight(Exception):pass
            def metadata(path,*args,**kwargs):
                if path==source:
                    return SimpleNamespace(st_mode=actual.st_mode,st_size=size,st_file_attributes=0)
                return original_stat(path,*args,**kwargs)
            def simulate(*args,**kwargs):
                observed.append(kwargs['volatile'])
                def stop(phase,done,total):
                    if phase=='Copying image' and done==0:raise AcceptedPreflight()
                try:
                    original_install(*args,output_root=kwargs['output_root'],volatile=kwargs['volatile'],progress=stop)
                except AcceptedPreflight:
                    return {'destination':str(target),'sha256':checksum,'simulated_preflight_only':True}
            def button(*args,**kwargs):
                result=Mock();buttons[kwargs['text']]=kwargs['command'];return result
            def variable(value=''):
                result=Var(value);variables.append(result);return result
            def drive():
                buttons['Review selection']();buttons['Create image file']()
                window.after.call_args.args[1]()
            window.mainloop.side_effect=drive
            argv=['installer','--source',str(source),'--destination',str(target),'--sha256',checksum]
            if not gui:argv.append('--headless')
            usage=shutil.disk_usage(root)._replace(free=free)
            with patch.dict(os.environ,environment,clear=True),patch.object(sys,'argv',argv), \
                 patch('installer.install_image',side_effect=simulate),patch.object(Path,'lstat',metadata), \
                 patch('installer.shutil.disk_usage',return_value=usage),patch('builtins.print'), \
                 patch('tkinter.Tk',return_value=window),patch('tkinter.StringVar',side_effect=variable), \
                 patch('tkinter.ttk.Style'),patch('tkinter.ttk.Frame'),patch('tkinter.ttk.Label'), \
                 patch('tkinter.ttk.Entry'),patch('tkinter.ttk.Progressbar'), \
                 patch('tkinter.ttk.Button',side_effect=button), \
                 patch('installer.Thread',side_effect=lambda target,**kw:SimpleNamespace(start=target)):
                if gui:
                    installer.main()
                    accepted=variables[-1].get().startswith('Created ')
                else:
                    try:installer.main();accepted=True
                    except SystemExit:accepted=False
            self.assertEqual(len(observed),1,'Real GUI worker/headless install invocation was not exercised')
            self.assertFalse(target.exists(),'Unit size fixtures must not publish a simulated image')
            self.assertEqual(list(root.glob('.jr-install-*')),[])
            return accepted,observed[0]

    def test_gui_worker_and_headless_policy_matrix(self):
        volatile=('JR_INSTALLER_VOLATILE_ROOT',);persistent=('JR_INSTALLER_OUTPUT_ROOT',)
        cases=[(volatile,32*1024**2,True,True),(volatile,64*1024**2,True,True),
               (volatile,65*1024**2,False,True),(persistent,65*1024**2,True,False),
               (persistent,2485125120,True,False),(volatile+persistent,65*1024**2,True,False)]
        for environment,size,expected,policy in cases:
            for gui in (False,True):
                with self.subTest(gui=gui,environment=environment,size=size):
                    self.assertEqual(self.invoke(gui,environment,size,4*1024**3),(expected,policy))
        for environment in (volatile,persistent,volatile+persistent):
            for gui in (False,True):
                with self.subTest(gui=gui,environment=environment,free=0):
                    self.assertFalse(self.invoke(gui,environment,32*1024**2,0)[0])


if __name__=='__main__':unittest.main(verbosity=2)

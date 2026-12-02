#!/usr/bin/env python3
"""Capture QEMU scanout losslessly; UI operations are real virtual input."""
from pathlib import Path
from PIL import Image, ImageStat
from vncdotool import api
import hashlib
import json
import os
import socket
import subprocess
import time
import threading

out = Path('/out/screenshots')
out.mkdir()
disk = Path('/out/screenshot-root.ext4')
def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while data := stream.read(1048576): digest.update(data)
    return digest.hexdigest()
before = sha(disk)
command = ['qemu-system-aarch64','-machine','virt','-cpu','max','-accel','tcg',
           '-smp','2','-m','1536','-vnc','127.0.0.1:0','-serial','stdio','-monitor','none',
           '-nic','none','-no-reboot','-qmp','unix:/out/qmp.sock,server=on,wait=off',
           '-device','virtio-gpu-pci,xres=1920,yres=1080',
           '-device','virtio-keyboard-pci','-device','virtio-tablet-pci',
           '-drive',f'file={disk},format=raw,if=virtio,snapshot=on',
           '-kernel',os.environ['JR_CAPTURE_KERNEL'],'-initrd',os.environ['JR_CAPTURE_INITRD'],
           '-append','root=/dev/vda rw console=tty0 console=ttyAMA0 fbcon=nodefer']
log = (out/'boot.log').open('wb')
process = subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
started = time.monotonic()
client = socket.socket(socket.AF_UNIX)
client.settimeout(20)
for _ in range(100):
    try:
        client.connect('/out/qmp.sock'); break
    except (FileNotFoundError,ConnectionRefusedError):
        if process.poll() is not None: raise RuntimeError('QEMU exited before QMP')
        time.sleep(.1)
wire = client.makefile('rwb', buffering=0)
json.loads(wire.readline())
sequence = 0
qmp_lock = threading.Lock()
def qmp(execute, arguments=None):
    global sequence
    with qmp_lock:
        sequence += 1
        wire.write((json.dumps(dict(execute=execute,arguments=arguments or {},id=sequence))+'\n').encode())
        while True:
            result = json.loads(wire.readline())
            if result.get('id') == sequence:
                if 'error' in result: raise RuntimeError(result['error'])
                return result.get('return')
qmp('qmp_capabilities')
display = api.connect('127.0.0.1::5900', timeout=20)
boot_paused = threading.Event()
def serial_reader():
    for line in iter(process.stdout.readline, b''):
        log.write(line); log.flush()
        if b'fb0:' in line and not boot_paused.is_set():
            time.sleep(.15)
            qmp('stop')
            boot_paused.set()
            print('Paused at actual guest framebuffer registration', flush=True)
reader = threading.Thread(target=serial_reader, daemon=True)
reader.start()
captures = []
def shot(name, description):
    raw = Path('/out/frame.ppm')
    qmp('screendump',{'filename':str(raw)})
    with Image.open(raw) as frame:
        frame.save(out/name,format='PNG')
        size = frame.size
    captures.append({'file':name,'size':size,'description':description,
                     'elapsed_seconds':time.monotonic()-started,'sha256':sha(out/name)})
    print('Captured', name, size, flush=True)
    return size
def key(combo):
    display.keyPress(' ' if combo == 'spc' else combo)
    time.sleep(.35)
def click(x,y,button='left'):
    display.mouseMove(x,y)
    display.mouseDown(3 if button == 'right' else 1)
    time.sleep(.15)
    display.mouseUp(3 if button == 'right' else 1)
    time.sleep(1)

try:
    # Keep chronological boot observations rather than fabricate a splash.
    boot_saved = False
    deadline = time.monotonic()+70
    while time.monotonic()<deadline:
        if process.poll() is not None: raise RuntimeError('Guest exited during boot')
        if boot_paused.is_set():
            time.sleep(.5)
            shot('01-boot-screen.png','Actual paused Linux boot framebuffer, no custom splash injected')
            boot_saved = True
            qmp('cont')
            break
        time.sleep(.2)
    time.sleep(30)
    if not boot_saved:
        shot('01-boot-screen.png','First available boot/display scanout; dedicated JR splash not implemented')
    shot('02-jr-desktop.png','Actual native JR desktop in Openbox, unchanged source')
    # Desktop menu: invoke the supplied Openbox root menu outside the JR window.
    click(70,850,'right')
    display.mouseMove(125,904)
    time.sleep(2)
    shot('03-application-menu.png','Actual Openbox application/context menu supplied by this session')
    key('esc'); key('esc')
    # Maximize the existing JR window; no application code or screen scaling.
    click(960,292)
    key('alt-f10')
    time.sleep(2)
    click(1860,53)
    key('tab'); key('tab'); key('spc')
    time.sleep(2)
    shot('04-system-page.png','Actual System information page; a full settings app is not implemented')
    click(1860,53)
    time.sleep(1)
    shot('05-try-install.png','Actual Home page containing Try JR OS / Install JR OS controls')
    for _ in range(5): key('tab')
    key('spc')
    time.sleep(5)
    shot('06-graphical-installer.png','Actual image-file installer opened by its desktop control; no write initiated')
    assert captures[-1]['sha256'] != captures[-2]['sha256'] != captures[-3]['sha256'], 'UI did not change as intended'
    qmp('system_powerdown')
    try: process.wait(timeout=40)
    except subprocess.TimeoutExpired:
        qmp('quit'); process.wait(timeout=10)
finally:
    if process.poll() is None:
        process.terminate(); process.wait(timeout=10)
    display.disconnect()
    api.shutdown()
    reader.join(timeout=3)
    wire.close(); client.close(); log.close()

after = sha(disk)
assert before == after, 'Snapshot boot altered the backing file'
manifest = {'os_source':'d04a1671bb01f49cf464329c7fbaa5b8a213d628',
            'scope':'Actual current JR ARM64 userspace under QEMU virt, Debian generic ARM64 virtual-test kernel; not MT8189 firmware boot',
            'kernel':os.environ['JR_CAPTURE_KERNEL'], 'qemu_command':command,
            'captures':captures,'backing_disk_unchanged':before==after,
            'rootfs_sha256':sha(Path('/out/jr-os-lite-arm64.tar.gz')),
            'pixel_processing':'Persistent VNC display/input plus QMP raw scanout to lossless PNG; no resizing, cropping, overlays or mockups',
            'test_fixture':'Same locked jr-test autologin used by existing QEMU tests; disposable image, production archive/source unchanged',
            'android_started':False,'physical_hardware_accessed':False}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2),flush=True)

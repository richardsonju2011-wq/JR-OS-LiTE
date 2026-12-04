"""Capture actual QEMU framebuffers without changing, resizing or composing them."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from PIL import Image

subdir=os.environ.get('JR_CAPTURE_SUBDIR','')
if subdir not in ('','installer-live','installer-copied'):raise ValueError('Invalid capture directory')
interval=float(os.environ.get('JR_CAPTURE_INTERVAL','2'))
if not 2<=interval<=5:raise ValueError('Invalid capture interval')
output=Path('/evidence')/subdir; output.mkdir(parents=True,exist_ok=True)
endpoint='/tmp/jr-boot-qmp.sock'
process=subprocess.Popen([*sys.argv[1:],'-qmp','unix:'+endpoint+',server=on,wait=off'])
try:
    client=socket.socket(socket.AF_UNIX); client.settimeout(10)
    for unused in range(100):
        try: client.connect(endpoint); break
        except (FileNotFoundError,ConnectionRefusedError): time.sleep(.1)
    stream=client.makefile('rwb',buffering=0)
    json.loads(stream.readline())
    def command(name,arguments=None):
        stream.write((json.dumps({'execute':name,'arguments':arguments or {}})+'\n').encode())
        while True:
            result=json.loads(stream.readline())
            if 'error' in result: raise RuntimeError(result)
            if 'return' in result:return
    command('qmp_capabilities')
    for index in range(600):
        if process.poll() is not None:break
        frame=output/f'boot-{index:03}.ppm'
        try:
            command('screendump',{'filename':str(frame)})
            with Image.open(frame) as pixels: pixels.save(frame.with_suffix('.png'))
            frame.unlink()
        except (OSError,ValueError,RuntimeError):
            # QEMU can close QMP just before its exit status becomes visible
            # during normal poweroff. A live transport failure remains fatal.
            if process.poll() is None:
                try:process.wait(timeout=1)
                except subprocess.TimeoutExpired:raise
            break
        time.sleep(interval)
    sys.exit(process.wait(timeout=220))
finally:
    if process.poll() is None:process.terminate();process.wait(timeout=10)

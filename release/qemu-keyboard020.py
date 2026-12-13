"""Private guest keyboard events for native Wayland authentication tests.

This never addresses host input devices and cannot run outside marked QEMU.
Passwords stay in memory and are handled by unmodified native PAM dialogs.
"""
import os,stat,struct,subprocess,time
from pathlib import Path

LETTERS=dict(zip('qwertyuiopasdfghjklzxcvbnm',[16,17,18,19,20,21,22,23,24,25,30,31,32,33,34,35,36,37,38,44,45,46,47,48,49,50]))
KEYS={**LETTERS,**dict(zip('1234567890',range(2,12))),'-':12,'enter':28,'space':57,'ctrl':29}

def character(code):
    if code not in KEYS or len(code)!=1:raise ValueError('Unsupported private keyboard character')
    return KEYS[code]

class Keyboard:
    def __init__(self):
        if subprocess.check_output(['systemd-detect-virt'],text=True).strip()!='qemu' or not Path('/etc/jr-test-wayland').is_file():
            raise PermissionError('Marked private QEMU guest required before input access')
        import fcntl
        self.ioctl=fcntl.ioctl
        subprocess.run(['modprobe','uinput'],check=True,timeout=15)
        device=Path('/dev/uinput');info=device.stat()
        if device.is_symlink() or not stat.S_ISCHR(info.st_mode) or (os.major(info.st_rdev),os.minor(info.st_rdev))!=(10,223):
            raise ValueError('Unexpected virtual input control device')
        self.fd=os.open(device,os.O_WRONLY|os.O_NONBLOCK|os.O_CLOEXEC)
        try:
            self.ioctl(self.fd,0x40045564,1)  # UI_SET_EVBIT: EV_KEY
            for code in set(KEYS.values()):self.ioctl(self.fd,0x40045565,code)
            self.ioctl(self.fd,0x405c5503,struct.pack('HHHH80sI',3,1,1,1,b'JR QEMU private QA keyboard',0))
            self.ioctl(self.fd,0x5501)  # UI_DEV_CREATE, this descriptor only
            subprocess.run(['udevadm','settle','--timeout=10'],check=True,timeout=15)
        except Exception:
            os.close(self.fd);raise
    def event(self,code,value):
        os.write(self.fd,struct.pack('llHHI',0,0,1,code,value))
        os.write(self.fd,struct.pack('llHHI',0,0,0,0,0))
    def key(self,name):
        code=KEYS[name];self.event(code,1);time.sleep(.08);self.event(code,0);time.sleep(.08)
    def type(self,text):
        codes=[character(value) for value in text]  # Fail before typing partial data.
        for code in codes:
            self.event(code,1);time.sleep(.08);self.event(code,0);time.sleep(.08)
    def select_all(self):
        self.event(KEYS['ctrl'],1);self.key('a');self.event(KEYS['ctrl'],0)
    def close(self):
        self.ioctl(self.fd,0x5502);os.close(self.fd)  # UI_DEV_DESTROY

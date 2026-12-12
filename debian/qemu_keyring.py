"""Complete only the actual new encrypted keyring dialog in disposable VMs."""
import json,subprocess

def create_native_keyring(call,password):
    if not password:raise ValueError('Encrypted keyring needs the real nonempty fixture password')
    def read():
        result=call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--keyring-dialog',check=False,timeout=15)
        return json.loads(result.stdout) if result.returncode==0 else []
    try:page=read()
    except subprocess.TimeoutExpired:return False  # Read-only observation; no success inferred.
    if not any(w['name']=='Choose password for new keyring' for w in page):return False
    fields=[w for w in page if w['password'] and w['enabled']]
    if len(fields)!=2:raise RuntimeError('Unexpected native keyring creation fields')
    # Use the freshly observed visible native field centres. Starting a full
    # new AT-SPI Python process for each focus consumed most of the unchanged
    # ARM browser launch deadline. Ordinary mouse/keyboard input has no GI
    # startup cost and does not change the encrypted keyring or browser policy.
    if any(type(w.get(axis)) is not int or not 0<=w[axis]<32768 for w in fields for axis in ('x','y')):
        raise RuntimeError('Invalid native keyring field coordinates')
    if (fields[0]['x'],fields[0]['y'])==(fields[1]['x'],fields[1]['y']):
        raise RuntimeError('Native keyring fields overlap')
    for field in fields:
        call('xdotool','mousemove',str(field['x']),str(field['y']),'click','1')
        call('xdotool','key','ctrl+a')
        call('xdotool','type','--clearmodifiers','--file','-',input=password)
    actions=[w for w in read() if w['name']=='Continue' and w['role'] in ('button','push button') and w['enabled']]
    if len(actions)!=1:raise RuntimeError('Native encrypted keyring Continue action unavailable')
    call('python3','-B','/usr/bin/qemu-accessible-widgets.py','--activate',input=json.dumps(actions[0]))
    print('JR_NATIVE_ENCRYPTED_KEYRING_GUI_CREATION_REQUESTED',flush=True)
    return True  # Caller still requires the actual browser window, not this request.

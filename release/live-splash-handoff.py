"""End only the live first-account splash after native Shell startup readiness.

GDM's initial-setup Wayland session can already display its wizard while
Plymouth's wait still blocks multi-user/graphical.target. Do not mask that
wait, stop the display manager, alter PAM, or skip native first-account setup.
"""
import json,os,subprocess,time
from pathlib import Path

STARTUP='f3ea493c22934e26811cd62abe8e203a'

def matching_ready(records,uid,pid,boot):
    return any(r.get('MESSAGE_ID')==STARTUP and r.get('_UID')==str(uid)
               and r.get('_PID')==str(pid) and r.get('_BOOT_ID')==boot for r in records)

def main():
    import pwd
    if os.geteuid()!=0 or not Path('/run/live/medium').is_dir():
        raise PermissionError('Live environment only')
    uid=pwd.getpwnam('gnome-initial-setup').pw_uid
    boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip().replace('-','')
    end=time.monotonic()+180
    while time.monotonic()<end:
        if subprocess.run(['plymouth','--ping'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5).returncode:
            print('JR_LIVE_SPLASH_PING_ABSENT_NORMAL_HANDOFF',flush=True)
            return  # GDM already performed the normal handoff.
        for process in Path('/proc').glob('[0-9]*'):
            try:
                status=dict(line.split(':',1) for line in (process/'status').read_text().splitlines())
                if int(status['Uid'].split()[0])!=uid or (process/'comm').read_text().strip()!='gnome-shell':continue
                pid=int(process.name)
                result=subprocess.run(['journalctl','-b','--no-pager','-o','json','-n','1',
                    '_UID='+str(uid),'_PID='+str(pid),'MESSAGE_ID='+STARTUP],
                    text=True,capture_output=True,check=True,timeout=5)
                records=[json.loads(line) for line in result.stdout.splitlines() if line]
                if matching_ready(records,uid,pid,boot):
                    subprocess.run(['plymouth','quit'],check=True,timeout=10)
                    print('JR_LIVE_NATIVE_SETUP_SPLASH_HANDOFF',flush=True)
                    return
            except (OSError,KeyError,ValueError,ProcessLookupError):continue
        time.sleep(1)
    raise RuntimeError('No native initial-setup Shell startup-complete event; splash not forcibly dismissed')

if __name__=='__main__':main()

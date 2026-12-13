"""Private QEMU-only native password login; no PAM/Polkit policy writes.
The fixture uses supported Xorg and greeter accessibility for observation.
Default production Wayland/session selection remains separately unqualified.
"""
import json,os,stat,subprocess,time
from pathlib import Path

QA=Path('/usr/local/lib/jr-qa')
def call(*args,greeter=False,check=True,input=None,timeout=20):
 result=subprocess.run(['python3','-B',str(QA/'qemu-user-command.py'),
     *(['--greeter'] if greeter else []),*args],input=input,text=True,
     capture_output=True,timeout=timeout)
 if check and result.returncode:
  raise RuntimeError('Installed UI probe failed: '+args[0]+' '+result.stderr[-1200:])
 return result

def wait(probe,label,seconds=150):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:
   value=probe()
   if value:return value
  except (OSError,subprocess.SubprocessError):pass
  time.sleep(2)
 raise RuntimeError('Timed out: '+label)

def qualify():
 assert subprocess.check_output(['systemd-detect-virt'],text=True).strip()=='qemu'
 firmware=(QA/'virtual-firmware').read_text().strip()
 assert Path('/sys/firmware/efi').is_dir()==(firmware=='uefi')
 uid=int(subprocess.check_output(['id','-u','jr-target']))
 preference=Path('/home/jr-target/.config/jr-os-lite/desktop-mode.json')
 previous=json.loads(preference.read_text())['mode'] if preference.exists() else None
 sentinel=Path('/home/jr-target/Documents/jr-installed-auth-restart.txt')
 existed=sentinel.exists()

 subprocess.run(['modprobe','qemu_fw_cfg'],check=True,timeout=15)
 secret=Path('/sys/firmware/qemu_fw_cfg/by_name/opt/jr-test-password/raw')
 info=secret.stat();assert info.st_uid==0 and not stat.S_IMODE(info.st_mode)&0o077
 password=secret.read_text().strip();assert len(password)>=32
 # This selects the existing official JR session through AccountsService,
 # never auto-login or an authentication bypass. Production default selection
 # is not inferred from an explicitly selected test session.
 for method,value in [('SetXSession','jr-os-lite'),('SetSession','jr-os-lite'),('SetSessionType','x11')]:
  subprocess.run(['gdbus','call','--system','--dest','org.freedesktop.Accounts',
      '--object-path','/org/freedesktop/Accounts/User'+str(uid),'--method',
      'org.freedesktop.Accounts.User.'+method,value],check=True,capture_output=True,timeout=15)
 reported=set()
 def display():
  r=call('xdotool','getdisplaygeometry',greeter=True,check=False)
  if r.returncode and (r.returncode,r.stderr) not in reported:
   print('JR_INSTALLED_GREETER_DISPLAY_PROBE',r.returncode,r.stderr[-1200:],flush=True)
   reported.add((r.returncode,r.stderr))
  return r.returncode==0
 wait(display,'actual installed greeter display')
 assert call('gsettings','get','org.gnome.desktop.interface','toolkit-accessibility',greeter=True).stdout.strip()=='true'
 def widget(kind):
  r=call('python3','-B',str(QA/'qemu-gdm-widget.py'),kind,'JR Target Test',greeter=True,check=False,timeout=60)
  return json.loads(r.stdout) if r.returncode==0 else None
 point=wait(lambda:widget('user'),'installed GDM user widget')
 call('xdotool','mousemove',str(point['x']),str(point['y']),'click','1',greeter=True)
 wait(lambda:widget('password'),'installed GDM password field')
 print('JR_ACTUAL_INSTALLED_VISIBLE_GREETER',flush=True)
 time.sleep(8)
 def rejections():
  return subprocess.check_output(['journalctl','-b','--no-pager','-o','cat'],text=True,timeout=15).count('pam_unix(gdm-password:auth): authentication failure')
 before=rejections()
 call('xdotool','type','--delay','80','--clearmodifiers','--file','-',greeter=True,input='invalid-'+password)
 call('xdotool','key','Return',greeter=True)
 wait(lambda:rejections()>before,'installed native PAM wrong-password rejection',seconds=40)
 assert widget('password'),'Wrong input removed the native password screen'
 assert subprocess.run(['pgrep','-u',str(uid),'-x','openbox'],capture_output=True).returncode!=0
 print('JR_ACTUAL_INSTALLED_PAM_WRONG_PASSWORD_REJECTED',flush=True)
 call('xdotool','key','ctrl+a',greeter=True)
 call('xdotool','type','--delay','80','--clearmodifiers','--file','-',greeter=True,input=password)
 call('xdotool','key','Return',greeter=True)
 def choose():
  r=call('xdotool','search','--name','^JR desktop mode$',check=False)
  if r.returncode:return False
  call('xdotool','windowfocus','--sync',r.stdout.splitlines()[0],'key','Return')
  return True
 wait(choose,'actual installed JR desktop selector')
 def desktop():
  r=call('xwininfo','-root','-tree',check=False)
  return r.returncode==0 and 'JR OS Lite Desktop' in r.stdout
 wait(desktop,'password-authenticated installed JR desktop')
 assert subprocess.run(['pgrep','-u',str(uid),'-x','openbox'],capture_output=True).returncode==0
 assert subprocess.run(['pgrep','-u',str(uid),'-x','gnome-shell'],capture_output=True).returncode!=0
 record=json.loads(Path('/run/user',str(uid),'jr-desktop-start.json').read_text());assert record['mode']=='lite'

 if existed:
  assert sentinel.read_text()=='JR installed account restart qualification\n'
  assert sentinel.stat().st_uid==uid
 else:
  code="from pathlib import Path;p=Path.home()/'Documents/jr-installed-auth-restart.txt';p.parent.mkdir(exist_ok=True);p.write_text('JR installed account restart qualification\\n')"
  call('python3','-c',code)
 assert sentinel.stat().st_uid==uid
 print('JR_INSTALLED_AUTH_IDENTITY',json.dumps({
  'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
  'machine_id':Path('/etc/machine-id').read_text().strip(),
  'virtual_firmware':firmware,'secure_boot_qualified':False,'uid':uid,'previous_mode':previous,'sentinel_preexisted':existed,
  'selected_mode':record['mode']}),flush=True)
 print('JR_ACTUAL_INSTALLED_PASSWORD_LOGIN_PASSED',flush=True)
 time.sleep(12)

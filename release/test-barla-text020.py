"""Actual UEFI virtual USB text diagnostics: stays on, then normal ACPI shutdown."""
import hashlib,json,socket,subprocess,time
from pathlib import Path
from PIL import Image
assert Path('/.dockerenv').is_file(),'Disposable Linux container only'
image=Path('/out/JR-OS-LiTE-x86_64-BARLA-Diagnostic.iso');evidence=Path('/evidence')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
sentinel=Path('/tmp/barla-text-sentinel.ext4')
with sentinel.open('xb') as f:f.truncate(64*1024*1024)
subprocess.run(['mkfs.ext4','-q','-F',str(sentinel)],check=True)
original=sha(image);before=sha(sentinel);log=evidence/'barla-text.log';qmp='/tmp/barla-text.qmp'
args=['qemu-system-x86_64','-machine','q35','-accel','tcg','-cpu','max','-smp','2','-m','3072','-display','none','-vga','std','-nic','none','-no-reboot',
 '-drive','if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd','-serial','file:'+str(log),
 '-qmp','unix:'+qmp+',server=on,wait=off','-drive','file='+str(sentinel)+',format=raw,if=virtio',
 '-drive','if=none,id=live,file='+str(image)+',format=raw,readonly=on','-device','qemu-xhci','-device','usb-storage,drive=live,bootindex=1']
with (evidence/'barla-text-qemu.log').open('w') as errors:
 process=subprocess.Popen(args,stdout=errors,stderr=errors)
 try:
  end=time.monotonic()+360
  while not Path(qmp).exists() and process.poll() is None and time.monotonic()<end:time.sleep(.2)
  client=socket.socket(socket.AF_UNIX);client.settimeout(10);client.connect(qmp);channel=client.makefile('rwb');json.loads(channel.readline())
  def command(execute,arguments=None):
   channel.write((json.dumps({'execute':execute,'arguments':arguments or {}})+'\n').encode());channel.flush()
   while True:
    line=channel.readline()
    if not line:raise EOFError('QMP ended')
    reply=json.loads(line)
    if 'error' in reply:raise RuntimeError(reply)
    if 'return' in reply:return reply['return']
  command('qmp_capabilities');selected=False;complete=False
  while process.poll() is None and time.monotonic()<end:
   text=log.read_text(errors='replace')
   if not selected and 'JR_GRUB_READY' in text:
    for key in ('home','down','down','down','ret'):command('human-monitor-command',{'command-line':'sendkey '+key});time.sleep(.3)
    selected=True
   if 'JR_BARLA_TRACE_COMPLETE' in text:
    complete=True;break
   time.sleep(1)
  assert selected and complete and process.poll() is None,'Text diagnostics did not stay powered on'
  text=log.read_text(errors='replace')
  for stage in ('init-top','init-premount','init-bottom','systemd-observer-started'):assert 'JR_BARLA_STAGE '+stage in text
  assert 'JR_LIVE_OVERLAY_GDM_NO_SWAP_NO_SENTINEL_MOUNT' not in text,'Wrong automatic poweroff menu'
  assert 'multi-user.target: active' in text
  assert 'gdm.service: inactive' in text
  assert 'JR_BARLA_ROOT_FSTYPE overlay' in text and 'JR_BARLA_SWAP_COUNT 0' in text
  frame=evidence/'barla-text.ppm';command('screendump',{'filename':str(frame)})
  with Image.open(frame) as pixels:pixels.save(evidence/'barla-text.png')
  frame.unlink();command('system_powerdown')
  assert process.wait(timeout=90)==0,'Natural ACPI shutdown required'
  assert sha(sentinel)==before and sha(image)==original,'Image or internal sentinel changed'
  (evidence/'barla-text-result.json').write_text(json.dumps({'actual_uefi_virtual_usb_boot':True,'read_only_sentinel_unchanged':True,'diagnostic_stays_on':True,'normal_acpi_shutdown':True,'physical_barla_boot_qualified':False,'iso_sha256':original},indent=2)+'\n')
 finally:
  if process.poll() is None:process.terminate();process.wait(timeout=10)

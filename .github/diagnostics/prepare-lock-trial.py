"""Instrument only an exact disposable copy of the real session qualification.

The original lock exception still propagates. No lock/authentication assertion,
timeout, production file or kernel is replaced by this diagnostic trial.
"""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import sys

source, destination, reports = map(Path, sys.argv[1:])
original = source.read_bytes()
if source.resolve() == destination.resolve() or destination.read_bytes() != original:
    raise ValueError('Expected a separate unchanged disposable fixture copy')
text = original.decode('utf-8').replace('\r\n', '\n')
needle = """    call('gdbus', 'call', '--timeout','50', '--session', '--dest', 'org.gnome.ScreenSaver',
         '--object-path', '/org/gnome/ScreenSaver', '--method', 'org.gnome.ScreenSaver.Lock',timeout=60)
"""
replacement = """    print('JR_GNOME_LOCK_PRE_REQUEST_CONTEXT',call('--describe').stdout.strip(),flush=True)
    print('JR_GNOME_LOCK_PRE_REQUEST_ACTIVE_WINDOW',call('xprop','-root','_NET_ACTIVE_WINDOW',check=False).stdout.strip(),flush=True)
    try:
        call('gdbus', 'call', '--timeout','50', '--session', '--dest', 'org.gnome.ScreenSaver',
             '--object-path', '/org/gnome/ScreenSaver', '--method', 'org.gnome.ScreenSaver.Lock',timeout=60)
    except subprocess.SubprocessError:
        print('JR_GNOME_LOCK_FAILURE_READ_ONLY_DIAGNOSTICS_NOT_A_PASS',flush=True)
        # The compositor may belong to a session scope, not user@UID.service.
        # Capture the actual human user's journal before verbose Xorg output.
        try:
            subprocess.run(['journalctl','-b','_UID='+str(uid),'--no-pager','-n','300'],check=False,timeout=15)
        except (OSError,subprocess.SubprocessError) as diagnostic_error:
            print('JR_LOCK_USER_JOURNAL_UNAVAILABLE',type(diagnostic_error).__name__,flush=True)
        # Print Xorg's active grabs only. This does not release any grab or
        # terminate its owner. Never substitute XF86Ungrab/XF86ClearGrab.
        for command in [('xdotool','key','XF86LogGrabInfo'),
                        ('xprop','-root','_NET_ACTIVE_WINDOW'),
                        ('xwininfo','-root','-tree')]:
            try:
                result=call(*command,check=False,timeout=15)
                print('JR_LOCK_DIAGNOSTIC',command,result.returncode,
                      result.stdout[-16000:],result.stderr[-3000:],flush=True)
            except (OSError,subprocess.SubprocessError) as diagnostic_error:
                print('JR_LOCK_DIAGNOSTIC_UNAVAILABLE',command,type(diagnostic_error).__name__,flush=True)
        time.sleep(2)  # Allow the diagnostic Xorg log message to reach journald.
        subprocess.run(['ps','-u',str(uid),'-o','pid,ppid,comm'],check=False,timeout=10)
        subprocess.run(['journalctl','-b','--no-pager','-n','400'],check=False,timeout=15)
        for logfile in sorted((home/'.local/share/xorg').glob('Xorg.*.log')):
            try:
                with logfile.open('rb') as stream:
                    size=logfile.stat().st_size
                    stream.seek(max(0,size-2*1024*1024))
                    captured=stream.read(2*1024*1024).decode(errors='replace')
                import re
                starts=list(re.finditer(r'Printing all(?: currently)? active(?: device)? grabs:',captured,re.I))
                print('JR_LOCK_XORG_CAPTURE',str(logfile),'bytes='+str(size),
                      'tail_truncated='+str(size>2*1024*1024),flush=True)
                if starts:
                    active=captured[starts[-1].start():]
                    end=re.search(r'End list of active(?: device)? grabs',active,re.I)
                    if end: active=active[:end.end()+100]
                    print('JR_LOCK_XORG_ACTIVE_GRABS','section_truncated='+str(len(active)>16000),
                          active[:16000],flush=True)
                else:
                    print('JR_LOCK_XORG_ACTIVE_HEADER_UNAVAILABLE',flush=True)
                print('JR_LOCK_XORG_LOG_TAIL',captured[-12000:],flush=True)
            except OSError as diagnostic_error:
                print('JR_LOCK_XORG_LOG_UNAVAILABLE',type(diagnostic_error).__name__,flush=True)
        raise
"""
if text.count(needle) != 1:
    raise ValueError('The qualified lock call changed; review instrumentation again')
updated = text.replace(needle, replacement)
# The normal controller now retains the qualified current-PID startup barrier.
# Add only the failure diagnostics; never duplicate or weaken readiness checks.
ast.parse(updated)
reports.mkdir(parents=True, exist_ok=False)
destination.write_text(updated, encoding='utf-8', newline='\n')
(reports/'fixture.patch').write_text(''.join(difflib.unified_diff(
    text.splitlines(True), updated.splitlines(True),
    fromfile='qualified-session-controller', tofile='disposable-diagnostic-copy')),
    encoding='utf-8', newline='\n')
(reports/'fixture-provenance.json').write_text(json.dumps({
    'original_sha256':hashlib.sha256(original).hexdigest(),
    'diagnostic_sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),
    'scope':'Qualified normal-controller current-shell-PID startup barrier retained, plus read-only Xorg/process failure diagnostics. Original Lock and negative/positive password assertions retained; no Lock retries, forced grab release, authentication or production changes.'
},indent=2)+'\n',encoding='utf-8',newline='\n')

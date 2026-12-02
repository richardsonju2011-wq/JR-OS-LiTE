#!/usr/bin/env python3
"""Real AOSP development-emulator boot/app/start-stop tests. No mocked backend."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import tkinter as tk

if not __debug__: raise RuntimeError('Qualification assertions must remain enabled')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import desktop
import android_emulator

out = Path(os.environ['JR_ANDROID_OUT'])
sdk = Path(os.environ['ANDROID_HOME'])
runtime = out/'runtime'
profile_path = out/'profile.json'
profile_data = {'backend':'sdk-emulator-development','sdk_root':str(sdk),
                'avd':'jr_aosp_35','adb_serial':'127.0.0.1:5555','adb_server_port':5038,
                'headless':True,'accel':os.environ.get('JR_ANDROID_ACCEL','auto'),
                'memory_mib':2560,'cpus':2,
                'compact_display':os.environ.get('JR_ANDROID_COMPACT')=='1',
                'apps':[{'label':'Android Settings','component':'com.android.settings/.Settings'}]}
profile_path.write_text(json.dumps(profile_data))
profile = desktop.read_profile(profile_path)
root = tk.Tk()
if os.environ.get('JR_ANDROID_SHELL') == '1':
    from shell import Shell
    shell = Shell(root, profile, runtime)
    ui = shell.controls('Android')
else:
    ui = desktop.Desktop(root, profile, runtime)
ui.show('Android')
root.update()
assert root.winfo_ismapped(), 'Native JR controls not mapped'

def wait(predicate, timeout):
    deadline = time.monotonic()+timeout
    while time.monotonic() < deadline:
        root.update()
        if predicate(): return
        time.sleep(0.2)
    raise TimeoutError('Android qualification timed out')

def adb(*args, binary=False):
    return subprocess.check_output([str(sdk/'platform-tools/adb'),'-P','5038','-s','127.0.0.1:5555',*args],
                                   text=not binary, timeout=30)

groups, leaders, totals = set(), set(), {}
def sample():
    rows = {}
    for path in Path('/proc').glob('[0-9]*/stat'):
        try:
            fields = path.read_text().rsplit(')',1)[1].split()
            rows[int(path.parent.name)] = fields
        except (OSError, ValueError): pass
    # This dedicated test container shares no SDK with another running user.
    # Include detached SDK helpers too, so orphaned crash/ADB processes cannot
    # make the stopped-state measurements appear artificially empty.
    sdk_helpers = set()
    for pid in rows:
        try:
            if Path(f'/proc/{pid}/exe').readlink().is_relative_to(sdk):
                sdk_helpers.add(pid)
        except OSError: pass
    owned = {pid for pid,f in rows.items() if pid in leaders or int(f[2]) in groups} | sdk_helpers
    while True:
        extra = {pid for pid,f in rows.items() if int(f[1]) in owned}
        if extra.issubset(owned): break
        owned |= extra
    rss = 0
    pss = 0
    pss_available = True
    live = []
    for pid in sorted(owned):
        f = rows[pid]
        key = (pid, f[19])
        totals[key] = max(totals.get(key,0), int(f[11])+int(f[12]))
        if f[0] != 'Z':
            live.append(pid)
            rss += int(f[21])*os.sysconf('SC_PAGE_SIZE')//1024
            try:
                pss += next(int(line.split()[1]) for line in Path(f'/proc/{pid}/smaps_rollup').read_text().splitlines()
                            if line.startswith('Pss:'))
            except (OSError, StopIteration): pss_available = False
    return {'time':time.monotonic(),'pids':live,'aggregate_rss_kib':rss,
            'aggregate_pss_kib':pss if pss_available else None,
            'cpu_seconds_total':sum(totals.values())/os.sysconf('SC_CLK_TCK')}

def window():
    values = []
    for index in range(11):
        root.update(); values.append(sample())
        if index < 10: time.sleep(1)
    return {'samples':values,'cpu_percent_one_core_basis':
            100*(values[-1]['cpu_seconds_total']-values[0]['cpu_seconds_total'])/
            (values[-1]['time']-values[0]['time']),
            'rss_kib_max':max(v['aggregate_rss_kib'] for v in values)}

report = {'scope':'Actual AOSP SDK x86_64 guest with real JR Tk controls on Linux CI; not JR ARM64 kernel, crosvm, Chromebook or Mali qualification',
          'physical_boot_qualified':False,'mt8189_runtime_qualified':False,
          'android_autostart':False,'compact_display':profile_data['compact_display'],'cycles':[]}
try:
    assert android_emulator.control(runtime,'status')['state']=='stopped'
    assert not runtime.exists(), 'Idle query allocated a runtime directory'
    report['before_start'] = window()
    for cycle in range(2):
        ui.start_button.invoke()
        process = ui.guest
        assert process is not None
        leaders.add(process.pid)
        started = time.monotonic()
        startup_samples = []
        def booted():
            startup_samples.append(sample())
            if process.poll() is not None:
                raise RuntimeError(f'Android supervisor exited ({process.returncode}) before guest boot: {ui.message.get()}')
            try:
                state = android_emulator.control(runtime,'status')
                if cycle == 0 and state.get('state') == 'starting' and state.get('elapsed_seconds', 0) > 3 and not (out/'jr-starting.png').exists():
                    subprocess.run(['scrot', str(out/'jr-starting.png')], check=True, timeout=15)
                if 'emulator_pid' in state:
                    groups.update((state['emulator_pid'],state['adb_pid']))
                    leaders.update((state['emulator_pid'],state['adb_pid']))
                if time.monotonic()-started > 20 and int(time.monotonic())%15==0:
                    print('JR_ANDROID_BOOT_WAIT '+json.dumps(state),flush=True)
                return state.get('guest_ready') is True
            except (OSError, TimeoutError): return False
        wait(booted, 900 if cycle==0 else 600)
        boot_ready_seconds = time.monotonic()-started
        ui.status_button.invoke()
        wait(lambda:not ui.busy,20)
        assert 'running' in ui.message.get(), ui.message.get()
        ui.apps.selection_set(0)
        ui.launch_app()
        wait(lambda:not ui.busy,30)
        assert 'accepted the launch' in ui.message.get(), ui.message.get()
        def settings_resumed():
            activities = adb('shell','dumpsys','activity','activities')
            return any('com.android.settings' in line for line in activities.splitlines()
                       if 'ResumedActivity' in line or 'mResumedActivity' in line)
        wait(settings_resumed, 60)
        assert adb('shell','getprop','sys.boot_completed').strip()=='1'
        guest_memory = int(next(line.split()[1] for line in adb('shell','cat','/proc/meminfo').splitlines()
                                if line.startswith('MemTotal:')))
        assert guest_memory <= profile_data['memory_mib']*1024, 'Emulator exceeded requested guest RAM'
        assert adb('shell','getenforce').strip()=='Enforcing'
        assert not adb('shell','pm','list','packages','com.google.android.gms').strip()
        assert adb('shell','pm','path','com.android.settings').strip().startswith('package:')
        screenshot = adb('exec-out','screencap','-p',binary=True)
        assert screenshot.startswith(b'\x89PNG\r\n\x1a\n') and len(screenshot)>1000
        (out/f'android-settings-{cycle}.png').write_bytes(screenshot)
        root.update()
        subprocess.run(['scrot', str(out/f'jr-android-{cycle}.png')], check=True, timeout=15)
        ui.show('Home'); root.update()
        subprocess.run(['scrot', str(out/f'jr-desktop-{cycle}.png')], check=True, timeout=15)
        ui.show('Android'); root.update()
        subprocess.run([str(sdk/'platform-tools/adb'),'-P','5038','-s','127.0.0.1:5555','push',
                        str(out/'kernel-probe'),'/data/local/tmp/jr-kernel-probe'],check=True,timeout=30)
        probe = json.loads(adb('shell','/data/local/tmp/jr-kernel-probe'))
        assert probe['binder_ioctl'] and probe['sealed_memfd']
        entry = {'boot_seconds':time.monotonic()-started,'native_jr_controls':True,
                 'boot_ready_seconds':boot_ready_seconds,'startup_samples':startup_samples,
                 'startup_rss_kib_max':max(s['aggregate_rss_kib'] for s in startup_samples),
                 'startup_cpu_percent_one_core_basis':100*(startup_samples[-1]['cpu_seconds_total']-startup_samples[0]['cpu_seconds_total'])/
                     (startup_samples[-1]['time']-startup_samples[0]['time']),
                 'boot_completed':True,'settings_resumed':True,'selinux':'Enforcing',
                 'abi':adb('shell','getprop','ro.product.cpu.abi').strip(),
                 'fingerprint':adb('shell','getprop','ro.build.fingerprint').strip(),
                 'guest_kernel':adb('shell','uname','-a').strip(),'guest_mem_total_kib':guest_memory,'kernel_probe':probe,
                 'running':window()}
        ui.stop_button.invoke()
        wait(lambda:not ui.busy,20)
        wait(lambda:process.poll() is not None,40)
        assert process.returncode==0, process.returncode
        wait(lambda:not sample()['pids'],20)
        assert android_emulator.control(runtime,'status')['state']=='stopped'
        entry['stopped'] = window()
        assert all(not s['pids'] and s['aggregate_rss_kib']==0 for s in entry['stopped']['samples'])
        assert entry['stopped']['cpu_percent_one_core_basis']==0
        report['cycles'].append(entry)
        print('JR_ANDROID_REAL_CYCLE_PASSED '+str(cycle),flush=True)
    report['verified']=True
    (out/'android-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print('JR_ANDROID_BOOT_APP_STOP_VERIFIED',flush=True)
except BaseException as error:
    report['verified']=False; report['failure']=repr(error)
    report['ui_message'] = ui.message.get()
    report['failed_startup_samples'] = locals().get('startup_samples', [])
    (out/'android-failure.json').write_text(json.dumps(report,indent=2)+'\n')
    for name, parameters in [('activities',('shell','dumpsys','activity','activities')),
                             ('logcat',('logcat','-d','-t','500'))]:
        try: (out/(name+'-failure.txt')).write_text(adb(*parameters))
        except subprocess.SubprocessError: pass
    try: (out/'android-failure.png').write_bytes(adb('exec-out','screencap','-p',binary=True))
    except subprocess.SubprocessError: pass
    raise
finally:
    if ui.guest is not None and ui.guest.poll() is None:
        try: android_emulator.control(runtime,'stop')
        except (OSError, ValueError): ui.guest.terminate()
        try: ui.guest.wait(timeout=30)
        except subprocess.TimeoutExpired: ui.guest.kill(); ui.guest.wait()
    root.destroy()

#!/usr/bin/env python3
"""Consolidate observed VM evidence without waiving physical release gates."""
import json
from pathlib import Path
import re
import sys
if not __debug__: raise RuntimeError('Qualification assertions must remain enabled')

def config(path):
    result={}
    for line in path.read_text().splitlines():
        if line.startswith('CONFIG_'):
            key,value=line.split('=',1); result[key]=value
        elif line.startswith('# CONFIG_') and line.endswith(' is not set'):
            result[line[2:-11]]='n'
    return result

def qualify(folder):
    guest=json.loads((folder/'extended-guest.json').read_text())
    runtime=json.loads((folder/'runtime-security.json').read_text())
    dt=json.loads((folder/'dt-validation.json').read_text())
    host=json.loads((folder/'extended-host.json').read_text())
    assert all(host[k] is True for k in ('clean_shutdown_and_fsck','copied_candidate_booted','postcopy_sha256_matched','installed_native_desktop_reboot'))
    assert guest['same_kernel_release'] == (folder/'kernel-version.txt').read_text().strip()
    assert guest['boot_id'] != guest['second_boot_id']
    assert len(guest['samples']) >= 61 and len(guest['desktop_restarts'])==5
    assert guest['stability_seconds'] >= 600
    assert all(guest['installer'][k] is True for k in ('native_gui','review_gate','invalid_extension_rejected','existing_destination_rejected','actual_candidate_copied','gui_cancellation_and_retry','speed_and_eta_displayed'))
    assert guest['installer']['deployed_large_image_copy_qualified'] is True
    assert '[integrity]' in guest['lockdown']
    assert guest['android_prerequisites']['runtime_started'] is False
    assert all(runtime[k] is True for k in ('compiled_kernel_qemu_boot','signed_module_load','unsigned_module_rejected',
        'loadpin_other_filesystem_rejected','chromiumos_symlink_mount_rejected','unprivileged_dmesg_rejected',
        'ordinary_mount_control','secure_mount_regression','graphical_target_active','native_graphical_desktop'))
    assert all(dt['checks'][k] is True for k in ('keyboard_keymap','audio_links','internal_controllers_disabled','reported_ufs_binding_matches'))
    assert all(v is True for v in dt['checks'].values())
    baseline,candidate=config(folder/'reference.config'),config(folder/'jr.config')
    keys=[k for k in candidate if re.search('SECURITY|SECCOMP|MODULE_SIG|DM_VERITY|FS_VERITY|FS_ENCRYPTION|CFI|LTO_|RANDSTRUCT|FORTIFY|HARDENED_USERCOPY|STACKPROTECTOR|RANDOMIZE_BASE|STRICT_.*RWX',k)]
    samples=guest['samples']
    report={
      'scope':'Virtual release qualification; exact stock configuration and physical qualification remain unknown.',
      'independent_source_build_and_native_desktop':True,
      'stability':{'duration_seconds':guest['stability_seconds'],'sample_count':len(samples),
        'desktop_restart_count':5,'guest_reboot_verified':True,'clean_shutdown_and_fsck':True,
        'rss_kib_min':min(s['desktop_rss_kib'] for s in samples),
        'rss_kib_max':max(s['desktop_rss_kib'] for s in samples),
        'rss_kib_first':samples[0]['desktop_rss_kib'],'rss_kib_last':samples[-1]['desktop_rss_kib'],
        'mem_available_kib_min':min(s['mem_available_kib'] for s in samples),
        'mem_total_kib':samples[0]['mem_total_kib'],
        'limitation':'Ten-minute bounded idle window after restarts; no long-term leak, heavy-load, thermal or physical stability claim.'},
      'installer':{**guest['installer'],'copied_candidate_booted_in_second_vm':True,
        'postcopy_sha256_matched':True,'installed_native_desktop_reboot':True,'physical_installation_qualified':False},
      'kernel_controls':runtime,'overlays_and_isolation':dt,
      'android':{'observations':guest['android_prerequisites'],
        'config':{k:candidate.get(k,'unknown') for k in ['CONFIG_KVM','CONFIG_MEMFD_CREATE','CONFIG_ANDROID_BINDER_IPC','CONFIG_ANDROID_BINDERFS','CONFIG_ANDROID_BINDER_DEVICES','CONFIG_CGROUP_PIDS','CONFIG_USER_NS','CONFIG_SECCOMP_FILTER']},
        'readiness':'Not ready for a qualified guest: tools/guest artifacts/Wayland and target KVM/Mali remain unverified; Android was never started.'},
      'security_audit':{'reference':'Kconfig-resolved public MediaTek fragments, NOT exact stock config',
        'flags':{k:{'reference':baseline.get(k,'unknown'),'candidate':candidate[k]} for k in sorted(keys)},
        'remaining_differences':[
          'Firmware acceptance and rollback/key policy after reset are unknown; developer-key FIT checks do not prove OEM trust.',
          'Writable ext4 root lacks deployed verified-root integrity despite compiled dm-verity/fs-verity support.',
          'Ephemeral module keys are development material, not a reviewed production signing/update trust chain.',
          'Compiled/active LSM support does not establish stock SELinux/SafeSetID/Landlock/BPF confinement equivalence; AppArmor is not the active major LSM.',
          'No reviewed encrypted-userdata, authenticated A/B update/recovery or lock-screen deployment is demonstrated.',
          'X11/Openbox session isolation differs from ChromeOS browser/compositor architecture.',
          'CFI/LTO/RANDSTRUCT are not claimed stock-equivalent; exact target stock config remains unavailable.',
          'Version-matched custom systemd libraries require an update-safe package path; helper file remount semantics intentionally support a stricter subset.',
          'The deployed installer is qualified only for new regular-file virtual disks; physical targets and production user provisioning remain withheld.',
          'Physical UFS/early firmware isolation, peripherals, thermals and power remain untested.']},
      'failed_units_after_reboot':guest['failed_units'],
      'physical_binary_release_authorized':False,'stable':False,'budget_usd':0}
    (folder/'release-qualification.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    qualify(Path(sys.argv[1]))

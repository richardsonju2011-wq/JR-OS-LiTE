#!/usr/bin/env python3
"""Audit pinned Build 015/source evidence; never infer physical qualification."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit(root=ROOT):
    def load(path):
        return json.loads((root/path).read_text())
    pins = load('hardware/build016-evidence-pin.json')
    for path, expected in pins['files'].items():
        data = (root/path).read_bytes()
        if 'evidence/' not in path:
            data = data.replace(b'\r\n', b'\n')
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError('Baseline reuse invalid; review changed input: '+path)
    manifest = load('hardware/build016-source/manifest.json')
    texts = {}
    for entry in manifest['files']:
        data = (root/'hardware/build016-source'/entry['local_file']).read_bytes()
        if hashlib.sha256(data).hexdigest() != entry['sha256']:
            raise ValueError('Pinned source mismatch: '+entry['path'])
        texts[entry['local_file']] = data.decode()
    config = {}
    for line in (root/'hardware/build015-evidence/jr.config').read_text().splitlines():
        if line.startswith('CONFIG_'):
            key, value = line.split('=', 1); config[key] = value
    def flags(*names):
        return {name: config.get('CONFIG_'+name, 'n') for name in names}
    target = load('hardware/build008-target.json')
    dt = load('hardware/build015-evidence/dt-validation.json')
    isolation = load('hardware/build015-evidence/isolation.json')
    observed = load('hardware/build011-round1/observations.json')
    ufs = next(n for n in isolation['disabled_controllers'] if n['path']=='/soc/ufshci@112b0000')
    if ufs['status'] != 'disabled' or ufs['compatible'] != observed['internal_storage']['compatible']:
        raise ValueError('UFS isolation mismatch')
    if target['sku'] != 131075 or target['fw_config'] != 0x42400000 or not all(dt['checks'].values()):
        raise ValueError('Target population/DT evidence mismatch')
    audio_binding = '"mediatek,mt8189-rt5682s-sound"' in texts['audio-mt8189-nau8825.c']
    amp_binding = '"realtek,rt1019p"' in texts['rt1015p.c']
    if not audio_binding or not amp_binding:
        raise ValueError('Audio binding review no longer applies')
    qualification = load('hardware/build015-evidence/release-qualification.json')
    host = load('hardware/build015-evidence/extended-host.json')
    if not all(host.get(k) is True for k in ('postcopy_sha256_matched','installed_native_desktop_reboot','clean_shutdown_and_fsck')):
        raise ValueError('Virtual installation evidence incomplete')
    return {
        'baseline': pins['baseline'], 'evidence_reused_not_rerun': True,
        'unchanged_pinned_inputs': len(pins['files']), 'kernel_source': manifest['revision'],
        'target': {'sku': target['sku'], 'fw_config': hex(target['fw_config']),
                   'compatible': target['compatible'], 'provenance': 'User summaries, not direct live DT/SKU attestation'},
        'offline_dt_ufs': {'matched_controller_disabled': True, 'controller': ufs,
                          'physical_and_early_isolation_qualified': False},
        'compatibility': {
            'display': {'config': flags('DRM_MEDIATEK','DRM_MEDIATEK_DP','DRM_PANEL_EDP','PHY_MTK_DP'),
                        'source': 'eDP panel and DP endpoint topology present; actual panel/EDID/scanout/backlight untested'},
            'keyboard': {'config': flags('KEYBOARD_CROS_EC','CROS_EC_SPI'), 'overlay': dt['selected_overlays'][0]},
            'usb': {'config': flags('USB_XHCI_MTK','USB_STORAGE','SCSI','BLK_DEV_SD','PHY_MTK_TPHY'),
                    'scope': 'Built-in boot transport flags; port power, EC role negotiation and real storage untested'},
            'audio': {'config': flags('SND_SOC_MT8189','SND_SOC_MT8189_NAU8825','SND_SOC_RT5682S','SND_SOC_RT1015P'),
                      'machine_rt5682s_binding': audio_binding, 'rt1019p_codec_binding': amp_binding,
                      'remaining': 'Physical routing, mixer/UCM state, microphone/headphone and low-volume speaker tests'},
            'gpu': {'config': flags('MALI','DRM_PANFROST'), 'dt': 'mediatek,mt8189-mali / arm,mali-valhall-jm',
                    'remaining': 'Vendor kernel Mali ABI does not qualify Debian Mesa acceleration; no matched userspace demonstrated'},
            'power': {'config': flags('MTK_LVTS_THERMAL','CPU_FREQ_THERMAL','BATTERY_SBS','CHARGER_CROS_USBPD','CPU_FREQ_DEFAULT_GOV_PERFORMANCE'),
                      'remaining': 'Real sensors/trips, charging, idle governor behavior, suspend/resume and thermal response untested; never change trips to test'},
            'firmware_payloads': {'scp_source_name': 'mediatek/mt8189/scp.img',
                                  'remaining': 'SCP/DSP/other firmware inventory, redistributability and runtime loading not qualified'},
            'network': {'remaining': 'Candidate disables PCIe; PCIe Wi-Fi cannot be claimed functional. Bluetooth transport/firmware untested'}},
        'production_security_blockers': qualification['security_audit']['remaining_differences'],
        'firmware': {'current_usb_permission': observed['firmware']['dev_boot_usb'],
                     'current_signed_only': observed['firmware']['dev_boot_signed_only'],
                     'current_fwmp': observed['firmware']['fwmp'],
                     'candidate_signature_scope': 'Offline public developer-key verification, not OEM acceptance or installed firmware proof',
                     'action': 'No probing, settings changes, alternate-payload installation or physical trial'},
        'virtual_installation': qualification['installer'],
        'android_started': False, 'physical_boot_binary_release_authorized': False,
        'stable': False, 'budget_usd': 0}


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))

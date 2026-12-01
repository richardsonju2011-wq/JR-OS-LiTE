#!/usr/bin/env python3
"""Check the merged, isolated Obiwan tree for the recorded target population."""
import argparse
import json
from pathlib import Path
from isolate_dtb import get, nodes, block_controller
from resolve_obiwan import ROOT, resolve


def validate(blob):
    target = json.loads((ROOT / "hardware/build008-target.json").read_text())
    rules = json.loads((ROOT / "hardware/obiwan-overlay-rules.json").read_text())
    selection = resolve(target, rules)
    expected = ["mt8189-skywalker-obiwan-kb.dtbo",
                "mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo"]
    if selection["selected_overlays"] != expected:
        raise ValueError("this validator requires the recorded standard keyboard/RT5682S population")
    checks = {}
    checks["family"] = get(blob, "/", "compatible").split() == target["compatible"]
    keyboard = get(blob, "/__symbols__", "keyboard_controller")
    sound = get(blob, "/__symbols__", "sound")
    amplifier = get(blob, "/__symbols__", "rt1019p")
    keymap = get(blob, keyboard, "linux,keymap", "x").split() if keyboard else []
    expected_keys = get(blob.parent / "overlay-build/mt8189-skywalker-obiwan-kb.dtbo",
                        "/fragment@0/__overlay__", "linux,keymap", "x").split()
    checks["keyboard_keymap"] = len(keymap) >= 70 and keymap == expected_keys
    checks["audio_model"] = bool(sound) and get(blob, sound, "model") == "mt8189_1019_rt5682s"
    checks["sound_driver"] = bool(sound) and get(blob, sound, "compatible") == "mediatek,mt8189-rt5682s-sound"
    checks["sound_enabled"] = bool(sound) and get(blob, sound, "status") == "okay"
    checks["amplifier_enabled"] = bool(amplifier) and get(blob, amplifier, "status") == "okay"
    paths = list(nodes(blob))
    codecs = [p for p in paths if get(blob, p, "compatible") == "realtek,rt5682s"]
    checks["codec_enabled"] = len(codecs) == 1 and get(blob, codecs[0], "status") == "okay"
    checks["audio_links"] = bool(sound) and all(
        get(blob, sound + f"/dai-link-{index}/codec", "sound-dai", "x")
        for index in range(3))
    if len(codecs) == 1 and amplifier and sound:
        amp_phandle = get(blob, amplifier, "phandle", "x")
        codec_phandle = get(blob, codecs[0], "phandle", "x")
        checks["audio_link_targets"] = bool(amp_phandle and codec_phandle) and [
            get(blob, sound + f"/dai-link-{index}/codec", "sound-dai", "x")
            for index in range(3)] == [amp_phandle, codec_phandle, codec_phandle]
    else:
        checks["audio_link_targets"] = False
    controllers = [p for p in paths if block_controller(p, get(blob, p, "compatible"))]
    expected_controllers = {"/soc/mmc@11230000", "/soc/mmc@11240000",
                            "/soc/ufshci@112b0000", "/soc/pcie@112f0000"}
    checks["internal_controllers_disabled"] = expected_controllers.issubset(controllers) and all(
        get(blob, p, "status") == "disabled" for p in controllers)
    observed = json.loads((ROOT / "hardware/build011-round1/observations.json").read_text())
    checks["reported_ufs_binding_matches"] = (
        get(blob, "/soc/ufshci@112b0000", "compatible")
        == observed["internal_storage"]["compatible"]
        and observed["internal_storage"]["controller_driver"] == "ufshcd-mtk")
    if not all(checks.values()):
        raise ValueError("merged DT checks failed: " + json.dumps(checks))
    return {"sku": selection["sku_hex"], "fw_config": selection["fw_config_hex"],
            "selected_overlays": expected, "checks": checks, "keyboard_cells": len(keymap),
            "disabled_controllers": controllers,
            "scope": "Offline structure checks only; no schema-wide or physical hardware qualification."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtb", type=Path)
    print(json.dumps(validate(parser.parse_args().dtb), indent=2))

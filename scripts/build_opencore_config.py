#!/usr/bin/env python3
"""Build EFI/OC/config.plist for Biostar B365MHC + i5-9400F + RX 5500 XT from OpenCore Sample.plist."""

from __future__ import annotations

import plistlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "_Sample.plist"
OUT = ROOT / "EFI" / "OC" / "config.plist"

# layout-id 11 (ALC887 common desktop) as little-endian uint32
LAYOUT_11 = bytes([11, 0, 0, 0])


def kext_entry(
    bundle: str,
    exec_rel: str,
    *,
    arch: str = "Any",
    min_k: str = "10.0.0",
    max_k: str = "",
    comment: str = "",
    enabled: bool = True,
) -> dict:
    return {
        "Arch": arch,
        "BundlePath": bundle,
        "Comment": comment,
        "Enabled": enabled,
        "ExecutablePath": exec_rel,
        "MaxKernel": max_k,
        "MinKernel": min_k,
        "PlistPath": "Contents/Info.plist",
    }


def main() -> int:
    if not SAMPLE.is_file():
        print(f"Missing {SAMPLE}; curl OpenCore Sample.plist to workspace first.", file=sys.stderr)
        return 1

    with SAMPLE.open("rb") as f:
        pl = plistlib.load(f)

    # Drop stock warnings
    for k in list(pl.keys()):
        if str(k).startswith("#WARNING"):
            del pl[k]

    # --- ACPI: desktop Coffee Lake (generate AML with SSDTTime; filenames must match) ---
    pl["ACPI"]["Add"] = [
        {
            "Comment": "SSDTTime: AWAC — disable if no AWAC in ACPI or stuck at RTC",
            "Enabled": True,
            "Path": "SSDT-AWAC-DISABLE.aml",
        },
        {
            "Comment": "SSDTTime: EC + USBX (Desktop)",
            "Enabled": True,
            "Path": "SSDT-EC-USBX-DESKTOP.aml",
        },
        {
            "Comment": "SSDTTime: Plug — Coffee Lake (rename file if SSDTTime uses another CPU path)",
            "Enabled": True,
            "Path": "SSDT-PLUG-_SB.PR00.aml",
        },
    ]

    # --- DeviceProperties: HD Audio on 300-series (ALC887); dGPU via WhateverGreen + boot-args ---
    pl["DeviceProperties"]["Add"] = {
        "PciRoot(0x0)/Pci(0x1f,0x3)": {
            "layout-id": LAYOUT_11,
        }
    }

    # --- Kernel ---
    pl["Kernel"]["Add"] = [
        kext_entry("Lilu.kext", "Contents/MacOS/Lilu", min_k="10.0.0", comment="Patch engine"),
        kext_entry("VirtualSMC.kext", "Contents/MacOS/VirtualSMC", min_k="10.0.0", comment="SMC emulator"),
        kext_entry(
            "SMCProcessor.kext",
            "Contents/MacOS/SMCProcessor",
            min_k="10.0.0",
            comment="CPU sensors (optional)",
        ),
        kext_entry(
            "SMCSuperIO.kext",
            "Contents/MacOS/SMCSuperIO",
            min_k="10.0.0",
            comment="Super I/O sensors (optional)",
        ),
        kext_entry(
            "WhateverGreen.kext",
            "Contents/MacOS/WhateverGreen",
            arch="x86_64",
            min_k="10.0.0",
            comment="AMD Navi / display",
        ),
        kext_entry("AppleALC.kext", "Contents/MacOS/AppleALC", min_k="10.0.0", comment="Realtek ALC887"),
        kext_entry(
            "RealtekRTL8111.kext",
            "Contents/MacOS/RealtekRTL8111",
            arch="x86_64",
            min_k="10.0.0",
            comment="RTL8111H Ethernet (Mieze)",
        ),
    ]

    quirks = pl["Kernel"]["Quirks"]
    quirks["AppleXcpmCfgLock"] = True
    quirks["DisableIoMapper"] = True
    quirks["DisableLinkeditJettison"] = True
    quirks["PanicNoKextDump"] = True

    # --- Misc: installer-friendly ---
    pl["Misc"]["Boot"]["HideAuxiliary"] = False
    pl["Misc"]["Boot"]["PollAppleHotKeys"] = True
    pl["Misc"]["Boot"]["Timeout"] = 8

    sec = pl["Misc"]["Security"]
    sec["AllowSetDefault"] = True
    sec["ScanPolicy"] = 0
    sec["SecureBootModel"] = "Disabled"
    sec["Vault"] = "Optional"
    sec["DmgLoading"] = "Any"

    # Enable UEFI Shell in picker (auxiliary)
    for tool in pl["Misc"]["Tools"]:
        if tool.get("Path") == "OpenShell.efi":
            tool["Enabled"] = True
            break

    # --- NVRAM ---
    nv = pl["NVRAM"]["Add"]["7C436110-AB2A-4BBB-A880-FE41995C9F82"]
    nv["boot-args"] = "agdpmod=pikera keepsyms=1 debug=0x100 -v alcid=11"
    # US English keyboard in preboot (can change after install)
    nv["prev-lang:kbd"] = bytes([0x65, 0x6E, 0x3A, 0x32, 0x35, 0x32])

    # --- PlatformInfo: i5-9400 class desktop + dGPU ---
    gen = pl["PlatformInfo"]["Generic"]
    gen["SystemProductName"] = "iMac19,2"
    gen["MLB"] = "F5K00000000000001"
    gen["SystemSerialNumber"] = "F5KF000JH000"
    gen["SystemUUID"] = "550E8400-E29B-41D4-A716-446655440000"
    gen["ROM"] = bytes([0x11, 0x22, 0x33, 0x44, 0x55, 0x66])

    # --- UEFI drivers ---
    drivers = pl["UEFI"]["Drivers"]
    for d in drivers:
        p = d.get("Path", "")
        if p == "HfsPlus.efi":
            d["Path"] = "OpenHfsPlus.efi"
        if p == "OpenCanopy.efi":
            d["Enabled"] = True
        if p == "ResetNvramEntry.efi":
            d["Enabled"] = True
        if p == "OpenHfsPlus.efi":
            d["Enabled"] = True

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("wb") as f:
        plistlib.dump(pl, f)
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

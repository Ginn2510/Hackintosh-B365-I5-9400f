#!/usr/bin/env bash
# Fetch OpenCore RELEASE + kexts into ../EFI (run from repo root: ./scripts/download_deps.sh)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORKDIR="${ROOT}/.deps_build"
EFI="${ROOT}/EFI"

OPENCORE_VER="${OPENCORE_VER:-1.0.7}"
LILU_VER="${LILU_VER:-1.7.2}"
VIRTSMC_VER="${VIRTSMC_VER:-1.3.7}"
WEG_VER="${WEG_VER:-1.7.0}"
ALC_VER="${ALC_VER:-1.9.7}"
# Mieze uses "V3.0.0" in the zip name; set full filename to override.
RTL_KEXT_ZIP="${RTL_KEXT_ZIP:-RealtekRTL8111-V3.0.0.zip}"

dl() {
  local url="$1" out="$2"
  echo "Downloading ${url}"
  curl -fL --retry 3 --retry-delay 2 -o "${out}" "${url}"
}

rm -rf "${WORKDIR}"
mkdir -p "${WORKDIR}" "${EFI}/BOOT" "${EFI}/OC/Drivers" "${EFI}/OC/Tools" "${EFI}/OC/Kexts" "${EFI}/OC/ACPI" "${EFI}/OC/Resources"

OC_ZIP="${WORKDIR}/OpenCore.zip"
dl "https://github.com/acidanthera/OpenCorePkg/releases/download/${OPENCORE_VER}/OpenCore-${OPENCORE_VER}-RELEASE.zip" "${OC_ZIP}"
unzip -q -o "${OC_ZIP}" -d "${WORKDIR}/oc"

# OpenCorePkg X64 layout
OC_X64="${WORKDIR}/oc/X64/EFI"
if [[ -d "${OC_X64}" ]]; then
  cp -f "${OC_X64}/BOOT/BOOTx64.efi" "${EFI}/BOOT/"
  cp -f "${OC_X64}/OC/.contentFlavour" "${EFI}/OC/" 2>/dev/null || true

  # Chỉ copy driver khớp config.plist (UEFI → Drivers → Enabled).
  # Set COPY_ALL_OC_DRIVERS=1 để copy cả folder như gói OpenCore (debug / thử driver khác).
  rm -f "${EFI}/OC/Drivers/"*.efi 2>/dev/null || true
  if [[ "${COPY_ALL_OC_DRIVERS:-}" == "1" ]]; then
    cp -f "${OC_X64}/OC/Drivers/"*.efi "${EFI}/OC/Drivers/"
  else
    echo "Installing minimal Drivers (matches default config.plist)…"
    for f in OpenRuntime.efi OpenHfsPlus.efi OpenCanopy.efi ResetNvramEntry.efi; do
      cp -f "${OC_X64}/OC/Drivers/${f}" "${EFI}/OC/Drivers/"
    done
  fi

  # Tools: chỉ OpenShell (Misc → Tools trong config có OpenShell Enabled).
  rm -f "${EFI}/OC/Tools/"*.efi 2>/dev/null || true
  cp -f "${OC_X64}/OC/Tools/OpenShell.efi" "${EFI}/OC/Tools/"

  rm -rf "${EFI}/OC/Resources"
  cp -R "${OC_X64}/OC/Resources" "${EFI}/OC/Resources"
else
  echo "Unexpected OpenCore zip layout; inspect ${WORKDIR}/oc" >&2
  exit 1
fi

fetch_flat() {
  local repo="$1" tag="$2" zipname="$3"
  local zip="${WORKDIR}/${zipname}"
  dl "https://github.com/acidanthera/${repo}/releases/download/${tag}/${zipname}" "${zip}"
  unzip -q -o "${zip}" -d "${WORKDIR}/${repo}_out"
}

copy_kext_from_tree() {
  local extract_root="$1" name="$2"
  local path
  path="$(find "${extract_root}" -type d -name "${name}" 2>/dev/null | head -1)"
  if [[ -z "${path}" || ! -d "${path}" ]]; then
    echo "Could not find ${name} under ${extract_root}" >&2
    exit 1
  fi
  echo "  → ${name} @ ${path}"
  rm -rf "${EFI}/OC/Kexts/${name}"
  cp -R "${path}" "${EFI}/OC/Kexts/"
}

fetch_flat Lilu "${LILU_VER}" "Lilu-${LILU_VER}-RELEASE.zip"
copy_kext_from_tree "${WORKDIR}/Lilu_out" "Lilu.kext"

fetch_flat VirtualSMC "${VIRTSMC_VER}" "VirtualSMC-${VIRTSMC_VER}-RELEASE.zip"
copy_kext_from_tree "${WORKDIR}/VirtualSMC_out" "VirtualSMC.kext"
copy_kext_from_tree "${WORKDIR}/VirtualSMC_out" "SMCProcessor.kext"
copy_kext_from_tree "${WORKDIR}/VirtualSMC_out" "SMCSuperIO.kext"

fetch_flat WhateverGreen "${WEG_VER}" "WhateverGreen-${WEG_VER}-RELEASE.zip"
copy_kext_from_tree "${WORKDIR}/WhateverGreen_out" "WhateverGreen.kext"

fetch_flat AppleALC "${ALC_VER}" "AppleALC-${ALC_VER}-RELEASE.zip"
copy_kext_from_tree "${WORKDIR}/AppleALC_out" "AppleALC.kext"

RTL_ZIP="${WORKDIR}/RealtekRTL8111.zip"
# Tag in URL is v3.0.0; asset is RealtekRTL8111-V3.0.0.zip
dl "https://github.com/Mieze/RTL8111_driver_for_OS_X/releases/download/v3.0.0/${RTL_KEXT_ZIP}" "${RTL_ZIP}"
unzip -q -o "${RTL_ZIP}" -d "${WORKDIR}/rtl"
copy_kext_from_tree "${WORKDIR}/rtl" "RealtekRTL8111.kext"

echo "Done. ACPI .aml files are NOT downloaded — generate with SSDTTime (see EFI/OC/ACPI/README.txt)."
echo "Drivers copied: minimal set (override with COPY_ALL_OC_DRIVERS=1)."
echo "EFI ready at: ${EFI}"

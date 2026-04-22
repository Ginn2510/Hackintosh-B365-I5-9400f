# OpenCore EFI — Biostar B365MHC · i5-9400F · RX 5500 XT

Bộ EFI được cấu hình cho máy để bàn **Coffee Lake (B365)** + **AMD Navi**. **CPU 9400F không có iGPU**: chỉ dùng cổng hiển thị trên **RX 5500 XT**, không dùng VGA/HDMI onboard.

Main **B365MHC**: codec **Realtek ALC887**, LAN **RTL8111H** (đã đặt `layout-id` / `alcid=11`; nếu không có tiếng thử `alcid=1`, `5`, `7` trong `boot-args`).

## Cấu trúc

- `EFI/` — bootloader, `config.plist`, drivers, Resources, **Kexts** (đã tải qua script).
- `EFI/OC/ACPI/` — **bạn phải thêm file `.aml`** (không có trong repo). Xem `EFI/OC/ACPI/README.txt`.
- `scripts/download_deps.sh` — tải OpenCore RELEASE + kext đúng phiên bản.
- `scripts/build_opencore_config.py` — tạo lại `config.plist` từ `_Sample.plist` của OpenCorePkg (cần file `_Sample.plist` trong thư mục gốc).

## Chuẩn bị ACPI (bắt buộc trước khi boot)

Trên Windows, dùng **SSDTTime** để sinh và copy vào `EFI/OC/ACPI/`:

1. `SSDT-AWAC-DISABLE.aml`
2. `SSDT-EC-USBX-DESKTOP.aml`
3. `SSDT-PLUG-_SB.PR00.aml`

Tên file phải khớp mục **ACPI → Add** trong `config.plist`.

## SMBIOS (bắt buộc)

Trong `config.plist` hiện là giá trị **giả** để máy boot installer. Trước khi đăng nhập iCloud / dùng lâu dài:

1. Dùng **GenSMBIOS** (CorpNewt) với model **`iMac19,2`**.
2. Điền **MLB**, **SystemSerialNumber**, **SystemUUID**, **ROM** (MAC onboard 6 byte) vào **PlatformInfo → Generic**.

## Cài đặt / cập nhật binary

```bash
./scripts/download_deps.sh
python3 scripts/build_opencore_config.py   # cần _Sample.plist (từ Docs/Sample.plist của OpenCorePkg)
```

`_Sample.plist`: tải từ repo OpenCorePkg (`Docs/Sample.plist`), đặt cạnh `README.md`.

### Driver trên đĩa vs. driver thật sự chạy

Gói OpenCore mang hàng chục file `.efi` (Virtio, mạng, v.v.). **OpenCore chỉ nạp** những mục có `UEFI → Drivers → Enabled = true` trong `config.plist`. Bản build mặc định của repo này **chỉ copy 4 file** khớp cấu hình: `OpenRuntime.efi`, `OpenHfsPlus.efi`, `OpenCanopy.efi`, `ResetNvramEntry.efi`, cùng `OpenShell.efi` trong `Tools/`. Nếu cần thử thêm driver (ví dụ `NvmExpressDxe.efi` khi UEFI không thấy ổ), bật trong `config.plist` rồi chép file từ bộ cài OpenCore, hoặc chạy `COPY_ALL_OC_DRIVERS=1 ./scripts/download_deps.sh` để lấy cả thư mục driver gốc.

## BIOS (gợi ý)

- **AHCI**, **UEFI only** (CSM/Legacy off nếu boot ổn định).
- **Disable**: Secure Boot, Fast Boot, VT-d (hoặc giữ VT-d và dùng `DisableIoMapper=true` trong config — đã bật).
- **Above 4G Decoding**: **Enabled** (thường cần cho GPU AMD).
- **Primary Display**: **PCIe** (card rời).

## Boot-args chính

`agdpmod=pikera` — cho Navi (RX 5500 XT). Sau khi cài xong có thể bỏ `-v`.

## Gỡ lỗi nhanh

- **Đen màn sau logo**: thử **Booter → Quirks**: `SetupVirtualMap` đảo true/false; hoặc bật `RebuildAppleMemoryMap` + `SyncRuntimePermissions` (đọc Dortania cho main Intel).
- **Không có tiếng**: đổi `alcid` hoặc path audio trong AppleALC layout table cho ALC887.
- **USB lệch**: sau khi vào macOS, map USB (USBToolBox / USBPorts).

## Pháp lý

macOS chỉ được cài trên phần cứng Apple theo điều khoản Apple. Chỉ dùng trong phạm vi cho phép.

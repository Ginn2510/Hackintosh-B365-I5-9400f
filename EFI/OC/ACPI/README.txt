Đặt các file .aml đã build tại đây (cùng thư mục với SSDT được tham chiếu trong config.plist).

Cách chuẩn (Windows):
1. SSDTTime: https://github.com/corpnewt/SSDTTime — dump ACPI từ máy của bạn.
2. Trong SSDTTime:
   - Fix AWAC → SSDT-AWAC-DISABLE.aml
   - Fake EC → Desktop → SSDT-EC-USBX-DESKTOP.aml
   - Plug In → Coffee Lake → thường là SSDT-PLUG-_SB.PR00.aml

Tên file phải khớp ACPI → Add trong config.plist (hoặc đổi tên file / sửa plist).

Nếu lỗi RTC/ACPI với AWAC: thử tắt SSDT-AWAC-DISABLE.aml (Enabled = false) trong config.

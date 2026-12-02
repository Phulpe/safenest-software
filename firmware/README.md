# Firmware thu CSI

Giai đoạn đầu dùng nguyên ví dụ của Espressif, không tự viết firmware.

1. Cài ESP-IDF 5.4 trở lên (ESP-IDF Tools Installer trên Windows).
2. Lấy mã: `git clone https://github.com/espressif/esp-csi.git`
3. Chọn ví dụ nhận CSI từ router (thư mục `examples/get-started/csi_recv_router`; kiểm tra lại tên trong bản esp-csi bạn tải).
4. `idf.py set-target esp32s3`, `idf.py menuconfig` để điền SSID/mật khẩu router thử nghiệm, rồi `idf.py build flash monitor`.
5. Thấy các dòng bắt đầu bằng `CSI_DATA` trên màn hình là đạt. Thoát monitor rồi dùng `tools/csi_logger.py`.

Ghi lại vào `data/sessions.csv`: model router, kênh Wi-Fi, vị trí đặt nút. Không đổi cấu hình router giữa các lần đo.
Mật khẩu Wi-Fi chỉ nhập trong menuconfig trên máy, không commit file `sdkconfig` có mật khẩu.

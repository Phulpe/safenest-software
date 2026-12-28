# Firmware thu CSI

> Firmware của đội do Khang viết, ở [safenest-firmware](https://github.com/Vuduykhang2306/safenest-firmware). Trang này chỉ hướng dẫn thu **CSI thô** bằng ví dụ của Espressif, dùng cho `demo/`, `tools/` và `ml/` trong repo này.

Có hai cách thu CSI thô.

## Cách A: Arduino IDE (máy `D:\P-Inno2027`, cài 28/12/2026)

Arduino IDE 2.3.11, gói bo `esp32` 4.0.0 của Espressif, dữ liệu nằm ở `D:\Arduino15`. Gói này **đã bật sẵn CSI** (`CONFIG_ESP_WIFI_CSI_ENABLED=y`), nên gọi được `esp_wifi_set_csi_rx_cb` và `esp_wifi_set_csi` ngay trong sketch.

Mạch: **ESP32-S3-DevKitC-1 N16R8** (16 MB flash QIO, 8 MB PSRAM octal). Trong Arduino IDE chọn **Tools → Board → esp32 → ESP32S3 Dev Module**, rồi chỉnh các mục sau:

| Mục trong Tools | Chọn | Vì sao |
|---|---|---|
| Flash Size | **16MB (128Mb)** | Đúng chip N16. Để mặc định 4MB thì mất 12 MB |
| Flash Mode | **QIO 80MHz** | Flash của N16R8 là loại quad. Không chọn OPI, vì OPI chỉ dành cho bản flash octal (ví dụ N32R8V) |
| PSRAM | **OPI PSRAM** | Chữ R8 là 8 MB PSRAM octal. Chọn sai loại thì không dùng được PSRAM. Khi chạy, kiểm tra `ESP.getPsramSize()` phải ra khoảng 8 MB |
| Partition Scheme | **16M Flash (3MB APP/9.9MB FATFS)** | Vùng ứng dụng 3 MB, có hai khe để cập nhật OTA về sau, còn chỗ ghi nhật ký vào FATFS |
| CPU Frequency | **240MHz (WiFi)** | Xử lý khoảng 100 gói CSI mỗi giây. Nút cắm điện nên không cần tiết kiệm |
| USB CDC On Boot | **Disabled** | `Serial` đi ra cổng USB "COM" (cổng UART, qua chip cầu USB), đúng cổng mà bản vẽ và `demo/` dùng |
| USB Mode | Hardware CDC and JTAG (mặc định) | Để nguyên |
| Upload Mode | UART0 / Hardware CDC (mặc định) | Nạp qua cùng cổng COM |
| Upload Speed | **921600** | Nạp nhanh. Nếu nạp lỗi thì hạ xuống 460800 hoặc 115200 |
| Core Debug Level | **None** | Không để dòng log của lõi Arduino chen vào các dòng `CSI_DATA` / `DOOR` mà laptop đọc |
| Arduino Runs On / Events Run On | Core 1 (mặc định) | Wi-Fi chạy ở core 0, chương trình chạy ở core 1, không tranh nhau |
| Erase All Flash Before Sketch Upload | Disabled. **Enabled cho lần nạp đầu** | Lần đầu xóa sạch firmware cũ. Các lần sau giữ lại cài đặt đã lưu |
| JTAG Adapter, Zigbee, MSC, DFU | Để mặc định (tắt) | Dự án không dùng |

Trong sketch: `Serial.begin(921600);` cho khớp với `demo/app.py` (`--baud 921600`) và bản vẽ trang 7.

Viết tắt cho arduino-cli (đã biên dịch thử 28/12 một sketch có gọi các hàm CSI: dùng 920 KB, tức 29% của 3 MB):

```
esp32:esp32:esp32s3:FlashSize=16M,PartitionScheme=app3M_fat9M_16MB,PSRAM=opi,FlashMode=qio,CDCOnBoot=default,USBMode=hwcdc,UploadMode=default,CPUFreq=240,UploadSpeed=921600,DebugLevel=none,EraseFlash=none
```

Lưu ý về chân GPIO:
- Với PSRAM octal, chân **GPIO35, 36, 37** bị PSRAM chiếm, không dùng được.
- Không dùng GPIO19/20 (USB) và GPIO43/44 (UART0, cổng COM).
- Bản vẽ dùng GPIO4 cho cảm biến cửa và GPIO5 cho còi. Hai chân này dùng được.

Giới hạn khi dùng Arduino: bản vẽ dựa vào `esp-radar` và `esp_wifi_sensing` (ra `ACTIVE` / `INACTIVE`). Đó là thành phần của ESP-IDF, không có sẵn trong Arduino. Đi đường Arduino thì phải tự in CSI thô (`CSI_DATA`) để `demo/` xử lý trên laptop, hoặc tự chuyển phần tính toán đó sang.

## Cách B: ESP-IDF (máy cũ)

Giai đoạn đầu dùng nguyên ví dụ của Espressif, không tự viết firmware. Máy `D:\P-Inno2027` chưa cài ESP-IDF.

**Trên laptop cũ đã cài sẵn** (23/12/2026): ESP-IDF v5.4.5 và esp-csi nằm trong `E:\P-Innovation-2027\esp`. Mở `mo-esp-idf.cmd` trong thư mục đó, rồi chạy `idf.py menuconfig` để điền Wi-Fi và `idf.py -p COM5 flash monitor` để nạp. Bỏ qua bước 1, 2 và `set-target` bên dưới.

1. Cài ESP-IDF 5.4 trở lên (ESP-IDF Tools Installer trên Windows).
2. Lấy mã: `git clone https://github.com/espressif/esp-csi.git`
3. Chọn ví dụ nhận CSI từ router (thư mục `examples/get-started/csi_recv_router`; kiểm tra lại tên trong bản esp-csi bạn tải).
4. `idf.py set-target esp32s3`, `idf.py menuconfig` để điền SSID/mật khẩu router thử nghiệm, rồi `idf.py build flash monitor`.
5. Thấy các dòng bắt đầu bằng `CSI_DATA` trên màn hình là đạt. Thoát monitor rồi dùng `tools/csi_logger.py`.

Ghi lại vào `data/sessions.csv`: model router, kênh Wi-Fi, vị trí đặt nút. Không đổi cấu hình router giữa các lần đo.
Mật khẩu Wi-Fi chỉ nhập trong menuconfig trên máy, không commit file `sdkconfig` có mật khẩu.

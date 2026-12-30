# Thiết bị Wi-Fi khác trong nhà có làm SafeNest tưởng là có cử động không

**Ngày:** 30/12/2026 · **Người viết:** Claude · **Người phụ trách:** Phulpe · **Trạng thái:** nghiên cứu tài liệu và đọc code, **chưa đo**.

Liên quan: `docs/nghien-cuu-repo-ai.md` (mục 1, điểm 6), `docs/nghien-cuu-y-sinh.md`, `docs/viec-can-lam-do-csi.md`.

> **Cập nhật 30/12/2026:** đội chuyển sang hai router (`docs/hai-router.md`). Router cũ chỉ phát sóng đo, điện thoại và TV dùng router nhà. Cách này nhắm vào nguồn nhiễu số 1 trong bảng ở mục 2. Phân tích dưới đây viết cho trường hợp dùng chung một router, và là lý do để đổi. Hiệu quả chưa đo.

## Trả lời ngắn

**Có thể, và đây là một trong hai rủi ro lớn nhất chưa đo của SafeNest.** Rủi ro còn lại là người nằm im ngoài đường sóng.

Sóng của điện thoại hay TV không "trộn" vào phép đo nếu firmware chỉ nhận gói từ router. Cử động giả đến từ đường gián tiếp:
1. Khi mạng bận, **router đổi cách phát** (tốc độ, công suất, ăng-ten). Biên độ CSI nhảy dù không ai cử động.
2. **Bộ tự chỉnh độ khuếch đại (AGC) của ESP32** đổi mức khuếch đại, làm biên độ nhảy cả loạt.
3. Mạng bận làm **mất gói và gói đến không đều**. Việc này không tạo cử động giả, nhưng làm hệ thống mù trong lúc đó.

Với SafeNest, lỗi này nguy hiểm theo đúng hướng xấu: cử động giả **đặt lại đồng hồ nằm im**, nên người ngã có thể không được báo. Hệ thống chống trộm thì ngược lại, cử động giả chỉ gây báo nhầm.

Chưa có số đo của SafeNest. Mọi đánh giá dưới đây dựa trên tài liệu và dự án của người khác.

## 1. Bằng chứng hiện có

| Nguồn | Nói gì | Độ tin |
|---|---|---|
| [AndrewDemsDS/esp32-wifi-csi-presence](https://github.com/AndrewDemsDS/esp32-wifi-csi-presence), `presence/RECORDING.md` | ESP32-S3, nguồn phát là hotspot laptop. Phòng trống được đọc đúng 79% thời gian khi laptop rảnh, chỉ **9%** khi laptop dùng mạng nhiều | Một lần đo ở nhà, một người. Đúng chip của đội |
| [Tài liệu ESPectre trên ESPHome](https://esphome.io/components/espectre/) | Chỉ gửi UDP (không có gói trả lời) có thể làm điểm phát đổi cách phát và **báo cử động trong phòng trống**. Gói broadcast cho CSI không tin cậy. Cần ít nhất 70% khe thời gian có CSI | Tài liệu chính thức của dự án lớn (10.100 sao) |
| [Origin, triển khai trên hàng triệu thiết bị (arXiv 2506.04322)](https://arxiv.org/html/2506.04322) | Ở 100 gói/giây, tác giả nói nhiễu "không đáng kể". Khi xem video nặng, tốc độ gói thực giảm khoảng 25% (họ đo ở mức 1.200–1.300 gói/giây). Báo nhầm lớn nhất đến từ vật không phải người: thú cưng, robot hút bụi, quạt quay chiếm **63,1%** số lần phát hiện | Triển khai thật, quy mô rất lớn. Chip và router khác ESP32 |
| [Nhận dạng cử động khi lưu lượng thay đổi (arXiv 2605.08308)](https://arxiv.org/html/2605.08308) | Đo lưu lượng thật: xem video 1–352 gói/giây, trung bình 67; lướt web khoảng 27; máy rảnh khoảng 10. Gói đến không đều do cơ chế tranh kênh. Model huấn luyện ở 600 Hz tụt từ 93,6% xuống 55,1% khi chỉ còn 5 Hz | Router ASUS và card Intel, không phải ESP32. Bài nói về mất mẫu, không nói về cử động giả |
| [Espressif `esp_csi_gain_ctrl`](https://components.espressif.com/components/espressif/esp_csi_gain_ctrl/versions/0.1.5/readme) | Espressif làm riêng một thành phần để bù thay đổi AGC và độ lợi FFT trong CSI, chạy trên ESP32-S3. Cần ESP-IDF ≥ 4.4.1 | Chứng tỏ AGC làm sai biên độ là vấn đề có thật, đủ để hãng phải xử lý |

**Chưa tìm thấy nghiên cứu có kiểm soát** đo riêng việc router đổi tốc độ phát gây ra bao nhiêu cử động giả trên ESP32. Đội phải tự đo.

## 2. Từng nguồn gây nhiễu, ảnh hưởng tới SafeNest

| # | Nguồn | Cơ chế | Hậu quả với SafeNest | Mức rủi ro |
|---|---|---|---|---|
| 1 | Điện thoại, TV, laptop dùng mạng qua **chính router nhà** | Router bận, đổi tốc độ, công suất hoặc ăng-ten khi phát gói trả lời cho ESP32 | Biên độ nhảy → tưởng cử động → **đồng hồ nằm im bị đặt lại** | **Cao.** Có bằng chứng trên ESP32-S3 (79% → 9%) |
| 2 | Thiết bị phát mạnh **đặt sát nút ESP32** (điện thoại để cạnh bồn rửa) | AGC của ESP32 đổi mức khuếch đại | Biên độ cả loạt sóng mang con nhảy cùng lúc | Trung bình. `demo/engine.py` và `ml/breathing.py` đã chia mỗi gói cho mức trung bình, nên giảm được phần lớn. Chưa đo |
| 3 | Thiết bị trong nhà và **router hàng xóm cùng kênh** | Tranh kênh: gói đến chậm, mất gói, khoảng cách giữa các gói không đều | Hệ thống mù. Nếu xử lý sai, mất gói bị coi là "im" | Trung bình. Xem mục 3 |
| 4 | Thiết bị khác phát gói mà nút thu vẫn nhận | Nếu firmware không lọc theo địa chỉ MAC của router, CSI từ nhiều nguồn bị trộn | Biên độ thay đổi liên tục vì đổi nguồn → cử động giả | Thấp. Firmware của Khang đã chỉ theo dõi router đang kết nối (`theo_router` trong `cam_bien.c`, đọc ngày 30/12/2026) |
| 5 | Router **tự đổi kênh** hoặc khởi động lại | Kênh mới, đường sóng khác hẳn | Ngưỡng hiệu chuẩn cũ sai | Trung bình. Cần phát hiện và hiệu chuẩn lại |
| 6 | Lò vi sóng, loa Bluetooth (dải 2,4 GHz) | Nhiễu vô tuyến không phải Wi-Fi | Mất gói hoặc CSI lỗi trong lúc dùng | Thấp đến trung bình. Kiến thức chung về dải 2,4 GHz, chưa có nguồn đo cho ESP32 |
| 7 | Vật chuyển động thật: quạt, rèm, máy giặt, thú cưng, robot hút bụi | Không phải nhiễu sóng, CSI thay đổi thật | Cử động giả. Đã ghi trong `docs/nghien-cuu-y-sinh.md` | Cao, đặc biệt quạt trong nhà vệ sinh |

## 3. Điểm yếu tìm thấy trong code hiện tại

**`demo/engine.py` dừng đồng hồ khi mất tín hiệu, nhưng không giới hạn thời gian dừng.**

Trong `Engine.tick()`, khi `self.signal` là sai, chương trình gọi `self.monitor.pause(dt)`. Đây là lựa chọn đúng: không có dữ liệu thì không được kết luận "bất động". Nhưng nếu router bận khiến tín hiệu mất đi mất lại liên tục, đồng hồ nằm im có thể bị dừng mãi và **cảnh báo không bao giờ đến**.

Đề xuất: khi cửa báo có người trong phòng mà hệ thống "không biết" quá một khoảng thời gian (đội chọn con số), thì báo cho người nhà rằng SafeNest đang không theo dõi được phòng đó. Như vậy hệ thống không im lặng khi bị mù.

**`tools/csi_logger.py` giữ nguyên dòng `CSI_DATA` gốc.** Nếu firmware in theo mẫu của esp-csi, dòng này đã có RSSI, tốc độ, MCS, độ rộng kênh, mức nhiễu nền và kênh. Đây là điều tốt: khi phân tích có thể kiểm tra cử động giả có trùng lúc router đổi MCS hay không. Cần xem firmware của Khang có in các trường này không.

## 4. Cách giảm rủi ro

Theo thứ tự từ rẻ đến tốn công:

1. **Chỉ nhận gói từ router.** Lọc theo `WiFi.BSSID()` trong callback CSI, như `main.cpp` của AndrewDemsDS làm.
2. **Ping router đều đặn bằng ICMP**, nhắm khoảng 100 gói/giây như `viec-can-lam-do-csi.md`. Không dùng UDP một chiều hay broadcast, vì cả ESPectre lẫn bài hướng dẫn ESP32 đều cảnh báo cách đó làm router đổi cách phát.
3. **Ghi và kiểm tra MCS, tốc độ, RSSI của từng gói.** Cửa sổ nào có MCS hoặc độ rộng kênh đổi thì đánh dấu "không tin", không dùng để đặt lại đồng hồ nằm im. Đây là cách trực tiếp nhất để tách "router đổi cách phát" khỏi "người cử động".
4. **Phân biệt bước nhảy với cử động.** Router đổi cách phát tạo một bước nhảy rồi đứng yên. Người cử động tạo dao động kéo dài. Lọc Hampel (xem mục 3 về wifi-ghost trong `nghien-cuu-repo-ai.md`) và yêu cầu vượt ngưỡng nhiều cửa sổ liên tiếp (`motion_hold_s` đã có) giúp bỏ bước nhảy đơn lẻ.
5. **Giữ việc chia mỗi gói cho mức trung bình** (đã có) để giảm ảnh hưởng AGC. Nếu đi đường ESP-IDF thì thử thêm `esp_csi_gain_ctrl`. Trang của Espressif không nói gì về Arduino.
6. **Giới hạn thời gian "không biết"** như mục 3.
7. **Phát hiện router đổi kênh hoặc khởi động lại**, rồi hiệu chuẩn lại khi cửa báo phòng trống.
8. **Hướng dẫn lắp đặt:** nút ESP32 không đặt sát chỗ hay để điện thoại. Router đặt sao cho RSSI ở nút khoảng −40 đến −70 dBm (khoảng ESPectre khuyên).

Một phương án nữa đã có trong `docs/battery-and-power-outage.md`: dùng một mạch ESP32 làm nguồn phát riêng, phát đều, không chở lưu lượng của gia đình. Phương án này cũng tránh được nguồn số 1. Đội chọn router cũ làm nguồn phát riêng (30/12/2026), mạch phát riêng là dự phòng.

## 5. Phải đo gì

Thêm vào `docs/viec-can-lam-do-csi.md`. Mỗi kịch bản giữ nguyên vị trí router và nút, ghi nhãn `nhieu` kèm `--note`.

| Mã | Kịch bản | Phòng | Đo gì |
|---|---|---|---|
| L0 | Router rảnh, chỉ có ESP32 | trống | Mức nền để so |
| L1 | Một điện thoại ngoài phòng xem video 1080p qua router | trống | % thời gian bị đọc là cử động, tốc độ gói, số lần MCS đổi |
| L2 | Laptop tải file lớn qua router | trống | Như L1 |
| L3 | Điện thoại đang xem video **đặt sát nút ESP32** | trống | Như L1, thêm RSSI và biên độ trung bình (dấu hiệu AGC) |
| L4 | Lò vi sóng chạy (nếu nhà có) | trống | Mất gói, cử động giả |
| L5 | Khởi động lại router, hoặc đổi kênh | trống | Hệ thống có nhận ra không, mất bao lâu để chạy lại |
| L6 | Người nằm im + điện thoại ngoài phòng xem video | `nam_yen` | **Kịch bản quyết định:** đồng hồ nằm im có đạt ngưỡng và báo đúng hạn không |

Kịch bản so sánh một router với hai router nằm ở mục 9 của `hai-router.md`.

Nếu L1 hoặc L6 cho thấy lưu lượng mạng thường xuyên đặt lại đồng hồ nằm im, thì phải làm các cách ở mục 4 trước khi tiếp tục. Nếu vẫn không được, đó là bằng chứng để đội cân nhắc lại nguồn phát.

## Nguồn

- AndrewDemsDS, recording checklist: https://github.com/AndrewDemsDS/esp32-wifi-csi-presence/blob/main/presence/RECORDING.md
- ESPectre trên ESPHome: https://esphome.io/components/espectre/
- Origin, Scaling WiFi Sensing (arXiv 2506.04322): https://arxiv.org/html/2506.04322
- Practical Wi-Fi-based Motion Recognition Under Variable Traffic Patterns (arXiv 2605.08308): https://arxiv.org/html/2605.08308
- Espressif esp_csi_gain_ctrl: https://components.espressif.com/components/espressif/esp_csi_gain_ctrl/versions/0.1.5/readme
- Hướng dẫn ESP32 CSI phát hiện cử động (PCBGOGO): https://www.pcbgogo.com/Article/esp32-csi-wifi-motion-detection.html
- Espressif ESP-CSI (chế độ ping router): https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/solution-introduction/esp-csi/esp-csi-solution.html
- Diễn đàn ESP32 về AGC và CSI: https://esp32.com/viewtopic.php?p=112486

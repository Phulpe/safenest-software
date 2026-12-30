# Nghiên cứu: repo mã nguồn mở có model AI dùng được cho SafeNest

**Ngày:** 30/12/2026 · **Người viết:** Claude · **Người phụ trách:** Phulpe · **Trạng thái:** nghiên cứu tài liệu. Đã đọc code của repo ở mục 1 và 3, chưa chạy thử repo nào.

Tài liệu này bổ sung `docs/nghien-cuu-model.md` (chọn model) bằng danh sách repo cụ thể trên GitHub và Hugging Face. Mọi con số độ chính xác dưới đây do tác giả repo tự báo, đo ở phòng của họ. **Không phải số đo của SafeNest**, không đưa vào slide như độ chính xác sản phẩm.

Số sao, giấy phép và nội dung repo lấy ngày 30/12/2026. Chưa xem được ngày commit cuối của repo nào.

## Tóm tắt

| Ưu tiên | Repo | Có gì dùng được | Giấy phép | Dùng thế nào |
|---|---|---|---|---|
| 1 | [AndrewDemsDS/esp32-wifi-csi-presence](https://github.com/AndrewDemsDS/esp32-wifi-csi-presence) | Random Forest 3 lớp TRỐNG / IM / CỬ ĐỘNG chạy trên ESP32-S3, kèm 62 phút CSI thật có nhãn | MIT, cả dữ liệu | Thử code SafeNest trên dữ liệu của họ. Mẫu cho bậc 1 của lộ trình |
| 2 | [francescopace/espectre](https://github.com/francescopace/espectre) | Mạng MLP nhỏ phân IDLE / MOTION, có sẵn trọng số, chạy trên ESP32-S3 | GPLv3, có giấy phép thương mại riêng | Tham khảo 8 đặc trưng và cách huấn luyện. Không chép code vào sản phẩm đóng |
| 3 | [heyfinal/wifi-ghost](https://github.com/heyfinal/wifi-ghost) | Không học máy. Ngưỡng tự thích nghi + dò nhịp thở bằng FFT, viết cho chống trộm | MIT | Chỉ lấy lọc Hampel. Bộ dò nhịp thở của SafeNest đã tốt hơn |
| 4 | [WiFall](https://huggingface.co/datasets/RS2002/WiFall) + [RS2002/KNN-MMD](https://github.com/RS2002/KNN-MMD) | Bộ dữ liệu ngã thu bằng ESP32-S3, 10 người, kèm code huấn luyện | Không có file giấy phép | Chỉ để thử nghiệm và học. Không dùng cho sản phẩm khi chưa hỏi tác giả |
| 5 | [espressif/esp-csi](https://github.com/espressif/esp-csi) | Ví dụ thu CSI, bộ dò ACTIVE / INACTIVE theo ngưỡng | Apache-2.0 | Đang dùng để thu CSI. Không có model học máy |
| Thấp | [SenseFi](https://github.com/xyanchen/WiFi-CSI-Sensing-Benchmark), [CSI-Bench](https://github.com/Jenny-Zhu/CSI-Bench-Real-WiFi-Sensing-Benchmark) | Bộ so sánh nhiều mạng học sâu | MIT; CSI-Bench mâu thuẫn giấy phép | Chỉ để đọc. Dữ liệu không phải ESP32, model quá lớn |
| Không dùng | [ruvnet/RuView](https://github.com/ruvnet/RuView) | Tuyên bố nhiều, phần lớn chưa chạy thật | MIT | Giữ quyết định cũ trong `docs/nhan-dien-nguoi.md` |

Kết luận chính: **không có repo nào cho sẵn model "phát hiện người nằm im bất thường" dùng ngay được.** Các repo hữu ích nhất cho SafeNest là repo nhỏ, dùng đặc trưng tự tính và model nhẹ. Điều này khớp lộ trình đã đề xuất: ngưỡng trước, Random Forest sau khi có dữ liệu thật.

## 1. AndrewDemsDS/esp32-wifi-csi-presence

Đã đọc code ngày 30/12/2026: `README.md`, `data/README.md`, `tools/presence_features.py`, `tools/presence_train.py`, `presence/include/csi_features.h`, `presence/src/main.cpp`, `presence/RECORDING.md`, `tools/presence_numbers.py`, `report/report.typ`, `results/numbers.json`, vài dòng đầu của `s01_home.csv`. Repo tạo ngày 24/11/2026, lần đẩy cuối 02/12/2026.

### Repo làm gì

- **Thu CSI:** ESP32-S3 (LilyGO T-Beam Supreme) ping hotspot của laptop 20 lần mỗi giây, 2,4 GHz, kênh 20 MHz. Mỗi gói trả về 64 biên độ sóng mang con. Laptop và mạch cách nhau 2–3 m, cao ngang mặt bàn.
- **Đặc trưng:** cửa sổ 20 gói (khoảng 1 giây), trượt 10 gói. Gọi `m[t]` là trung bình 64 biên độ của gói t.

  | Đặc trưng | Cách tính |
  |---|---|
  | `f0_motion` | độ lệch chuẩn của `m[t]` trong cửa sổ |
  | `f1_sc_std` | độ lệch chuẩn theo thời gian của từng sóng mang con, rồi lấy trung bình |
  | `f2_rssi_std` | độ lệch chuẩn của RSSI |
  | `f3_jump` | trung bình của \|m[t] − m[t−1]\| |

  Code Python và code C trên mạch tính giống hệt nhau, có bài kiểm tra so khớp.
- **Model:** Random Forest 10 cây, sâu 3. emlearn chuyển thành các lệnh if/else trong file C. Màn hình hiện lớp xuất hiện nhiều nhất trong 9 lần đoán gần nhất (4,5 giây).
- **Cách đánh giá:** chia train/test theo **phiên**, không chia ngẫu nhiên theo cửa sổ, vì các cửa sổ chồng nhau. Có thêm bỏ-một-phiên. Bỏ 8 giây đầu và 3 giây cuối mỗi khối nhãn vì lúc đó người còn đang ngồi xuống hay đi ra.
- **Dữ liệu:** 21 bản ghi, khoảng 62 phút, **một người**, ba phòng, có cả 3 phòng thử nghiệm riêng. Định dạng CSV: `t_ms, rssi, label, a0…a63`. Giấy phép MIT cho cả dữ liệu.

### Kết quả tác giả báo (`results/numbers.json`)

| Phép thử | Độ chính xác |
|---|---|
| 3 phiên giữ lại, từng lần đoán | 0,81 |
| Như trên, sau khi bỏ phiếu 9 lần | 0,91 |
| Bỏ-một-phiên, sau khi bỏ phiếu | 0,81 |
| Phòng chưa học (phòng 2), sau khi bỏ phiếu | 0,81 |

Sáu model đều cho kết quả bỏ-một-phiên trong khoảng 0,77–0,80: cây sâu 2 là 0,78, Random Forest 0,77, SVM 0,80, k-NN 0,77. Đổi model gần như không giúp. Giới hạn nằm ở đặc trưng và tín hiệu.

### Những điểm quan trọng cho SafeNest

Đây là phần đáng giá nhất của repo. Các con số nằm trong `numbers.json` nhưng README không nhấn mạnh.

1. **Người ngồi im ngoài đường sóng bị đọc là phòng trống.** File `s18_still_behind.csv`: một người ngồi im cách mạch khoảng 2 m, phía sau, ngoài đường thẳng nối laptop và mạch. Màn hình báo TRỐNG **95%** thời gian. Với SafeNest, người ngã nằm dưới sàn có thể nằm ngoài đường sóng. Nếu chỉ dùng CSI, hệ thống sẽ tưởng người đó đã ra khỏi phòng.
2. **Phòng trống bị đọc là có người khi tín hiệu yếu.** Trên 3 phiên giữ lại, 87 trong 308 cửa sổ TRỐNG bị đọc thành IM. Độ ồn của phòng trống tương quan với RSSI, hệ số −0,69: tín hiệu càng yếu, phòng trống càng "ồn".
3. **Người đi ngoài hành lang làm phòng trống trông như có người.** Ba bản ghi phòng trống, cửa đóng, có người đi ngoài hành lang: màn hình báo IM 13–24% và CỬ ĐỘNG đến 11% thời gian.
4. **Nhận ra IM kém nhất khi đổi phiên.** Bỏ-một-phiên, độ nhạy lớp IM chỉ 0,65. Trong khi đó CỬ ĐỘNG đạt 0,95.
5. **"IM" ở đây là ngồi hoặc đứng gần đường sóng, cao ngang bàn.** Repo không có tư thế nằm dưới sàn, chưa ai đo trường hợp này.
6. **Lưu lượng mạng của chính điểm phát làm phòng trống trông như có người.** `presence/RECORDING.md` ghi một lần đo ở nhà ngày 25/11/2026: phòng trống được đọc đúng là TRỐNG 79% thời gian khi sóng của laptop rảnh, chỉ còn **9%** khi laptop đang dùng mạng nhiều. Đây là một lần đo, không phải thí nghiệm lặp lại. Nhưng với SafeNest, nguồn phát là router của gia đình, nơi TV và điện thoại có thể đang xem video. Đây là rủi ro lớn, phải đo.
7. **Hiệu chuẩn lại bằng một phút phòng trống đã được thử và bị bỏ.** Báo cáo (`report/report.typ`, mục "Why an empty room is hard") viết: trong phòng tín hiệu yếu, cách này đọc đúng phòng trống nhiều hơn nhưng làm giảm CỬ ĐỘNG và giảm điểm chung.
8. **Thêm bộ dữ liệu công khai làm điểm giảm.** Tác giả thử thêm một bộ CSI ESP32 công khai vào dữ liệu huấn luyện, điểm giảm nên bỏ. Khớp với nhận định "CSI phụ thuộc phòng" trong `nghien-cuu-model.md`.
9. **Dây cáp hoặc vật kim loại sát mạch** tự làm biên độ thay đổi và bị đọc là cử động.

Kết luận: repo xác nhận bằng số liệu thật trên ESP32-S3 điều `nghien-cuu-model.md` đã viết. CSI phát hiện cử động tốt, nhưng không đáng tin để biết có người nằm im hay không. **Cảm biến cửa là bắt buộc:** cửa nói "có người vào, chưa ra", khi đó CSI báo TRỐNG phải hiểu là "người đang nằm im ngoài vùng sóng", tức nguy hiểm hơn, không phải an toàn hơn.

### So với code SafeNest

| | AndrewDemsDS | SafeNest hiện tại |
|---|---|---|
| Đặc trưng cử động | 4 đặc trưng, cửa sổ 1 giây | `motion_feature` trong `ml/baseline.py` (hệ số biến thiên trung bình qua sóng mang con), cửa sổ 2 giây. `demo/engine.py` dùng mức cử động theo tứ phân vị, cửa sổ 1,5 giây |
| RSSI | dùng độ lệch chuẩn RSSI làm đặc trưng | chưa dùng |
| Quyết định | Random Forest + bỏ phiếu 9 lần | ngưỡng một chiều từ `best_threshold`, hiệu chuẩn một lần |
| Chia dữ liệu | theo phiên | theo ngày (chặt hơn, đúng hướng) |

### Số liệu của họ tin được đến đâu

Cách đánh giá cẩn thận hơn phần lớn đồ án: chia theo phiên, có bỏ-một-phiên, có phòng chưa học, có hai phép thử ở rìa vùng sóng, mọi con số sinh tự động từ một script (`tools/presence_numbers.py`). Số trên mạch được tính đúng như mạch bỏ phiếu (đa số phiếu cứng), không lấy thẳng `predict()` của scikit-learn. Báo cáo tự nêu giới hạn và nói rõ Random Forest không phải model chính xác nhất.

Nhưng có mấy điểm làm con số đẹp hơn thực tế:
- **0,91 là con số lạc quan nhất.** Ba phiên kiểm tra (s11–s13) thu cùng ngày, cùng phòng với bốn phiên huấn luyện (s08–s10). Con số đáng dùng hơn là **0,81** (bỏ-một-phiên và phòng chưa học).
- **Một người duy nhất**, cũng là người tự bấm nút gán nhãn. Không có người già, không có trẻ em, không có hai người trong phòng.
- **Bỏ 8 giây đầu và 3 giây cuối mỗi khối khi chấm điểm.** Đúng về mặt nhãn, nhưng trên màn hình thật việc chuyển trạng thái chậm hơn con số cho thấy. Tác giả tự ghi điều này.
- **Hai con số lệch nhau cho phép thử ngồi sau mạch:** `RECORDING.md` ghi 92% TRỐNG, `numbers.json` ghi 95%. Có thể do một bản đo trước khi huấn luyện lại model. Kết luận không đổi.
- Repo dùng trợ lý AI để lên kế hoạch và viết nháp code (tác giả ghi trong README). Không ảnh hưởng số liệu, nhưng nên biết khi trích.

### Dữ liệu của họ dùng được cho SafeNest đến đâu

| Điểm | Dữ liệu AndrewDemsDS | SafeNest cần |
|---|---|---|
| Chip | ESP32-S3 | ESP32-S3 DevKitC-1 N16R8. Cùng chip, khác ăng-ten và bo mạch |
| Nguồn phát | hotspot laptop, mạch ping 20 lần/giây | router nhà. Cách ping cổng mạng giống ví dụ `csi_recv_router` |
| Tốc độ | khoảng 19 gói/giây | `viec-can-lam-do-csi.md` nhắm khoảng 100 gói/giây |
| Biên độ | số nguyên làm tròn xuống, phần lớn dưới 40 (dòng mẫu: 4–19). Chỉ có L-LTF, 52 sóng mang con có số. Không có pha | `csi_logger.py` ghi CSI thô |
| Nhãn | TRỐNG / IM (ngồi, đứng) / CỬ ĐỘNG | `phong_trong`, `ngoi_yen`, `dung_yen`, `di_lai` khớp được. **Không có `nam_yen`**, không có ngã, không có quạt hay nước chảy |
| Độ dài khối | 60 giây mỗi nhãn | `breathing.py` cần cửa sổ ≥ 20 giây, `baseline.py --feature breath` mặc định 30 giây: đủ |

Dùng được để:
- chạy thử toàn bộ đường đi của `ml/baseline.py` trên CSI thật của ESP32-S3, trước khi đội có phiên nào;
- xem đặc trưng `motion` của SafeNest tách TRỐNG với IM tốt hay kém hơn 4 đặc trưng của họ, trên cùng dữ liệu;
- thử `demo/engine.py` có báo nhầm trên ba bản ghi phòng trống có người đi ngoài hành lang không.

Không dùng được để:
- **kết luận về nhịp thở.** Biên độ bị làm tròn thành số nguyên nhỏ, nên dao động do thở (rất nhỏ) có thể mất vì làm tròn. Nếu `breathing.py` không thấy nhịp thở trên dữ liệu này, đó chưa phải bằng chứng là CSI không thấy được nhịp thở. Nếu thấy, cũng chỉ là một người ngồi ngay giữa đường sóng;
- kết luận về nằm im dưới sàn, về ngã, về độ chính xác của SafeNest;
- huấn luyện model cho nhà người dùng. Chính tác giả thấy trộn dữ liệu phòng khác làm điểm giảm.

### Firmware: mẫu Arduino thu CSI trên ESP32-S3

`presence/src/main.cpp` là một sketch Arduino (PlatformIO, `espressif32@6.13.0`) thu CSI chạy được trên ESP32-S3. `docs/viec-can-lam-do-csi.md` đang ghi "đi đường Arduino thì phải tự viết sketch thu CSI". Sketch này cho sẵn các phần cần:
- bật CSI chỉ với L-LTF, tắt bộ lọc kênh (`wifi_csi_config_t`);
- ping cổng mạng 20 lần/giây bằng `esp_ping_new_session` để router luôn gửi gói về;
- **chỉ nhận gói có địa chỉ MAC của điểm phát** (`WiFi.BSSID()`), bỏ gói từ thiết bị khác;
- `WiFi.setSleep(false)` để không mất gói trả lời;
- callback chỉ chép dữ liệu, xử lý trong `loop()`;
- tính đặc trưng và chạy Random Forest trên mạch: 207 µs cho đặc trưng, 2,8 µs cho model, 1,2 kB code (đo trên ESP32-S3 240 MHz).

Lưu ý khi mượn:
- File `board.cpp` (khởi động bo và màn hình) là code bài lab của trường, **không** nằm trong giấy phép MIT. Bo DevKitC-1 của đội không có màn hình nên bỏ phần này.
- Repo dùng lõi Arduino 2.x (ESP-IDF 4.4). Đội dùng gói `esp32` 4.0.0 (ESP-IDF 5.x). Hàm CSI và ping cùng tên nhưng phải biên dịch thử.
- Code của Khang có thể đã làm những việc này. Chỉ nên đưa Khang xem như tài liệu tham khảo, nhất là phần lọc theo MAC.

### Việc nên làm

Theo thứ tự ưu tiên:
1. **Đo thêm hai kịch bản vào `docs/viec-can-lam-do-csi.md`:** "nằm im ngoài đường sóng" và "phòng trống trong khi TV hoặc điện thoại đang xem video qua router". Kịch bản thứ hai có thể làm hỏng cả phương án, nên đo sớm.
2. **Chạy code SafeNest trên dữ liệu của họ.** Cần một bộ đọc nhỏ chuyển CSV của họ sang dạng `ml/baseline.py` đọc được, gán `phong_trong`, `ngoi_yen`, `di_lai` theo nhãn 0, 1, 2. Dữ liệu để trong `data/raw/` (không đưa lên git). Ghi rõ trong mọi kết quả: "dữ liệu của AndrewDemsDS, một người, không phải số đo SafeNest".
3. **Thêm `f2_rssi_std` và `f3_jump`** vào `ml/baseline.py` làm đặc trưng thử, so trên cùng dữ liệu.
4. **Hiệu chuẩn lại khi cửa báo phòng trống:** vẫn đáng thử, vì SafeNest biết chắc lúc nào phòng trống nhờ cảm biến cửa, còn tác giả phải bắt người dùng tự ra khỏi phòng. Nhưng tác giả đã thử và thấy giảm điểm, nên phải đo, không mặc định là tốt hơn.
5. **Đưa Khang xem `main.cpp`**, nhất là phần lọc theo MAC router và ping.
6. emlearn để sau, khi Random Forest đã thắng ngưỡng trên dữ liệu của đội.

Không trích con số 0,81 hay 0,91 như độ chính xác của SafeNest.

## 2. francescopace/espectre

- **Model:** hai bộ dò. Một bộ theo ngưỡng tự hiệu chuẩn. Một bộ "ML" là mạng MLP phân IDLE / MOTION từ 8 đặc trưng về độ nhiễu loạn (turbulence) và hình dạng kênh, ví dụ `turb_iqr_over_mean_aggr`, `turb_autocorr`, `turb_zcr`.
- **Trọng số:** có sẵn trong `src/cpp/core/ml_weights.h` (C++) và `tools/lib/ml_weights.py` (Python). Tài liệu của tác giả nói không còn ghi lại trọng số hiện tại được huấn luyện trên dữ liệu nào, và tập holdout đã bị xem trước nên không phải kiểm tra mù.
- **Phần cứng:** ESP32, S2, S3, C3, C5, C6. Chỉ Wi-Fi 4, 2,4 GHz.
- **Giấy phép:** GPLv3. Muốn dùng trong firmware đóng thì phải mua giấy phép thương mại của tác giả.
- **Mức độ:** 10.100 sao, hơn 1.000 commit, có trong ESPHome chính thức. Đây là dự án cộng đồng lớn và đang hoạt động.

**Hạn chế với SafeNest:** chỉ dò **cử động**, không dò người đứng im. Tài liệu ESPHome của chính dự án nói điều này (đã ghi trong `nghien-cuu-model.md`). Model ML giúp bớt báo nhầm cử động, không giải quyết bài toán nằm im.

**Việc nên làm:** đọc `docs/ML_TRAINING.md` của repo để lấy danh sách 8 đặc trưng và cách chia dữ liệu. Có thể tự viết lại các đặc trưng đó trong `ml/baseline.py` (tự viết theo ý tưởng, không chép code, để tránh ràng buộc GPLv3). Nếu đội chỉ cần demo phỏng vấn thì có thể nạp thẳng ESPectre lên mạch để so với firmware của Khang.

## 3. heyfinal/wifi-ghost

Đã đọc code ngày 30/12/2026: `aggregator/aggregator.py`, `firmware/csi_rx/csi_rx.ino`, `firmware/csi_tx/csi_tx.ino`, `docs/ARCHITECTURE.md`, README. Repo tạo và đẩy một lần duy nhất ngày 13/06/2026, sau đó không cập nhật.

### Repo làm gì

- **Phần cứng:** ESP32-WROOM-32, Arduino. Một mạch phát gói UDP 20 lần mỗi giây để luôn có sóng. Các mạch thu gửi I/Q thô qua UDP về một chương trình Python (`aggregator.py`) chạy trên Mac hoặc Pi.
- **Cử động** (cho mỗi cặp mạch thu × địa chỉ MAC nguồn):
  1. Lấy 12 sóng mang con chọn sẵn (`[12, 14, 16, 18, 20, 24, 28, 36, 40, 44, 48, 52]`, theo ESPectre). Tính độ lệch chuẩn giữa chúng trong mỗi gói, gọi là "turbulence".
  2. Lọc Hampel: giá trị lệch quá 5 lần MAD so với trung vị 7 gói gần nhất thì thay bằng trung vị.
  3. Điểm = độ lệch chuẩn của 100 giá trị turbulence gần nhất.
  4. Hiệu chuẩn **một lần** trong 10 giây đầu: ngưỡng = 1,10 × phân vị 95 của điểm.
  5. Bật CỬ ĐỘNG khi 3 gói liên tiếp vượt ngưỡng, tắt khi 5 gói liên tiếp dưới ngưỡng.
- **Nhịp thở** (mỗi 5 giây): lấy trung bình biên độ của mọi sóng mang con trong 60 giây gần nhất, đưa về lưới 10 Hz, trừ xu hướng bậc hai, nhân cửa sổ Hann, FFT. Đỉnh trong 0,15–0,5 Hz được nhận là nhịp thở nếu biên độ đỉnh lớn hơn 3 lần **trung vị phổ ngoài dải**.
- **Gộp nhiều luồng bằng OR:** mạch thu thấy gói từ mọi thiết bị (router, điện thoại, router hàng xóm). Mỗi nguồn là một luồng có ngưỡng riêng. Một luồng báo cử động là báo.
- **Giấy phép:** MIT. 24 sao, 1 commit, không có bài kiểm tra, không có dữ liệu, không có số đo. Câu "bắt được người lớn ngủ, 14–17 lần thở/phút, qua một bức tường" là tác giả tự kể sau một đêm thử ở nhà mình.

### Đánh giá

**wifi-ghost được viết cho bài toán ngược với SafeNest.** Nó là hệ thống chống trộm: báo động khi **có** cử động. SafeNest báo động khi **không có** cử động. Lỗi nguy hiểm vì vậy cũng ngược nhau:

| Lỗi | Với wifi-ghost | Với SafeNest |
|---|---|---|
| Báo cử động khi không có ai cử động | báo nhầm, phiền | **nguy hiểm:** đồng hồ nằm im bị đặt lại, người ngã không được báo |
| Nhận nhầm dao động là nhịp thở | không sao | **nguy hiểm** nếu dùng nhịp thở để hoãn cảnh báo |

Vì vậy mấy lựa chọn của wifi-ghost không nên chép sang:
- **Gộp OR nhiều luồng** làm tăng khả năng thấy "cử động" ở đâu đó, ví dụ điện thoại của người khác đang di chuyển trong nhà. Với SafeNest, điều này che mất người nằm im.
- **Điều kiện nhịp thở SNR > 3 khá dễ đạt.** Mẫu số là trung vị của cả phổ ngoài dải, gồm phần 0,5–5 Hz gần như phẳng khi phòng yên. Quạt, rèm hoặc nhiễu chậm đều có thể vượt. Tác giả không kiểm tra với quạt hay phòng trống.
- **Hiệu chuẩn một lần lúc khởi động.** Chính tài liệu của họ nói nếu bật máy khi có người đi lại thì ngưỡng sai cho đến lần khởi động lại. Không phù hợp hệ thống chạy 24/7.

### So với code SafeNest

| | wifi-ghost | SafeNest hiện tại |
|---|---|---|
| Nhịp thở | trung bình mọi sóng mang con, rồi FFT | `ml/breathing.py`: chuẩn hóa theo mức trung bình từng gói để bỏ ảnh hưởng AGC, bỏ sóng mang con rỗng, cộng phổ từng sóng mang con |
| Nền để so đỉnh | trung vị phổ ngoài dải | đường thẳng trên thang log-log quanh đỉnh. Có kiểm tra đỉnh có phải sườn của dao động chậm hơn hay không |
| Ngưỡng nhịp thở | SNR > 3, không thử trên dữ liệu nào | `SCORE_THRESHOLD = 15`, thử trên dữ liệu mô phỏng |
| Ngưỡng cử động | 1,10 × phân vị 95, hiệu chuẩn 10 giây | `max(1,6 × trung vị, trung vị + 6 × độ phân tán)`, hiệu chuẩn 15 giây, có cảnh báo khi phòng ồn lúc hiệu chuẩn |
| Lọc giá trị bất thường | lọc Hampel | chưa có |

Bộ dò nhịp thở của SafeNest đã cẩn thận hơn wifi-ghost. Không nên thay bằng cách của họ.

### Việc nên làm

- **Chỉ lấy lọc Hampel** (7 gói, 5 MAD) để bỏ gói lỗi trước khi tính mức cử động trong `demo/engine.py`. Vài dòng numpy, tự viết lại được.
- **Ghi lại ý "mỗi nguồn phát là một luồng riêng".** Vì router nhà là nguồn phát, mạch thu cũng thấy gói từ điện thoại và TV. Nên lọc theo địa chỉ MAC của router, đừng trộn nguồn. Firmware của Khang cần kiểm tra điểm này.
- Không dùng repo này làm bằng chứng: chỉ có một commit và một lời kể.

## 4. Bộ dữ liệu WiFall và code KNN-MMD

- **Dữ liệu:** CSI, RSSI và mốc thời gian thu bằng ESP32-S3, 2,4 GHz, 52 sóng mang con, khoảng 100 Hz. Một phòng họp, một mạch phát và nhiều mạch thu. 10 người làm 5 động tác: ngã, nhảy, ngồi, đứng, đi.
- **Code:** `train_fall.py` dùng UMAP, KNN gán nhãn giả và ResNet với hàm mất mát MMD để chuyển sang môi trường mới. Không có trọng số sẵn, phải tự huấn luyện.
- **Giấy phép:** repo không có file LICENSE. Theo mặc định là chưa được phép dùng lại cho sản phẩm.

**Dùng cho SafeNest thế nào:** dữ liệu ngã thật trên đúng chip là thứ đội khó tự thu. Có thể dùng để thử đặc trưng của `ml/baseline.py` trước khi đội tự đo, và để xem cú ngã hiện ra trên CSI ra sao. Không dùng model huấn luyện trên WiFall cho nhà người dùng: phòng khác thì CSI khác. Muốn dùng trong sản phẩm phải hỏi tác giả.

## 5. Các repo xếp thấp

- **espressif/esp-csi:** Apache-2.0, chạy trên mọi dòng ESP32. Bộ dò trong `esp_wifi_sensing` là máy trạng thái ACTIVE / INACTIVE theo ngưỡng "jitter". Không thấy model học máy.
- **SenseFi (xyanchen/WiFi-CSI-Sensing-Benchmark):** MIT, 654 sao. So sánh MLP, ResNet, LSTM, ViT... trên 4 bộ dữ liệu không phải ESP32. Trọng số nằm ở Google Drive ngoài repo. Chỉ hợp để đọc khi viết phần "đã tìm hiểu học sâu".
- **CSI-Bench:** bộ dữ liệu NeurIPS 2025, 460 giờ, 26 môi trường, có tác vụ phát hiện ngã và nhịp thở. File LICENSE ghi MIT nhưng README ghi CC BY-NC-ND 4.0 (cấm thương mại). Coi như chưa rõ, không dùng cho sản phẩm.
- **RuView:** README tự nhận là bản beta. Nhiều phần được ghi là mô phỏng hoặc chưa kiểm chứng: model RF hợp nhất "SYNTHETIC until real-data validation", runtime ước lượng tư thế là bản giả trả về độ tin cậy 0. Model tư thế đầu tiên đạt PCK@20 = 3,0%, thấp xa mục tiêu 35% của chính họ.

## 6. Học thói quen sinh hoạt

Không tìm thấy repo nào đáng tin cho phần "học thói quen từng nhà". Các bài nghiên cứu dùng cách thống kê đơn giản. Ví dụ, một nghiên cứu ở nhà người cao tuổi sống một mình tại Thụy Điển (JMIR Aging, 2022) báo bất thường khi thời gian một hoạt động lệch quá 2 độ lệch chuẩn so với trung bình, hoặc khi một hoạt động quen thuộc không xảy ra.

Đề xuất: tự viết bằng Python trên nhật ký của hub. Với mỗi phòng và mỗi khung giờ, lưu trung bình và độ lệch chuẩn thời gian ở trong phòng. Cách này dễ giải thích hơn mạng học sâu và không cần dữ liệu lớn.

## Việc cần đội quyết

- Tải dữ liệu của AndrewDemsDS (MIT, khoảng 13 MB) về `data/raw/` để chạy thử `ml/baseline.py` và `ml/breathing.py`?
- Chép ý tưởng đặc trưng của AndrewDemsDS và ESPectre vào `ml/baseline.py` bây giờ, hay chờ có dữ liệu thật?
- Có tải WiFall về máy để thử không? Dữ liệu không đưa lên GitHub vì chưa rõ giấy phép.
- Có nạp ESPectre lên một mạch ESP32-S3 để so với firmware của Khang trước buổi demo không?

## Nguồn

- AndrewDemsDS/esp32-wifi-csi-presence: https://github.com/AndrewDemsDS/esp32-wifi-csi-presence
- ESPectre: https://github.com/francescopace/espectre · https://esphome.io/components/espectre/
- wifi-ghost: https://github.com/heyfinal/wifi-ghost
- WiFall: https://huggingface.co/datasets/RS2002/WiFall · code: https://github.com/RS2002/KNN-MMD
- Espressif esp-csi: https://github.com/espressif/esp-csi
- SenseFi: https://github.com/xyanchen/WiFi-CSI-Sensing-Benchmark · https://arxiv.org/abs/2207.07859
- CSI-Bench: https://github.com/Jenny-Zhu/CSI-Bench-Real-WiFi-Sensing-Benchmark · https://arxiv.org/html/2505.21866v2
- RuView: https://github.com/ruvnet/RuView
- WiSense (PyPI, chưa kiểm tra kỹ): https://pypi.org/project/wisense/
- Phát hiện bất thường thói quen, JMIR Aging 2022: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9039812/

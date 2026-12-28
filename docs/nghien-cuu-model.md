# Nghiên cứu: nên dùng model nào cho SafeNest

**Ngày:** 28/12/2026 · **Người viết:** Claude · **Người phụ trách:** Phulpe · **Trạng thái:** đề xuất, chưa quyết.

Nghiên cứu hai loại model:
- **A.** Model phát hiện từ CSI (sóng Wi-Fi).
- **B.** LLM viết báo cáo tuần trong app.

Các con số dưới đây lấy từ tài liệu và dự án của người khác, **không phải số đo của SafeNest**. Khi phỏng vấn, không được nói các con số này là độ chính xác của sản phẩm.

## Tóm tắt

| | Đề xuất bây giờ | Khi nào nâng cấp | Không nên dùng |
|---|---|---|---|
| **A. Phát hiện từ CSI** | **Chưa dùng model học máy.** Dùng ngưỡng cử động có hiệu chuẩn + cảm biến cửa + máy trạng thái, như bản vẽ | Có dữ liệu thật nhiều ngày, nhiều nhà: thử **Random Forest** trên đặc trưng tự tính, chạy trên laptop | Mạng học sâu lớn, transformer, model huấn luyện sẵn trên bộ dữ liệu công khai |
| **B. Báo cáo tuần** | **Thử song song Gemma 4 E4B và Qwen3.5-4B**, bản lượng tử hóa 4-bit, chạy tại chỗ bằng llama.cpp hoặc Ollama | Nếu hub là laptop có GPU thì có thể dùng bản 8–9B | API đám mây (trái quyết định không dùng bên thứ ba), model hơn 10B trên Raspberry Pi |

## A. Model phát hiện từ CSI

### Tài liệu nói gì

1. **Người nằm hay ngồi im gần như không phân biệt được với phòng trống nếu chỉ nhìn biên độ CSI.** Bài CRONOS nhận thấy biên độ của "phòng trống" và "người đứng che khuất" rất giống nhau. Bài WiFiLeaks thấy người ngồi tác động lên CSI gần như không khác phòng trống.
2. **Chính Espressif nói thuật toán nhận biết có người của họ "chưa tốt"**, nên esp-radar coi "có cử động trong vòng 1 phút" là có người. Nghĩa là `esp_wifi_sensing` (thứ bản vẽ dùng để ra `ACTIVE`/`INACTIVE`) chỉ phát hiện **cử động**, không phát hiện **có người đứng im**. Tài liệu ESPectre cũng nói rõ: phát hiện cử động không cho biết có người đứng im hay không.
3. **Đổi phòng thì độ chính xác giảm mạnh.** Một luận văn thạc sĩ dùng ESP32-S3: thử trên phòng chưa từng học thì đạt 69–96%, tác giả kết luận "không phụ thuộc người nhưng phụ thuộc môi trường". Một dự án khác (ESP32-S3, phân 3 lớp TRỐNG / IM / CỬ ĐỘNG bằng Random Forest chạy trên mạch) đạt khoảng 0,81. Lỗi hay gặp nhất là phòng trống bị đọc thành IM khi tín hiệu yếu.
4. **Nhiều nút chưa chắc tốt hơn.** Một nghiên cứu 2026 với 9 nút ESP32-C3 thấy càng thêm đường truyền thì độ chính xác càng giảm, và một đường đặt đúng chỗ còn tốt hơn cả 72 đường.
5. **Khi ít dữ liệu, Random Forest đủ sức cạnh tranh.** Học sâu chính xác hơn khi có nhiều dữ liệu nhưng tốn công huấn luyện. Chưa có nghiên cứu so sánh cẩn thận khi đổi môi trường.
6. **Nhịp thở là tín hiệu duy nhất cho thấy người đứng im**, nhưng mới được chứng minh trong vài thí nghiệm nhỏ có kiểm soát (ví dụ chỉ 3 lượt thử có người). Quạt và rèm có thể tạo dao động giống nhịp thở.
7. **Chất lượng CSI theo chip** (Espressif xếp hạng): C5 > C6 > C3 ≈ S3 > ESP32. ESP32-S3 dùng được, nhưng không phải tốt nhất.

### Kết luận cho SafeNest

- **Cảm biến cửa trong bản vẽ là đúng hướng.** CSI không đáng tin để biết "có người đứng im". Cửa cho biết có người vào và chưa ra, CSI chỉ cần trả lời "người đó còn cử động không". Bài toán này dễ hơn nhiều và có tài liệu ủng hộ.
- **Model không cần đoán "có người hay không"**, chỉ cần phân biệt "cử động" với "im" trong một phòng đã biết là có người.

### Lộ trình đề xuất

| Bậc | Khi nào | Model | Chạy ở đâu | Ghi chú |
|---|---|---|---|---|
| 0 | Bây giờ, đến Mốc 1 | **Không học máy.** Ngưỡng cử động có hiệu chuẩn (`demo/engine.py` hoặc `esp_wifi_sensing`) + cảm biến cửa + máy trạng thái | Laptop (Python) | Dễ giải thích với giám khảo, dễ chỉnh. Đúng nguyên tắc "đo trước, xây sau" |
| 1 | Có ít nhất vài ngày dữ liệu thật ở 2–3 nhà, đã gán nhãn | **Random Forest** (scikit-learn), đầu vào là đặc trưng cho mỗi cửa sổ 2 giây: hệ số biến thiên biên độ (đặc trưng `motion` hiện có), phương sai giữa các sóng mang con, độ nổi nhịp thở (`breathing.py`), tốc độ gói, RSSI | Laptop | **Chỉ dùng nếu thắng ngưỡng ở bậc 0** trên cùng tập kiểm tra, chia theo ngày rồi bỏ-một-nhà. Model nhỏ, xem được đặc trưng nào quan trọng, chuyển sang C được nếu muốn chạy trên mạch |
| 2 | Chỉ khi Random Forest không đủ **và** có nhiều dữ liệu | CNN 1 chiều nhỏ, lượng tử hóa int8, chạy bằng **ESP-DL** (cần ESP-IDF) hoặc TFLite Micro (dùng được trong Arduino) | ESP32-S3 | Một tài liệu đo được CNN nhỏ chạy khoảng 71 ms mỗi lần trên ESP32-S3 240 MHz, nhưng đó là bài toán khác (điện tim) |

**Không nên:**
- Dùng mạng học sâu lớn hoặc transformer: không đủ dữ liệu, khó giải thích.
- Lấy nguyên model huấn luyện trên bộ dữ liệu công khai: CSI phụ thuộc phòng.
- Bật hay tắt cảnh báo theo nhịp thở trước khi có dữ liệu người thật (đã ghi trong `quyet-dinh.md` ngày 26/12).
- Dùng "không thấy nhịp thở" để kết luận phòng trống.

**Liên quan tới Arduino và ESP-IDF:** `esp_wifi_sensing` chỉ có trong ESP-IDF. Nếu dùng Arduino, mạch gửi CSI thô sang laptop, rồi bậc 0 và bậc 1 chạy trên laptop như `demo/` đang làm. Đường nào cũng dùng được lộ trình trên.

**Việc đo cần làm để chọn bậc:** bốn kịch bản 30 lượt ở trang 3 bản vẽ. Thêm một lượt để phòng trống nhiều giờ, đếm số lần báo nhầm.

## B. LLM viết báo cáo tuần

### Ràng buộc từ dự án
- **Không dùng dịch vụ bên thứ ba** (quyết định 28/12). Vì vậy không gọi API LLM trên đám mây, mà chạy **model mở trọng số ngay trên hub**. Trọng số chỉ tải một lần, khi chạy không cần mạng.
- Viết **tiếng Việt** tự nhiên, cho con cháu đọc.
- **Không nằm trong luồng khẩn cấp.** Tin báo động luôn dùng mẫu soạn sẵn (bản vẽ trang 8).
- Đầu vào là **số liệu Python đã tính sẵn**. LLM chỉ diễn đạt lại, không được tự tính hay bịa. Luôn kèm câu "không phải chẩn đoán y tế".
- Phần cứng: bây giờ là laptop, sau này là hộp trung tâm kiểu Raspberry Pi 5.
- Giấy phép cho phép dùng thương mại (Apache 2.0 là đơn giản nhất).

### Các ứng viên

| Model | Cỡ | Giấy phép | Tiếng Việt | Ghi chú |
|---|---|---|---|---|
| **Gemma 4 E4B** | ~4B (hiệu dụng) | Apache 2.0 (theo nhiều nguồn) | Cộng đồng nhận xét tốt hơn Qwen ở tiếng ngoài tiếng Anh, nhưng chưa có số đo. MMMLU 76,6 theo model card | Ứng viên chính |
| **Qwen3.5-4B** | 4B | Qwen3 là Apache 2.0. Cần kiểm tra file LICENSE của bản 3.5 | Đạt 80% trên bộ hỏi đáp tiếng Việt ViOMuRe (Gemma 4 E2B đạt 72%) | Ứng viên chính, suy luận mạnh hơn |
| Gemma 4 E2B / Qwen bản ~1–2B | 1–2B | Như trên | Kém hơn bản 4B | Dự phòng nếu hộp trung tâm yếu |
| Qwen3-8B / Qwen3.5-9B | 8–9B | Apache 2.0 | Tốt hơn | Chỉ khi hub là laptop đủ mạnh |
| VAI-1.3 (Viettel) | 120B | Chưa xác nhận có tải được trọng số | VMLU 85,5 (số của Viettel) | Quá lớn cho hub, không phù hợp |

**Tốc độ trên Raspberry Pi 5** (số từ blog, không phải đo chuẩn): model 4B lượng tử hóa 4-bit đạt khoảng 5–11 token/giây. Một báo cáo tuần khoảng 300 token mất chừng 1 phút. Báo cáo chạy vào ban đêm nên tốc độ này chấp nhận được. Pi phải có tản nhiệt chủ động, nếu không tốc độ giảm một nửa sau khoảng 90 giây.

### Đề xuất
1. **Chưa chốt ngay.** Chạy thử cả **Gemma 4 E4B** và **Qwen3.5-4B** (bản GGUF Q4_K_M, qua llama.cpp hoặc Ollama) trên 10 tuần số liệu mẫu, dùng dữ liệu mô phỏng và ghi rõ là mô phỏng.
2. Chấm theo bốn tiêu chí, con số phải **đúng 100%**:
   - số liệu khớp đầu vào;
   - không bịa thêm sự kiện;
   - tiếng Việt tự nhiên;
   - không có câu mang tính chẩn đoán.

   Khang và một người lớn tuổi trong nhà cùng đọc chấm.
3. **Thiết kế an toàn, áp dụng cho model nào cũng vậy:**
   - Python tính hết số liệu, gửi cho LLM dưới dạng JSON.
   - Sau khi LLM viết xong, chương trình dò các con số trong bài. Có số nào không có trong JSON thì bỏ bài của LLM, dùng báo cáo theo mẫu.
   - Luôn có sẵn **báo cáo theo mẫu không cần LLM**, để app vẫn có báo cáo khi model lỗi hoặc máy yếu.
   - Luôn thêm câu "không phải chẩn đoán y tế".
4. Chọn model thắng cuộc, rồi ghi tên, giấy phép và kết quả chấm vào `quyet-dinh.md`.

## Việc cần đội quyết
- Đồng ý lộ trình A (bậc 0 trước, Random Forest chỉ khi có dữ liệu thật và thắng ngưỡng)?
- Hộp trung tâm dùng máy gì? Câu trả lời quyết định chọn bản 4B hay bản 8B.
- Ai chuẩn bị 10 tuần số liệu mẫu và ai chấm bài thử LLM?

## Nguồn
- Espressif, esp-radar readme: https://components.espressif.com/components/espressif/esp-radar/versions/0.3.4/readme
- Espressif, esp_wifi_sensing readme: https://components.espressif.com/components/espressif/esp_wifi_sensing/versions/0.1.1~3/readme
- Espressif, ESP-CSI solution (xếp hạng chip): https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/solution-introduction/esp-csi/esp-csi-solution.html
- CRONOS (arXiv 2211.10354): https://arxiv.org/pdf/2211.10354
- WiFiLeaks: https://datasec.whu.edu.cn/wp-content/uploads/2024/06/WiFiLeaks_Exposing_Stationary_Human_Presence_Through_a_Wall_With_Commodity_Mobile_Devices.pdf
- Attention-enhanced DL for presence (arXiv 2304.13105): https://arxiv.org/pdf/2304.13105
- Luận văn OTH Regensburg, ESP32-S3: https://github.com/venkatasasikiranreddykotapati/wifi-csi-occupancy
- ESP32-S3 Random Forest TRỐNG/IM/CỬ ĐỘNG: https://github.com/AndrewDemsDS/esp32-wifi-csi-presence
- Mạng 9 nút ESP32-C3 (arXiv 2602.10823): https://arxiv.org/pdf/2602.10823
- ESPectre (ESPHome): https://esphome.io/components/espectre/
- ESPHome WiFi CSI (nhịp thở 0,08–0,6 Hz): https://github.com/PeterkoCZ91/esphome-wifi-csi
- Nhịp thở qua tường, ESP32-S3: https://mail.scholarbro.com/p/349096-wi-fi-csi-based-human-presence-and-respiration-detection-in-non-line-o
- Khảo sát HAR bằng CSI: https://arxiv.org/pdf/1708.07129
- ESP-DL: https://docs.espressif.com/projects/esp-dl/en/latest/esp-dl-en-v3.3.18-4-gffd9cbc4ca.pdf
- TinyML trên ESP32-S3 (độ trễ CNN): https://arxiv.org/pdf/2606.02256
- ViOMuRe, benchmark tiếng Việt: https://arxiv.org/html/2612.27085v1
- So sánh Gemma 4 và Qwen 3.5: https://ai.rs/ai-developer/gemma-4-vs-qwen-3-5-vs-llama-4-compared
- VAI-1.3 (arXiv 2612.05507): https://arxiv.org/pdf/2612.05507
- Giấy phép Gemma 4: https://www.mindstudio.ai/blog/gemma-4-apache-2-license-commercial-use
- Giấy phép model mở: https://wz-it.com/en/knowledge/ki/open-llm-licenses-commercial-use/
- Gemma 3 4B trên Pi 5: https://dev.to/kunal_d6a8fea2309e1571ee7/gemma-3-on-a-raspberry-pi-5-i-benchmarked-googles-open-model-on-a-80-computer-2026-3c0e
- LLM trên Pi 5: https://localaimaster.com/blog/llm-raspberry-pi-5

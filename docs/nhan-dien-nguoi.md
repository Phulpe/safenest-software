# Nhận diện ai đang ở trong nhà vệ sinh, model phù hợp, báo cáo tuần và thư gửi app

**Ngày:** 28/12/2026 · **Phụ trách:** Phulpe · **Người viết:** Claude · **Trạng thái:** nghiên cứu tài liệu, chưa đo trên mạch.

Liên quan: `docs/yeu-to-ket-luan-nguy-hiem.md` (các yếu tố), `docs/nghien-cuu-model.md` (LLM viết báo cáo).

## 1. Vấn đề

Nhà có nhiều người dùng chung một nhà vệ sinh. Bà thường ở trong khoảng 15 phút. Cháu thanh niên có thể ở 2 tiếng (dùng điện thoại). Nếu hệ thống không biết ai đang ở trong:
- dùng ngưỡng của bà thì cháu bị báo nhầm liên tục;
- dùng ngưỡng của cháu thì bà ngất 1 tiếng vẫn chưa ai biết. Cách này **nguy hiểm**.

## 2. Wi-Fi CSI có phân biệt được bà và cháu không

**Trả lời ngắn: chỉ một phần. Không đủ tin để dựa vào một mình.**

Cách phổ biến là nhận diện qua **dáng đi**: mỗi người đi một kiểu, sóng thay đổi một kiểu.

| Nghiên cứu | Phần cứng | Kết quả | Điều kiện |
|---|---|---|---|
| WiWho (2016) | Card Wi-Fi nghiên cứu | 92% với 2 người, 80% với 6 người | Đi bộ thẳng 2–3 m trên lối đi định sẵn |
| WiFi-ID (2016) | Card Wi-Fi nghiên cứu | 93% với 2 người, 77% với 6 người | 20 người thử, phòng thí nghiệm |
| GaitSense | Card Wi-Fi nghiên cứu | 93,2% với 5 người, 76,2% với 11 người | Tác giả cho là hợp nhà có ít người |
| Nghiên cứu ESP32 (Huddersfield, bản thảo 2026) | ESP32 không sửa đổi, 3 ăng-ten, 52 sóng mang | **39–56%** khi nhận diện nhiều người, 10 người thử | Tác giả kết luận ESP32 chạm **giới hạn phần cứng**, thuật toán không vượt qua được |

Vì sao khó trong nhà vệ sinh của SafeNest:
- **Nhà vệ sinh nhỏ.** Người chỉ đi 1–2 bước rồi ngồi. Các nghiên cứu cần đi 2–3 m.
- **ESP32-S3 dùng ăng-ten PCB, một ăng-ten.** Ít thông tin hơn card nghiên cứu nhiều.
- **Đổi ngày, đổi giày dép, đổi đồ đạc** thì sóng đổi. Các tài liệu đều ghi khả năng dùng qua ngày khác và môi trường khác là bài toán còn mở.
- **Số liệu trên đều là người trẻ, đi bình thường.** Người già đi chậm, có thể dùng gậy. Chưa có số đo.

Còn một tín hiệu dễ hơn dáng đi: **mức cử động khi ngồi**. Cháu lướt điện thoại thì cử động tay nhỏ, đều, kéo dài. Bà thì có thể khác. Đây là giả định, phải đo.

**Về dự án mạng xã hội:** RuView (dự án mở dùng ESP32, nói đo được dáng người, nhịp thở, biết "ai đang ở đó") được chia sẻ rộng. Nhưng trên diễn đàn Home Assistant, người dùng hỏi có ai chạy được ngoài đời thật chưa, và bài báo kỹ thuật nhận xét các tuyên bố lớn "vẫn cần bằng chứng". Bản Docker chạy bằng dữ liệu giả. **Không nên dựa vào RuView cho phần nhận diện người.**

## 3. Đề xuất: nhận diện bằng nhiều nguồn, không chỉ bằng sóng

Mỗi nguồn cho một bằng chứng. Gộp lại thành xác suất "người trong phòng là ai".

| # | Nguồn | Cho biết gì | Độ tin | Ghi chú |
|---|---|---|---|---|
| 1 | **Ai đang ở nhà** (điện thoại của các thành viên có trong Wi-Fi nhà không) | Cháu đi học hay đi làm thì người trong phòng gần như chắc là bà | Cao | Đã có trong `docs/product-plan.md`. Hub đọc danh sách thiết bị trong mạng LAN, không cần dịch vụ ngoài |
| 2 | **Điện thoại ở ngay trong nhà vệ sinh** | Người trẻ thường mang điện thoại vào. App SafeNest trên máy cháu phát tín hiệu Bluetooth (BLE). ESP32-S3 ở nhà vệ sinh bắt được và đo cường độ | Cao, nếu cháu cài app | ESP32-S3 có sẵn BLE, không cần thêm mạch. Không dùng dịch vụ bên thứ ba. Bà **không** cần mang gì. Cần hỏi Khang và người làm firmware |
| 3 | **Giờ trong ngày và thói quen** | Bà hay vào lúc 5 giờ sáng, cháu hay vào lúc 23 giờ | Trung bình | Học từ nhật ký, theo `yeu-to-ket-luan-nguy-hiem.md` |
| 4 | **Dáng đi lúc vào và mức cử động khi ngồi** (CSI) | Bằng chứng yếu, có ích khi chỉ có 2–3 người | Thấp đến trung bình | Model học riêng cho từng nhà |
| 5 | **Gia đình xác nhận** | Khi chưa chắc, app hỏi máy cháu "Bạn đang ở nhà vệ sinh?". Cháu bấm "Đúng" thì lần này dùng ngưỡng của cháu | Cao | Mỗi câu trả lời cũng là một nhãn để model học dần |

Phương án đeo vòng hay thẻ BLE cho bà: chính xác, rẻ (dự án mở ESPresense làm việc này). Nhưng trái với tiêu chí "không thiết bị đeo" của SafeNest. **Đội đã quyết ngày 28/12/2026: không dùng, kể cả dạng tùy chọn** (xem `quyet-dinh.md`).

### Quy tắc an toàn khi chưa biết là ai

1. **Chưa chắc là ai thì dùng ngưỡng của người yếu nhất** (bà). Báo nhầm cho cháu tốt hơn bỏ sót bà.
2. Chỉ dùng ngưỡng dài của cháu khi **chắc chắn** là cháu. Ví dụ: điện thoại cháu ở trong nhà vệ sinh và bà đang ở phòng khác, hoặc cháu tự xác nhận trên app.
3. Ngưỡng của cháu cũng có **trần**. Hai tiếng là thói quen, nhưng 4 tiếng không cử động thì vẫn báo.
4. Tới ngưỡng của bà mà chưa rõ là ai thì **hỏi người trong nhà trước** (chuông nhẹ, hỏi trên app của người đang ở nhà). Không ai trả lời thì leo thang lên con cháu ở xa.

## 4. Model mã nguồn mở nào cho kết luận chính xác nhất

Không có model nào vượt được giới hạn phần cứng của ESP32. Độ chính xác đến từ **gộp nhiều nguồn**, không đến từ một model to.

| Việc | Model | Giấy phép | Vì sao |
|---|---|---|---|
| Nhận diện người từ đặc trưng CSI (dáng đi, cử động khi ngồi) | **LightGBM** hoặc **Random Forest** (scikit-learn) | MIT / BSD-3 | Ít dữ liệu vẫn học được, chạy nhanh trên Pi, xem được đặc trưng nào quan trọng. Các nghiên cứu ESP32 cũng dùng bộ phân loại cổ điển (SVM) |
| Cường độ BLE của điện thoại | Ngưỡng, hoặc lọc trung bình trượt | | Đơn giản là đủ |
| Gộp các nguồn thành "ai đang ở trong" | **Naive Bayes** viết tay, hoặc mạng Bayes nhỏ (**pgmpy**) | MIT | Thiếu nguồn nào vẫn chạy. Giải thích được |
| Gộp tất cả thành "có nguy hiểm không" | Như `yeu-to-ket-luan-nguy-hiem.md`: đường sống sót theo từng người, cộng điểm, luật trần | | Mỗi người một đường thói quen |
| Học tiếp từ xác nhận của gia đình | Cập nhật đếm Bayes, hoặc River | BSD-3 | Học tại nhà, không gửi dữ liệu ra ngoài |
| (Sau này, nếu có nhiều dữ liệu) | CNN 1 chiều nhỏ (PyTorch) | BSD | Chỉ dùng nếu thắng LightGBM trên dữ liệu thật |

Không nên: transformer hay model học sâu lớn (thiếu dữ liệu), tin số liệu quảng cáo của dự án mạng xã hội, hay để LLM quyết định báo động.

## 5. Báo cáo tuần và thư gửi app cho con cháu

Hai loại tin, hai cách làm khác nhau:

| Loại | Khi nào | Ai viết | Vì sao |
|---|---|---|---|
| **Cảnh báo khẩn** | Ngay lập tức | **Mẫu câu cố định**, code điền số | Phải đến trong vài giây và không được sai. LLM chậm và có thể bịa |
| **Tin sau sự cố** ("đã xử lý, báo nhầm…") | Sau khi có người bấm | Mẫu câu | Như trên |
| **Báo cáo tuần** | Chủ nhật, ban đêm | **LLM chạy tại chỗ**: Gemma 4 E4B hoặc Qwen3.5-4B, 4-bit, qua Ollama (MIT) hoặc llama.cpp (MIT) | Văn tự nhiên, dễ đọc với người lớn tuổi. Có đoạn code kiểm tra số liệu, sai thì dùng báo cáo mẫu |

Ví dụ cảnh báo khẩn (mẫu câu):
> ⚠ KHẨN: Bà đã ở trong nhà vệ sinh 42 phút (thường khoảng 15 phút) và không cử động 18 phút. Lúc 03:12. Hãy gọi cho bà hoặc nhờ người ở gần qua xem.

Nếu chưa chắc là ai:
> ⚠ Có người ở trong nhà vệ sinh 40 phút, không cử động 15 phút. Hệ thống chưa chắc là ai. Người đang ở nhà xin kiểm tra.

Ví dụ báo cáo tuần (LLM viết từ số liệu có sẵn):
> Tuần này bà vào nhà vệ sinh trung bình 6 lần mỗi ngày, mỗi lần khoảng 14 phút, giống tuần trước. Ban đêm bà dậy 3 lần mỗi đêm, nhiều hơn mọi tuần (thường 1–2 lần). Gia đình nên để ý. Có 1 cảnh báo vào thứ Năm, đã xác nhận là báo nhầm.

Tin gửi tới app qua API có sẵn (`GET /alerts` trong `docs/app-api.md`). Báo cáo tuần cần thêm một loại tin mới trong API. Việc này thuộc người làm hub, chỉ ghi đề xuất ở đây.

**Câu hỏi mở cho đội:** con cháu ở xa không ở cùng mạng LAN. Hiện app chỉ hỏi hub trong mạng nhà. Muốn tới máy người ở xa mà không dùng dịch vụ bên thứ ba thì phải chọn cách (ví dụ hub tự mở cổng qua VPN tự dựng). Cần bàn và ghi vào `quyet-dinh.md`.

## 6. Cách thử khi có mạch
1. Hai đến ba người trong đội lần lượt vào nhà vệ sinh, mỗi người 20 lần, ở các ngày khác nhau. Ghi tên làm nhãn.
2. Huấn luyện LightGBM chỉ bằng CSI. Đánh giá bằng cách **chia theo ngày** (học các ngày đầu, thử ngày sau). Báo độ chính xác thật, kể cả khi thấp.
3. Thêm nguồn "ai ở nhà" và "điện thoại trong phòng", đo lại.
4. Đếm: bao nhiêu lần hệ thống nhận nhầm bà thành cháu. Lỗi này nguy hiểm nhất, phải gần 0.

## Nguồn
- WiWho: https://www.semanticscholar.org/paper/WiWho:-WiFi-Based-Person-Identification-in-Smart-Zeng-Pathak/94a37f6352899d0e3a01d8d8c0200b59e91cf870
- WiFi-ID: https://cgi.cse.unsw.edu.au/~wenh/zhang_dcoss16.pdf
- GaitSense: https://dl.acm.org/doi/fullHtml/10.1145/3466638
- Tổng quan nhận diện người bằng Wi-Fi: https://www.mdpi.com/2079-9292/12/23/4858 · https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11479185/
- ESP32 thất bại khi nhận diện nhiều người (bản thảo 2026): https://arxiv.org/html/2601.02177v1
- ARGUS, giới hạn của đánh giá tập đóng: https://arxiv.org/pdf/2608.14670
- Nhận diện người khi đứng yên: https://arxiv.org/html/2507.12854v1
- Đếm hoạt động không cần nhận diện người: https://arxiv.org/pdf/2604.16572
- RuView: https://github.com/ruvnet/RuView · Thảo luận Home Assistant: https://community.home-assistant.io/t/has-anyone-actually-gotten-ruview-wifi-densepose-to-work-in-real-world/1002053 · Bài nhận xét: https://vpncentral.com/?p=246268 · CNX: https://www.cnx-software.com/2026/03/26/ruview-project-leverages-esp32-nodes-for-presence-detection-pose-estimation-and-breathing-heart-rate-monitoring/
- ESPresense (BLE theo phòng): https://github.com/dkalwat/ESPresense · https://wiki.seeedstudio.com/xiao-esp32c3-espresense/
- Nhiều người trong nhà thông minh, gán sự kiện cho từng người: https://eecs.wsu.edu/~cook/pubs/at20.pdf · https://pmc.ncbi.nlm.nih.gov/articles/PMC7423766 · https://arxiv.org/pdf/2611.06296
- esp-csi: https://github.com/mfkiwl/esp-csi

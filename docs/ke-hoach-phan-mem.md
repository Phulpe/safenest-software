# Kế hoạch phần mềm SafeNest (2/12/2026 – 3/2027)

Mục tiêu: một chuỗi phần mềm chạy được từ ESP32 đến điện thoại người thân, và **các số đo thật** (phát hiện đúng, báo nhầm, độ trễ) để đưa vào hồ sơ. Làm phần đo trước, giao diện sau.

## 1. Các thành phần

| # | Thành phần | Chạy ở đâu | Công nghệ gợi ý | Ghi chú |
|---|---|---|---|---|
| 1 | Firmware nút thu CSI | ESP32-S3 | ESP-IDF 5.4+, ví dụ esp-csi | Gửi CSI qua serial (giai đoạn đầu) hoặc UDP |
| 2 | Bộ ghi và gán nhãn dữ liệu | Laptop | Python (pyserial), CSV/Parquet | Nút bấm gán nhãn ngay lúc thu |
| 3 | Phân tích và mô hình | Laptop | Python, numpy, scikit-learn; PyTorch chỉ khi cần | Baseline trước, học sâu sau |
| 4 | Hub tại nhà | Laptop hoặc Raspberry Pi | Python service | Phát hiện thời gian thực, máy trạng thái "nằm yên", chuông bậc 1 |
| 5 | Máy chủ cảnh báo | VPS hoặc dịch vụ miễn phí | MQTT + FastAPI | Chỉ nhận sự kiện, không nhận CSI thô |
| 6 | Kênh cảnh báo người thân | Điện thoại | App Android SafeNest của đội (Khang thiết kế, Phulpe viết code), không dùng Telegram, Zalo hay dịch vụ nhắn tin bên thứ ba | Có nút "đúng / báo nhầm" |
| 7 | Trang quản lý đơn giản | Web | HTML/JS hoặc Streamlit | Xem sự kiện, phản hồi, nhịp "còn sống" |
| 8 | Báo cáo tuần bằng LLM | Máy chủ | Tùy chọn, làm sau cùng | Không nằm trong đường cảnh báo khẩn |

Nguyên tắc riêng tư: CSI thô chỉ ở trong nhà; chỉ sự kiện (ví dụ "nghi nằm yên – phòng ngủ – 21:14") rời khỏi nhà.

## 2. Lộ trình theo tuần

| Tuần | Thời gian | Việc | Bàn giao (đo được) |
|---|---|---|---|
| 1 | 2–7/12 | Repo riêng tư (`firmware/ ml/ hub/ server/ app/ data/ nhat-ky/`); flash esp-csi; script đọc serial ghi CSV có mốc thời gian | Ghi CSI liên tục 30 phút không rớt gói; 1 file dữ liệu mẫu |
| 2 | 8–13/12 | Công cụ gán nhãn; `data/sessions.csv`; thu 5 trạng thái (phòng trống, đi lại, ngồi/đứng yên, nằm yên 5–15 phút, nhiễu) ≥20 phiên mỗi trạng thái, ≥3 ngày; baseline phương sai biên độ + esp-radar | **Mốc A (13/12):** bảng phát hiện đúng/báo nhầm của baseline, chia train/test theo ngày |
| 3 | 14–20/12 | Nếu baseline chưa đủ: thử mô hình (Random Forest trên đặc trưng, rồi CNN/LSTM nhỏ); so sánh với baseline trên cùng tập test | Bảng so sánh mô hình |
| 4 | 21–27/12 | Hub: đọc CSI thời gian thực, suy luận theo cửa sổ, máy trạng thái "có người → nằm yên quá ngưỡng → nghi sự cố"; chuông bậc 1 (còi/đèn) | Demo: nằm yên trên nệm → chuông kêu; đo độ trễ |
| 5 | 28/12–3/1 | Máy chủ MQTT + API; gửi cảnh báo bậc 2 khi chưa ai tắt chuông sau N giây; nút "đúng / báo nhầm" | Cảnh báo đến điện thoại; phản hồi lưu được |
| 6 | 4–10/1 | Nhịp "còn sống" (heartbeat): mất tín hiệu → báo người thân; trang quản lý; kiểm thử phát lại dữ liệu đã ghi | **Mốc B (10/1):** MVP v0 chạy 1 nhà, 2 khu vực |
| 7–10 | 11/1–7/2 | Thí điểm 2–3 nhà: chế độ "học im lặng" 1–2 tuần (chỉ ghi, chưa báo); ngưỡng theo thói quen từng nhà; nhật ký số liệu tự động | **Mốc C (7/2):** số báo nhầm/nhà/tuần, tỷ lệ phát hiện đúng trong diễn tập |
| 11–14 | 15/2–14/3 | Thử ở nhà mới (đo độ giảm khi đổi môi trường); chế độ demo ổn định cho thuyết trình; báo cáo tuần LLM nếu còn thời gian | Video demo; bảng kết quả cho bán kết (3/2027) |

## 3. Số đo bắt buộc (ghi mỗi tuần)
- Tỷ lệ phát hiện đúng khi diễn tập nằm yên (theo khu vực).
- Số báo nhầm mỗi nhà mỗi tuần (quan trọng nhất cho người dùng).
- Độ trễ từ lúc bắt đầu nằm yên đến chuông bậc 1 và đến cảnh báo bậc 2.
- Tỷ lệ gói CSI bị rớt, thời gian hệ thống chạy liên tục.
- Độ giảm chính xác khi đổi nhà hoặc đổi đồ đạc.

## 4. Kiểm thử
- Unit test cho máy trạng thái và logic leo thang (không cần phần cứng).
- Kiểm thử phát lại: chạy lại dữ liệu CSI đã ghi qua hub để tái lập kết quả.
- Mỗi lần đổi mô hình: chạy lại cùng tập test theo ngày, ghi vào nhật ký quyết định.

## 5. Rủi ro phần mềm và cách xử lý
| Rủi ro | Cách xử lý |
|---|---|
| CSI không phân biệt được nằm yên với phòng trống | Mốc A quyết định: thêm cảm biến cửa hoặc radar nhỏ, không cố ép |
| Báo nhầm nhiều | Ngưỡng theo thói quen từng nhà, học im lặng, nấc thang cảnh báo |
| App của đội chưa xong kịp mốc | Hub đã có API `/alerts`; tạm mở trang `/alerts` trên điện thoại cùng Wi-Fi để trình diễn |
| Mất dữ liệu | Không đẩy CSI thô lên mạng; sao lưu dữ liệu đã gán nhãn trên ổ riêng |

## 6. Phân công gợi ý
- Người 1 (phần cứng): firmware, thu dữ liệu, hub.
- Người 2 (AI/backend): mô hình, máy chủ, kênh cảnh báo, kiểm thử.
- Người 3 (kinh doanh): kiểm thử người dùng, ghi nhận phản hồi, báo cáo.

## 7. Tuần này (2–7/12) chỉ cần
1. Tạo repo và cấu trúc thư mục.
2. Flash esp-csi, đọc được CSI trên laptop.
3. Script ghi CSI ra file có mốc thời gian.
Nếu xong sớm: quay video CSI dao động khi có người đi lại và nằm yên để dùng khi phỏng vấn.

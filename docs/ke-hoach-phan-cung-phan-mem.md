# Kế hoạch phần cứng và phần mềm SafeNest (từ 2/12/2026)

Cơ sở: checklist đã có ("04 - Timeline và checklist SafeNest"), kế hoạch ươm tạo của P-Innovation (MVP đến 2/2027). Mục tiêu không đổi: chứng minh bằng số đo thật rằng CSI phân biệt được "người nằm yên" với "phòng trống".

## Nguyên tắc
1. Đo trước, xây sau: chưa có kết quả đo thì chưa làm app đẹp.
2. Mọi lần thu CSI ghi lại: ngày, nhà, router, kênh, vị trí nút, kịch bản, người làm (`data/sessions.csv`).
3. Chia train/test theo ngày, không chia ngẫu nhiên theo mẫu (tránh kết quả đẹp giả).
4. Mốc nào trễ hơn 1 tuần thì cắt tính năng, không dời mốc cuộc thi.

## Phần cứng

| Giai đoạn | Việc | Kết quả đo được |
|---|---|---|
| 2–4/12 | Đặt linh kiện đợt 1: 6 ESP32-S3 có anten, 1 router riêng, 2–3 cảm biến cửa. Ngân sách khoảng 2 triệu (theo ghi chú checklist; giá chưa kiểm tra lại). | Danh sách đã đặt |
| 5–8/12 | Cài ESP-IDF 5.4+, chạy ví dụ esp-csi, nhận CSI từ router. Cố định router, kênh, ghi model. | Log CSI chạy liên tục 30 phút không rớt |
| 9–13/12 | Đặt 2 nút ESP32 ở 2 khu vực (phòng ngủ, hành lang/nhà tắm); ghi CSI kèm mốc thời gian; nút bấm hoặc app đơn giản để gán nhãn. | File CSI có nhãn |
| 14/12 – 10/1 | Hub (laptop hoặc Raspberry Pi), còi/đèn làm chuông bậc 1, cảm biến cửa cho nhà tắm. | Chuông kêu khi hub báo |
| Sau | Pin dự phòng, 4G (chỉ khi còn kinh phí). | Thử mất điện |

An toàn: người thử nằm trên nệm, người trẻ trong đội đóng vai; không thử với người cao tuổi ở giai đoạn này.

## Phần mềm

| Giai đoạn | Việc | Kết quả đo được |
|---|---|---|
| 2–4/12 | Tạo repo riêng tư: `firmware/ ml/ app/ data/ nhat-ky/ bao-cao/ minh-chung/` (không đẩy CSI thô lên). | Repo có cấu trúc |
| 5–8/12 | Script ghi CSI ra file + gán nhãn; nhật ký quyết định. | Dữ liệu 1 phiên đầu tiên |
| 9–13/12 | Baseline: phương sai biên độ CSI, esp-radar. Thu mỗi trạng thái ≥20 phiên, ≥3 ngày khác nhau (phòng trống, đi lại, ngồi/đứng yên, nằm yên 5–15 phút, nhiễu như quạt, rèm, người phòng bên). | Bảng baseline: phát hiện đúng / báo nhầm theo trạng thái |
| Sau mốc A (13/12) | Mô hình học máy (CNN/LSTM) chỉ khi baseline chưa đủ; so sánh với baseline. | Cải thiện so với baseline |
| 14/12 – 10/1 | Logic "nằm yên bất thường so với thói quen", cảnh báo nấc thang, tín hiệu "còn sống" định kỳ. App/Zalo đơn giản gửi cảnh báo. | MVP v0 chạy ở 1 nhà, 2 khu vực |
| 11/1 – 7/2 | Thí điểm 2–3 nhà, mỗi nhà ≥2 tuần; học im lặng 1–2 tuần đầu; ghi phản hồi đúng/báo nhầm. | Số báo nhầm/nhà/tuần, tỷ lệ phát hiện đúng |

## Mốc quyết định
- **Mốc A (13/12):** nếu baseline CSI không phân biệt được người nằm yên với phòng trống thì đổi kiến trúc, ví dụ thêm cảm biến cửa hoặc radar nhỏ ở nhà tắm. Không cố ép.
- **Mốc B (10/1):** MVP v0 và báo cáo nháp.
- **Mốc C (7/2):** số liệu thí điểm v1.

## Tuần này (2–7/12), làm được gì
- Hoàn thành đặt linh kiện, cài môi trường, nhận CSI thử.
- Nếu kịp: quay video 30–60 giây ESP32 thu CSI và phản ứng khi có người đi lại/nằm yên, để cho vào phỏng vấn.
- Chưa có số đo thì nói "đội sẽ đo", đừng đưa độ chính xác.

## Phân công gợi ý (đội tối đa 3 người)
- Người 1: firmware, phần cứng, thu dữ liệu.
- Người 2: mô hình, phân tích, backend/app đơn giản.
- Người 3: khảo sát khách hàng, báo cáo, pitch, quản lý nhật ký.

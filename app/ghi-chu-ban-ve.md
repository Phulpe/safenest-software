# Ghi chú bản vẽ mẫu cho app

- **Nguồn:** [so-do/SafeNest-so-do-he-thong.drawio](../so-do/SafeNest-so-do-he-thong.drawio), bản ngày 28/12/2026, mã đội P27-033. Mở bằng draw.io hoặc app.diagrams.net.
- **Người ghi:** Claude, ngày 28/12/2026.
- **Mục đích:** để Khang (thiết kế), Phulpe (viết app Android) và cả đội nắm bản vẽ nói gì về app, phần nào khớp với code hiện tại, phần nào chưa khớp.
- **Chưa làm app.** Nền tảng đã chốt là Android. Giao diện theo thiết kế của Khang.

## 1. Bản vẽ có gì (8 trang)

| Trang | Nội dung | Liên quan app |
|---|---|---|
| 1 Tổng quan | Kiến trúc: nút thu ESP32-S3 + cảm biến cửa MC-38 → laptop (máy trạng thái) → báo ra ngoài. Có ranh giới riêng tư: chỉ sự kiện đi qua | Màn báo động mẫu (góc phải), bảng "phần nào của ai" |
| 2 Đọc sóng Wi-Fi | esp-radar, esp_wifi_sensing 0.1.1 ra `ACTIVE` / `INACTIVE` | Không |
| 3 Logic báo động | Sáu trạng thái "đã vào mà chưa ra", bốn thông số, bốn kịch bản đo 30 lượt, năm điểm yếu | Trạng thái app phải hiển thị |
| 4 Dòng thời gian | Ca báo động và ca tắm bình thường; demo so với dùng thật | Thời điểm app nhận tin |
| 5 Đấu dây | Chân GPIO trên ESP32-S3-DevKitC-1 | Không |
| 6 Lắp ở căn hộ | Mặt bằng mẫu | Gợi ý cho màn "Vẽ nhà" |
| 7 Phần mềm và dữ liệu | Tên tệp đề xuất, các loại dòng qua USB, bảng dữ liệu nằm ở đâu, giữ bao lâu | Quy tắc dữ liệu app phải theo |
| 8 Ứng dụng | **12 màn hình**, chia hai luồng: lắp đặt lần đầu, và dùng hằng ngày | Chính |

## 2. Các màn hình (trang 8)

### Luồng A: lắp đặt lần đầu
Con cháu làm, mục tiêu dưới 5 phút (chưa đo).

| # | Màn | Nội dung chính |
|---|---|---|
| 1 | Mở đầu | "SafeNest · Ở xa vẫn kề bên". Báo khi có người vào nhà tắm mà chưa ra. Không camera, không đeo, không chẩn đoán bệnh |
| 2 | Đăng nhập, đồng ý | Số điện thoại + mã xác nhận. **Người cao tuổi tự bấm đồng ý** (đọc cho ông bà nghe). Nói rõ thu gì, giữ bao lâu, ai xem được |
| 3 | Quét mã trên nút | Quét QR trên hộp, chọn Wi-Fi 2.4 GHz, nhập mật khẩu, kết nối |
| 4 | Vẽ nhà | Mẫu có sẵn (phòng trọ, nhà ống, chung cư). Kéo thả phòng, đặt router và nút. Nhắc khi nút đặt quá xa hoặc quá sát router. Quét camera hay LiDAR để sau |
| 5 | Lấy mức nền | Mọi người ra khỏi phòng, đếm ngược, đi thử một vòng. Kết quả: cửa / sóng / chuông "đạt" |
| 6 | Học im lặng | "Ngày 3/14": chỉ ghi nhận, chưa bật chuông. Mỗi tối hỏi "hôm nay có gì lạ không?", trả lời đúng hoặc sai để máy học. Đủ dữ liệu thì đề nghị ngưỡng riêng cho nhà |

### Luồng B: dùng hằng ngày và khi có báo động

| # | Màn | Nội dung chính |
|---|---|---|
| 7 | Trang chính | Tên nhà ("Nhà bà ngoại"), "Mọi thứ bình thường". Nhà tắm trống/có người, lần cuối vào lúc nào và bao lâu. Nút thu đang chạy, mạng tốt. Các mục: theo giờ hôm nay, lịch sử, báo cáo tuần, cài đặt |
| 8 | Báo động | "NHÀ TẮM: đã vào, không cử động, chưa ra". Giờ vào, giờ bắt đầu im. Nút **Gọi về nhà**, **Gọi người ở gần**, **Gọi 115**, **Tôi đang lo việc này** |
| 9 | Phản hồi | Ba lựa chọn: "Đúng, bà cần giúp", "Báo nhầm, bà ngồi lâu", "Báo nhầm, trong phòng không có ai". Kèm ô ghi chú |
| 10 | Lịch sử | Lọc theo ngày và theo loại. Từng lần vào nhà tắm kèm số phút. Có nút tải về, xóa |
| 11 | Báo cáo tuần | Do LLM viết từ số liệu đã tính sẵn, kèm biểu đồ. Ghi rõ "không phải chẩn đoán y tế" |
| 12 | Cài đặt | Người nhận tin và thứ tự gọi, ngưỡng im, độ nhạy. Tạm hoãn tối đa 1 giờ (cả nhà được báo). **Tắt hẳn phải được ông bà đồng ý.** Thêm phòng hoặc nút, xuất hoặc xóa dữ liệu |

Luồng chuyển màn: Trang chính → Báo động (khi có báo) → Phản hồi → lưu vào Lịch sử. Học im lặng xong thì sang Trang chính.

### Quy tắc ghi trong bản vẽ, app phải giữ
- Tin khẩn dùng mẫu soạn sẵn, **không chờ AI viết**. AI chỉ viết báo cáo tuần và giải thích lại chuyện đã qua.
- Ông bà không phải thao tác gì ngoài việc đồng ý. Muốn dừng thì ông bà nói hoặc bấm, và cả nhà đều được báo.
- Tên, giờ và số liệu trên các màn chỉ là ví dụ minh họa, không phải dữ liệu thật.
- Gia đình được quyền xem, tải về và xóa dữ liệu. Đám mây chỉ nhận sự kiện, mỗi nhà dùng một mã thay cho tên. Căn cứ: Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15.
- Không thu hình ảnh hay âm thanh trong nhà tắm.

## 3. Màn hình nào đã có dữ liệu từ hub

API hiện có: `GET /alerts`, `POST /command` (`ack`, `false_alarm`, `calibrate`, `scale`…), `GET /state`. Chi tiết ở [docs/app-api.md](../docs/app-api.md).

| Màn | Có sẵn | Còn thiếu |
|---|---|---|
| 5 Lấy mức nền | Lệnh `calibrate`, trạng thái hiệu chuẩn trong `/state` | Kiểm tra cửa và chuông, vì chưa có cảm biến cửa |
| 7 Trang chính | `/state`: trạng thái, nguồn tín hiệu, mất tín hiệu | Tên nhà; lần cuối vào nhà tắm và số phút (cần cảm biến cửa); "theo giờ hôm nay" |
| 8 Báo động | `/alerts`: `alert_l1`, `alert_l2`, khu vực, giờ | Giờ vào, giờ bắt đầu im; lệnh "Tôi đang lo việc này" để báo cho người khác biết đã có người nhận; số điện thoại để gọi (lưu trong app) |
| 9 Phản hồi | `ack`, `false_alarm` | Lý do báo nhầm (ngồi lâu / không có ai) và ghi chú |
| 10 Lịch sử | `/alerts` giữ 200 mục trong RAM | Lưu lâu dài (mất khi tắt hub), lọc, tải về, xóa |
| 11 Báo cáo tuần | Không | Toàn bộ |
| 12 Cài đặt | `scale` (độ nhạy) | Người nhận, thứ tự gọi, ngưỡng im, tạm hoãn, tắt hẳn có ông bà đồng ý, thêm nút |
| 1–4, 6 | Không | Đăng nhập, ghép nút bằng QR, cấu hình Wi-Fi, vẽ nhà, học im lặng |

## 4. Chỗ bản vẽ chưa khớp, cần đội chốt trước khi làm app

1. **Bản vẽ vẫn còn dịch vụ bên thứ ba.** Bot Telegram xuất hiện ở trang 1, 4, 7 và 8. Đám mây "gửi tin theo bậc" qua Zalo, SMS và gọi điện tự động (trang 1). Đăng nhập bằng mã xác nhận SMS (trang 8) cũng cần nhà mạng hoặc dịch vụ SMS. Các điểm này trái với quyết định 28/12: không dùng dịch vụ bên thứ ba. Cần sửa bản vẽ, hoặc ghi rõ ngoại lệ vào `quyet-dinh.md`. Riêng nút "Gọi 115" và "Gọi về nhà" chỉ mở trình gọi điện của máy, không cần dịch vụ ngoài.
2. **Logic báo động khác code hiện tại.**
   - Bản vẽ: cảm biến cửa + `ACTIVE` / `INACTIVE` của esp_wifi_sensing; sáu trạng thái (Phòng trống, Cửa đang mở, Chờ xác nhận, Có người, Báo động, Đã báo con cháu); thông số 3 / 15 / 30 / 60 giây.
   - Code `demo/`: đo mức cử động từ CSI, không có cảm biến cửa; có luật phòng ngủ; chuông sau 20 giây, báo người thân sau thêm 10 giây.
   - App hiển thị trạng thái, nên phải chốt bên nào là chuẩn trước. Nếu theo bản vẽ thì API cần thêm sự kiện cửa và đổi tên trạng thái.
3. **Cấu trúc code khác nhau.** Bản vẽ đề xuất `firmware/` + `laptop/` với tên tệp tiếng Việt (`may_trang_thai.py`, `man_hinh.py`, `gui_tin.py`…). Repo hiện có `demo/`, `hub/`, `ml/`, `tools/`.
4. **Công cụ firmware.** Bản vẽ ghi ESP-IDF v5.5.7. Máy này vừa cài Arduino IDE 2.3.11, còn `firmware/README.md` hướng dẫn theo esp-csi `csi_recv_router`.
5. **"Nhà không có ai" (trang 4).** Dùng thật thì báo thẳng cho con cháu, không chờ người bấm. App cần biết nhà có người hay không. Code hiện tại chưa có thông tin này.

## 5. Câu hỏi cho Khang và đội
- ~~Nền tảng nào?~~ Đã chốt: Android (28/12/2026).
- Bản demo thi có cần đủ 12 màn không, hay chỉ màn 7, 8, 9?
- Khi app tắt mà vẫn phải báo được, dùng cách gì cho đúng quyết định "không bên thứ ba"?
- Chốt logic theo bản vẽ (có cảm biến cửa) hay theo `demo/` hiện tại?
- Đăng nhập bằng gì nếu không dùng SMS?

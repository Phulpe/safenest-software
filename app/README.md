# App SafeNest

Ứng dụng của đội để người nhà nhận cảnh báo và bấm "Đã kiểm tra" hoặc "Báo nhầm". Ứng dụng này thay cho Telegram.

- **Nền tảng:** Android (chốt ngày 28/12/2026).
- **Thiết kế giao diện:** Khang. **Viết code app đang tạm dừng** (28/12/2026). Chưa có code.
- **Kết nối với hub:** xem [docs/app-api.md](../docs/app-api.md).
- **Bản vẽ mẫu 12 màn hình và các điểm cần chốt:** xem [ghi-chu-ban-ve.md](ghi-chu-ban-ve.md).
- **Không dùng dịch vụ nhắn tin bên thứ ba.** Thông báo đẩy thông thường trên Android đi qua Firebase Cloud Messaging của Google, tức là bên thứ ba. Nếu buộc phải dùng, ghi lý do vào `quyet-dinh.md` trước. Khi điện thoại ở cùng Wi-Fi với hub, có thể dùng một foreground service giữ kết nối và hỏi `/alerts` định kỳ, không cần FCM.

Việc tối thiểu app phải làm được:
1. Hiện cảnh báo mới, phân biệt `canh_bao` với `khan_cap`, có âm thanh khi `khan_cap`.
2. Có nút "Đã kiểm tra" (`ack`) và "Báo nhầm" (`false_alarm`).
3. Ghi rõ dòng "MÔ PHỎNG" khi `simulated` là `true`.
4. Báo khi mất kết nối tới hub. Mất kết nối không có nghĩa là an toàn.

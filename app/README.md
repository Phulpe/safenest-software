# App SafeNest

Ứng dụng của đội để người nhà nhận cảnh báo và bấm "Đã kiểm tra" hoặc "Báo nhầm". Ứng dụng này thay cho Telegram.

- **Người thiết kế:** Khang. Khang chọn nền tảng và giao diện. Chưa có code.
- **Kết nối với hub:** xem [docs/app-api.md](../docs/app-api.md).
- **Bản vẽ mẫu 12 màn hình và các điểm cần chốt:** xem [ghi-chu-ban-ve.md](ghi-chu-ban-ve.md).
- **Không dùng dịch vụ nhắn tin bên thứ ba.** Nếu buộc phải dùng (ví dụ dịch vụ đẩy thông báo của Android hay iOS), ghi lý do vào `quyet-dinh.md` trước.

Việc tối thiểu app phải làm được:
1. Hiện cảnh báo mới, phân biệt `canh_bao` với `khan_cap`, có âm thanh khi `khan_cap`.
2. Có nút "Đã kiểm tra" (`ack`) và "Báo nhầm" (`false_alarm`).
3. Ghi rõ dòng "MÔ PHỎNG" khi `simulated` là `true`.
4. Báo khi mất kết nối tới hub. Mất kết nối không có nghĩa là an toàn.

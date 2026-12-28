# Nhật ký quyết định

Mẫu: ngày · quyết định · vì sao · phương án đã cân nhắc · ai quyết.

- 2026-12-02 · Dùng ví dụ esp-csi của Espressif cho firmware, ghi dòng serial thô rồi mới phân tích · giữ dữ liệu gốc để phân tích lại khi đổi cách xử lý · tự viết firmware từ đầu (chậm hơn) · T
- 2026-12-02 · Đánh giá chia theo ngày thu · tránh kết quả đẹp giả do các mẫu cùng phiên giống nhau · chia ngẫu nhiên · T
- 2026-12-26 · Cử động phải kéo dài 2 giây, "phòng trống" phải kéo dài 30 giây mới xóa đồng hồ nằm yên · một lần đọc sai ở phút 9 từng làm chuông trễ từ 10 lên khoảng 19 phút · xóa ngay như cũ (dễ bỏ sót) · người dùng yêu cầu, hai con số là giá trị khởi đầu do Claude đề xuất, cần chỉnh theo dữ liệu thật
- 2026-12-26 · Thêm dò nhịp thở vào baseline và màn hình demo, không cho nó bật hay tắt cảnh báo · chưa có dữ liệu người thật · dùng ngay để xác nhận phòng trống (nguy hiểm: có vị trí không thấy nhịp thở) · Claude đề xuất, đội xem lại sau Mốc A
- 2026-12-27 · Demo có luật phòng ngủ: ban đêm và nằm xuống từ từ thì chờ gấp 6 lần, còn lại chờ gấp 2 lần, không bao giờ tắt hẳn cảnh báo · nằm yên trên giường là bình thường, nhưng bỏ sót người ngất nguy hiểm hơn báo thừa · tắt cảnh báo khi ngủ (bỏ sót người ngất trên giường) · người dùng yêu cầu, các con số do Claude đề xuất, chưa thử với người thật
- 2026-12-28 · Bỏ Telegram và mọi dịch vụ nhắn tin bên thứ ba; cảnh báo đi tới app SafeNest của đội qua API của hub (`GET /alerts`, `POST /command`, xem `docs/app-api.md`) · đội tự làm app, không phụ thuộc bên ngoài · Telegram bot, Zalo, web push · người dùng quyết; Khang thiết kế app, Claude viết API tạm trong demo
- 2026-12-28 · Cài Arduino IDE 2.3.11 để chuẩn bị làm firmware · người dùng yêu cầu · ESP-IDF (vẫn giữ hướng dẫn cũ trong `firmware/README.md`) · người dùng quyết, chưa chọn hẳn công cụ nào cho firmware
- 2026-12-28 · App SafeNest là app Android. Phân công: Khang thiết kế giao diện, Phulpe viết code app và nghiên cứu model · người dùng (Phulpe) giao · iOS, web · người dùng quyết
- 2026-12-28 · Tạm dừng viết code app. Mỗi người một mảng riêng, mỗi người dùng agent riêng. Mảng của Phulpe bây giờ là nghiên cứu y sinh, sức khỏe và cách học máy phát hiện · tránh hai agent làm chồng lên nhau · làm chung các mảng · Phulpe quyết
- 2026-12-28 · Không ai trong nhà phải mang thẻ hay vòng BLE, kể cả dạng tùy chọn · giữ đúng tiêu chí "không thiết bị đeo" · thẻ BLE tùy chọn cho bà · đội quyết (Phulpe báo lại)
- 2026-12-28 · Phân công lại: Khang lo IoT, hệ thống nhúng và app; Phúc (Phulpe) lo các phần còn lại. Thay cho phân công cũ ghi Phulpe viết code app · mỗi người một mảng rõ ràng · Phulpe viết code app, phần cứng chưa có người lo · Phulpe quyết

# Hai router: một router nhà, một router cũ chuyên phát sóng đo

**Ngày:** 30/12/2026 · **Phụ trách:** Phulpe (quyết định), Khang (lắp và cấu hình) · **Người viết:** Claude · **Trạng thái:** thiết kế, **chưa đo**. Phần firmware dựa trên việc đọc code, chưa chạy thử.

## 1. Thay đổi

| | Trước | Bây giờ |
|---|---|---|
| Nguồn sóng để đo | Router đang dùng trong nhà | **Router cũ**, gọi là router đo |
| Router nhà | Vừa cho cả nhà lên mạng, vừa phát sóng đo | Chỉ cho cả nhà lên mạng, như bình thường |
| Mạch ESP32-S3 | Kết nối router nhà | Kết nối **router đo** |

Hai router chạy cùng lúc. Điện thoại, TV và laptop không kết nối router đo.

## 2. Vì sao đổi

1. **Lưu lượng của gia đình không còn đi qua sóng của router đo.** Trong một dự án mở dùng ESP32-S3, phòng trống được đọc đúng 79% khi điểm phát rảnh và 9% khi điểm phát bận (một lần đo, xem `nhieu-tu-thiet-bi-wifi-khac.md`).
2. **Đặt được ở chỗ tốt cho phép đo.** Router nhà thường phải nằm cạnh modem. Router đo có thể đặt sao cho đường sóng đi chéo qua chỗ dễ ngã.
3. **Không phải đổi cài đặt router nhà.** Kênh và chế độ phát của router đo được cố định riêng.
4. **Tận dụng thiết bị bỏ không.**

Cái phải đổi lại: thêm một thiết bị, một ổ điện, một dây mạng, và điện cho router đo chạy cả ngày. Nếu router đo tốn khoảng 10 W (ước tính, chưa đo) thì mỗi tháng khoảng 7 kWh.

## 3. Cách nối

```mermaid
flowchart LR
    net["Internet"] --- main["Router nhà<br/>Wi-Fi bình thường"]
    main -. "Wi-Fi" .- phone["Điện thoại, TV, laptop"]
    main -- "dây mạng: LAN router nhà → WAN router đo" --- old["Router đo (router cũ)<br/>2,4 GHz, kênh cố định"]
    old -. "sóng đo đi qua phòng" .-> n1["ESP32-S3 số 1"]
    old -. "sóng đo đi qua phòng" .-> n2["ESP32-S3 số 2"]
```

Cảnh báo đi theo đường: ESP32-S3 → router đo → dây mạng → router nhà → Internet → Supabase.

**Nối vào cổng WAN và để router đo ở chế độ router.** Firmware ping địa chỉ gateway 100 lần mỗi giây (`mang.c`, `vong_ping`). Ở chế độ này gateway chính là router đo, nên nhịp đo không phụ thuộc router nhà.

| Cách nối | Đo được không | Gửi cảnh báo được không | Nhận xét |
|---|---|---|---|
| Dây vào cổng WAN, chế độ router | Có | Có | **Nên dùng** |
| Dây vào cổng LAN, chế độ điểm truy cập (AP) | Có | Có | Gateway là router nhà: ping đi thêm qua router nhà. Router nhà bận hay khởi động lại thì nhịp đo bị ảnh hưởng |
| Không cắm dây | Có | **Không** | Chỉ dùng khi đo thử hoặc demo qua cáp USB |
| Bắt lại Wi-Fi của router nhà (repeater) | Không nên | Có | Thường phải chạy cùng kênh với router nhà, nên mất lợi ích tách mạng |

## 4. Cài đặt router đo

1. Đặt lại về mặc định, đổi mật khẩu quản trị, cập nhật phần mềm nếu hãng còn hỗ trợ.
2. Đổi dải địa chỉ LAN khác router nhà. Ví dụ router nhà là `192.168.1.x` thì đặt router đo là `192.168.50.x`. Trùng dải thì mạch có thể không ra được Internet.
3. Đặt tên Wi-Fi riêng, **khác tên Wi-Fi nhà**, bảo mật WPA2. Chỉ mạch ESP32 dùng mạng này.
4. Bật băng tần 2,4 GHz, vì ESP32-S3 không dùng được 5 GHz. Chế độ 11n hoặc 11gn, độ rộng kênh 20 MHz.
5. **Cố định kênh** 1, 6 hoặc 11, chọn kênh khác router nhà và ít hàng xóm dùng.
6. Cho phép trả lời ping từ phía LAN. Tắt WPS và tắt quản trị từ xa.
7. Trên router nhà, đặt kênh 2,4 GHz cố định khác kênh của router đo. Thiết bị nào dùng được 5 GHz thì cho dùng 5 GHz.

Router quá cũ không còn bản vá bảo mật. Vì vậy không cho thiết bị cá nhân dùng chung mạng này.

**Firmware:** theo code hiện tại thì không cần sửa. Chỉ đổi `WIFI_SSID` và `WIFI_MATKHAU` trong file cấu hình của `nap.py`, nạp lại, rồi hiệu chuẩn lại khi phòng trống. Khang cần xác nhận trên mạch thật.

Hai router tạo hai mạng riêng. Mạch gửi được sang máy tính ở mạng router nhà (gói UDP tới `MAY_IP`), nhưng máy tính ở mạng router nhà không tự kết nối ngược vào mạch được. Firmware hiện chỉ gửi đi, nên không vướng.

## 5. Vị trí

- Router đo ở một bên phòng, mạch ở bên kia, đường nối đi chéo qua chỗ dễ ngã.
- Không đặt router đo sát router nhà. Bắt đầu với khoảng cách từ 1–2 m trở lên, rồi chỉnh theo số đo.
- Router và nguồn điện đặt ngoài nhà tắm, tránh nước.
- Đánh dấu vị trí. Dời router đo, mạch hay đồ đạc thì hiệu chuẩn lại.

## 6. Những gì hai router chưa giải quyết

- **Vẫn chung không gian sóng.** Khác kênh chỉ giảm tranh chấp. Router hàng xóm cùng kênh vẫn có thể làm gói đến trễ hoặc mất.
- **Người nằm ngoài đường sóng** vẫn có thể bị đọc là phòng trống. Vẫn cần cảm biến cửa.
- **Router đo hỏng hoặc bị rút điện** thì mạch mất sóng. Phải báo "không theo dõi được", không được coi là an toàn.
- **Mỗi nhà có một mẫu router cũ khác nhau.** Có mẫu yếu, hoặc giới hạn ping. Cần lập danh sách mẫu đã thử.
- **Router nhà mất Internet** thì phép đo vẫn chạy, nhưng cảnh báo qua Supabase không gửi đi được.

## 7. Mất điện

Phép đo cần pin cho **router đo**. Router nhà không cần pin để đo. Theo thiết kế, cảnh báo lúc mất điện đi qua 4G ở hub (chưa làm). Firmware hiện gửi qua Internet của nhà, nên khi chưa có 4G thì router nhà và modem cũng phải có điện.

## 8. Chi phí

| Trường hợp | Linh kiện bản mẫu |
|---|---|
| Nhà còn router cũ dùng được | 527.320 đ |
| Không có, phải mua router (154.000 đ) | 681.320 đ |

Hai số lấy từ bảng linh kiện của đội, chưa gồm dây mạng, bộ xử lý, vỏ, công lắp và bảo hành.

Khảo sát 37 người hỏi giá với câu "dùng router có sẵn". Người trả lời chưa biết là phải lắp thêm router thứ hai. Khi gọi lại cần hỏi hai câu: nhà có router cũ bỏ không không, và có chịu lắp thêm một router không.

## 9. Phải đo để chứng minh đổi là đúng

Giữ nguyên vị trí router đo và mạch trong cả buổi. Chỉ đổi chỗ điện thoại kết nối:

| Mã | Phòng | Điện thoại ngoài phòng | Cho biết |
|---|---|---|---|
| B1 | trống, 3 phút | không dùng mạng | Mức nền, lấy ngưỡng |
| B2 | trống, 3 phút | xem video 1080p qua **router nhà** | Cách mới: hai router |
| C | trống, 3 phút | xem video 1080p qua **router đo** | Giống cách cũ: gia đình dùng chung router phát sóng đo |
| B3 | có người **nằm im** | như B2 | Chuông có kêu đúng hạn không |

So B2 với C là so hai cách bố trí mà không phải dời router hay nạp lại mạch. Ghi bằng `tools/csi_logger.py`, tính bằng `tools/so_sanh_router.py`. Nếu B2 không ít báo sai hơn C thì lý do số 1 ở mục 2 chưa được chứng minh, đội phải đo thêm hoặc xem lại. Một lần đo ở một phòng chưa đủ để kết luận chung.

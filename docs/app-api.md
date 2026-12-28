# API cho app SafeNest

App SafeNest là **app Android** do đội tự làm: **Khang** thiết kế giao diện, **Phulpe** viết code. File này chỉ mô tả phần đã có sẵn ở phía hub (hiện là `demo/app.py`) để app lấy cảnh báo và gửi phản hồi.

SafeNest không dùng dịch vụ nhắn tin bên thứ ba (Telegram, Zalo...). Cảnh báo đi thẳng từ hub tới app của đội.

## Chạy hub để app kết nối

```powershell
.venv\Scripts\python demo\app.py --sim --mute --host 0.0.0.0 --http-port 8000
```

- `--host 0.0.0.0` cho điện thoại cùng mạng Wi-Fi mở được, ví dụ `http://192.168.1.20:8000`. Mặc định là `127.0.0.1`, khi đó chỉ chính máy chạy hub mới mở được.
- **Chưa có mật khẩu hay mã hóa.** Chỉ mở `0.0.0.0` trong Wi-Fi tin cậy. Bản sản phẩm cần thêm xác thực và HTTPS.
- Khi chạy `--sim` hoặc `--replay`, mọi cảnh báo có `"simulated": true`. App phải hiện rõ là dữ liệu mô phỏng.

## `GET /alerts?since=<id>`

Trả các cảnh báo có `id` lớn hơn `since`. Lần đầu gửi `since=0`, các lần sau gửi `last_id` của lần trước. Hiện app phải tự hỏi lại định kỳ (gợi ý 2 giây một lần). Hub giữ 200 cảnh báo gần nhất.

```json
{
  "alerts": [
    {
      "id": 7,
      "time": "2026-12-28T10:15:02+07:00",
      "event": "alert_l2",
      "severity": "khan_cap",
      "area": "nhà tắm / nhà vệ sinh",
      "source": "sim",
      "simulated": true,
      "text": "[MÔ PHỎNG] Bậc 2: không ai phản hồi, báo người thân"
    }
  ],
  "last_id": 7
}
```

| `event` | `severity` | Ý nghĩa |
|---|---|---|
| `alert_l1` | `canh_bao` | Bậc 1: bất động quá lâu, chuông trong nhà đang kêu |
| `alert_l2` | `khan_cap` | Bậc 2: không ai bấm "Đã kiểm tra", phải báo người thân |
| `ack_confirmed` | `da_xu_ly` | Có người đã kiểm tra |
| `ack_false_alarm` | `da_xu_ly` | Có người đánh dấu báo nhầm |
| `resolved_by_motion` | `da_xu_ly` | Có cử động trở lại, cảnh báo tự tắt |
| `resolved_empty` | `da_xu_ly` | Phòng được xác nhận trống, cảnh báo tắt |

`source` là `live` (ESP32 thật), `sim` (mô phỏng) hoặc `replay` (phát lại bản ghi). Sau này có thể thêm `event` mới, nên app phải bỏ qua những `event` nó không biết, không được báo lỗi.

## `POST /command`

Header bắt buộc `Content-Type: application/json`.

| Body | Tác dụng |
|---|---|
| `{"name": "ack"}` | Người nhà đã kiểm tra: tắt chuông, dừng leo thang |
| `{"name": "false_alarm"}` | Báo nhầm: tắt chuông, ghi lại để chỉnh ngưỡng |

Trả `200 {}` nếu nhận lệnh, `400 {}` nếu lệnh sai.

## `GET /state`

Toàn bộ trạng thái mà trang demo đang dùng: trạng thái, mức cử động, nhật ký… Có trường `last_alert_id` để app biết có cảnh báo mới hay không. Các trường khác có thể đổi theo giao diện demo, nên app chỉ nên dựa vào `/alerts` và `/command`.

## Chưa có, cần bàn trong đội

- Báo khi app chạy nền. Trên Android, cách thông thường là Firebase Cloud Messaging (dịch vụ của Google, tức là bên thứ ba). Cách không dùng bên thứ ba: một foreground service có thông báo cố định, giữ kết nối và hỏi `/alerts` định kỳ khi điện thoại ở cùng Wi-Fi với hub. Nếu chọn FCM thì phải ghi vào `quyet-dinh.md`.
- Android 9 trở lên chặn HTTP thường theo mặc định. Khi thử với hub trong mạng nhà, cần khai báo `network_security_config` cho địa chỉ của hub. Bản sản phẩm nên dùng HTTPS.
- Đăng nhập, ghép điện thoại với hub, nhiều người nhà nhận cùng lúc.
- CORS: app Android gốc không cần. Chỉ cần khi sau này làm thêm bản web chạy ở địa chỉ khác hub.
- Kết nối khi điện thoại ở ngoài mạng nhà: cần máy chủ của đội (thư mục `server/`).

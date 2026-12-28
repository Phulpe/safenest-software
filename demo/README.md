# Demo SafeNest cho buổi phỏng vấn

Chương trình đọc CSI từ một ESP32, vẽ mức cử động, kêu chuông trên laptop khi không còn cử động, rồi đưa cảnh báo bậc 2 sang app SafeNest nếu không ai bấm "Đã kiểm tra". Demo không dùng Telegram hay dịch vụ bên thứ ba nào.

## Cài một lần

Chạy trong thư mục gốc của repo:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Chạy

Thử phần mềm, không cần ESP32:

```powershell
.venv\Scripts\python demo\app.py --sim
```

ESP32 thật, đồng thời ghi lại (đổi `COM5` theo máy của bạn):

```powershell
.venv\Scripts\python demo\app.py --port COM5 --record
```

Phát lại một bản ghi thật khi phần cứng gặp sự cố:

```powershell
.venv\Scripts\python demo\app.py --replay data\raw\demo\TEN_FILE.csv
```

Sau đó mở http://127.0.0.1:8000. Khi mô phỏng hoặc phát lại, trang luôn hiện dải vàng ghi rõ nguồn dữ liệu.

Tùy chọn: `--zone phong_ngu` (luật phòng ngủ, xem bên dưới), `--still 20` (giây không cử động trước khi kêu chuông), `--ack 10` (giây chờ phản hồi), `--area "tên"` (tên hiển thị, mặc định theo luật đang chọn), `--mute`, `--host 0.0.0.0` (cho điện thoại cùng Wi-Fi mở được, chưa có mật khẩu).

## Nạp ESP32

Theo `firmware/README.md`, dùng ví dụ `csi_recv_router` của Espressif. Bo có hai cổng USB-C: cắm vào cổng ghi UART hoặc COM. Đóng `idf.py monitor` trước khi chạy demo, vì mỗi lúc chỉ một chương trình mở được cổng.

## Cảnh báo cho app

Mỗi lần có bậc 1, bậc 2, hoặc cảnh báo được tắt, demo thêm một mục vào `GET /alerts`. App Android SafeNest (Khang thiết kế, Phulpe viết code, xem `app/README.md`) đọc từ đó và gửi "Đã kiểm tra" qua `POST /command`. Chi tiết ở [docs/app-api.md](../docs/app-api.md).

Xem thử khi demo đang chạy: http://127.0.0.1:8000/alerts?since=0

## Kịch bản trình diễn

1. Đặt router và ESP32 bên ngoài, ở hai phía của nhà tắm, sao cho người nằm giữa đường truyền. Không đặt thiết bị điện hay dây ở nơi nước bắn tới. Laptop và người điều khiển ở xa khu vực đó, tốt nhất là ngoài phòng: cử động của người điều khiển cũng bị đo.
2. Lau khô sàn, tắt vòi sen và quạt hút, đóng cửa như lúc sẽ trình diễn. Để phòng trống, bấm "Hiệu chuẩn phòng trống", chờ 15 giây.
3. Một người đi vào. Trang chuyển sang "Có người, đang cử động".
4. Người đó từ từ nằm xuống nệm hoặc ngồi yên; người trẻ trong đội đóng vai, không ngã thật. Nhà tắm quá hẹp thì diễn ở phòng khác và nói rõ là mô phỏng nhà tắm. Sau 20 giây chuông kêu.
5. Không bấm gì. Sau 10 giây nữa, cảnh báo bậc 2 xuất hiện ở `/alerts` để app báo người thân. Chưa có app thì mở trang `/alerts` trên điện thoại.
6. Làm lại, lần này bấm "Đã kiểm tra" để cho thấy cảnh báo dừng ở bậc 1.

Nếu đi lại mà không vượt đường đỏ, giảm ngưỡng. Nếu phòng trống mà vượt, tăng ngưỡng hoặc hiệu chuẩn lại. Hiệu chuẩn lại mỗi khi xê dịch router, ESP32 hay đồ đạc.

## Luật phân biệt ngủ và té xỉu

Chọn "Nhà vệ sinh" hoặc "Phòng ngủ" trên trang, hoặc thêm `--zone phong_ngu` khi chạy. Nút này đổi luật, không giúp ESP32 biết người đang ở phòng nào.

| Nơi | Dấu hiệu | Chuông kêu sau (với `--still 20`) |
|---|---|---|
| Nhà vệ sinh | Im | 20 giây |
| Phòng ngủ, ban đêm | Cử động yếu dần từ 3 giây trở lên rồi im: giống đi ngủ | 120 giây |
| Phòng ngủ, ban đêm | Đang ngủ, cử động dưới khoảng 8 giây rồi im: trở mình | 120 giây, đếm lại từ đầu |
| Phòng ngủ, ban đêm | Im đột ngột, hoặc không rõ cách nằm xuống | 40 giây |
| Phòng ngủ, ban ngày | Im | 40 giây |

Ban đêm là từ 21 giờ tới trước 6 giờ. Khi trình diễn ban ngày, bấm "Giả lập đêm"; trang sẽ ghi rõ là giả lập. Chỉ đổi được luật và giờ khi không đang đếm hay báo động. Bấm "Phòng đã trống" trước nếu cần.

Để thử bằng mô phỏng: hiệu chuẩn, chọn "Phòng ngủ" và "Giả lập đêm", bấm "Đi lại" vài giây, rồi bấm "Im đột ngột" hoặc "Nằm xuống từ từ".

Khi thử thật, làm mỗi kiểu nằm xuống nhiều lần và xem lý do trong Nhật ký. Nếu nằm xuống bình thường hay bị ghi là "im đột ngột", chỉnh `settle_s` trong `engine.py`.

## Giới hạn phải nói rõ

- Luật ngủ và té xỉu mới chạy trên CSI giả được dựng theo đúng giả định của luật. Chưa biết nó có đúng với người thật không.
- Người ngã từ từ vào ban đêm, hoặc ngất khi đang ngủ, bị coi là ngủ và báo muộn. Người vừa dậy rồi ngã trong vòng khoảng 8 giây cũng vậy.

- 20 giây và 10 giây là thời gian rút ngắn để trình diễn.
- Demo đo cử động. Nó suy ra "bất động" từ việc vừa có cử động rồi dừng lại, nên không phân biệt được người nằm yên với người đã ra khỏi phòng. Khi có người ra, bấm "Phòng đã trống".
- Nước chảy, rèm và quạt hút có thể bị đo thành cử động. Khi đó đồng hồ không chạy và demo có thể **bỏ sót** người bất động. Phải thử riêng lúc bật vòi sen và quạt.
- Cử động phải kéo dài khoảng 2 đến 3 giây mới xóa đồng hồ. Vì vậy người ngồi yên, thỉnh thoảng nhúc nhích ngắn, vẫn có thể làm chuông kêu.
- Dòng "Dao động giống nhịp thở" chỉ để thử nghiệm, không bật hay tắt cảnh báo. Nó cần khoảng 20 giây không cử động. Quạt có thể tạo dao động giống nhịp thở, và "không thấy" không có nghĩa là phòng trống. Muốn thấy dòng này trước khi chuông kêu, chạy với `--still 40`.
- Demo chưa học thói quen từng nhà, và chỉ theo dõi một khu vực.
- Ngưỡng mới được thử với dữ liệu mô phỏng. Chưa có số đo độ chính xác nào.

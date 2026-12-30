# SafeNest

Phát hiện người ở nhà một mình nằm bất động bất thường bằng Wi-Fi CSI (ESP32), không camera, không thiết bị đeo. Dự án dự thi P-Innovation 2027 (PTIT).

## Dành cho ai
Ba nhóm có chung một vấn đề: gặp chuyện khi ở nhà một mình mà không ai biết.
1. **Người lớn tuổi** (từ 60 tuổi) sống một mình hoặc ở nhà một mình ban ngày.
2. **Người có bệnh nền, mới phẫu thuật, mới sinh hoặc khó đi lại.**
3. **Người khỏe mạnh sống một mình**, như sinh viên ở trọ và người đi làm.

Đội mở rộng từ người lớn tuổi sang ba nhóm ngày 28/12/2026 (xem `quyet-dinh.md`). Đội đang khảo sát để biết nhóm nào cần nhất. Slide và một số tài liệu viết trước ngày này chỉ nói về người lớn tuổi.

## Hai repo của đội C0mT4m367AI
| Repo | Người phụ trách | Nội dung |
|---|---|---|
| Repo này | Phúc | Nghiên cứu y sinh và model, phần mềm demo và phân tích, bảng so sánh, nhật ký quyết định |
| [safenest-firmware](https://github.com/Vuduykhang2306/safenest-firmware) | Khang | Firmware ESP32-S3 đo cử động bằng sóng Wi-Fi |

Bản vẽ hệ thống trong `so-do/` là của chung cả đội.

## Cách bố trí
Hai router chạy song song. Router nhà cho cả nhà lên mạng như bình thường. Một router cũ chỉ phát sóng đo cho mạch ESP32-S3. Đội chọn cách này ngày 30/12/2026, chưa đo so sánh với cách dùng chung router nhà. Xem `docs/hai-router.md`.

## Tình trạng (28/12/2026)
| Phần | Tình trạng |
|---|---|
| Mạch ESP32-S3 thu sóng Wi-Fi, thấy cử động | Đã chạy trên mạch thật, code ở [repo firmware](https://github.com/Vuduykhang2306/safenest-firmware). Bản ghi và số đo chưa có trong repo này |
| Nối firmware của Khang với phần mềm demo | Chưa làm. Firmware gửi mức cử động đã tính sẵn, còn demo đang đọc CSI thô |
| Đếm thời gian nằm im, chuông, cảnh báo hai bậc | Đã có code trong `demo/` và `hub/`, mới thử bằng dữ liệu mô phỏng |
| Phân biệt nằm yên với phòng trống | Chưa làm được, dự kiến thêm cảm biến cửa |
| Học thói quen từng nhà, app Android | Mới có thiết kế, chưa có code |
| Độ chính xác | Chưa đo |

Repo này là bản dành cho ban tổ chức. Lịch sử commit giữ nguyên ngày giờ; ghi chú nội bộ và thông tin liên hệ cá nhân đã được lược bỏ. Đội có dùng trợ lý AI (Claude), ghi trong lời commit và đầu các tài liệu nghiên cứu.

## Cấu trúc
| Thư mục | Nội dung |
|---|---|
| `firmware/` | Hướng dẫn nạp ví dụ esp-csi của Espressif để thu CSI thô cho demo và phân tích. Firmware của đội ở [repo của Khang](https://github.com/Vuduykhang2306/safenest-firmware) |
| `tools/` | `csi_logger.py`: ghi CSI từ cổng serial ra file, kèm nhãn và mốc thời gian |
| `ml/` | `baseline.py`: đặc trưng cử động hoặc nhịp thở, đánh giá chia theo ngày. `breathing.py`: dò dao động giống nhịp thở |
| `hub/` | `state_machine.py`: máy trạng thái "có người → nằm yên → cảnh báo nấc thang" |
| `demo/` | Demo thời gian thực cho phỏng vấn: biểu đồ, chuông, API cảnh báo cho app. Xem `demo/README.md` |
| `app/` | App SafeNest của đội cho người nhà, thay Telegram. App Android, chưa có code. API ở `docs/app-api.md` |
| `server/` | Máy chủ cảnh báo khi điện thoại ở ngoài mạng nhà (chưa làm) |
| `data/` | `sessions.csv` (nhật ký phiên thu). `raw/`, `processed/` **không đưa lên git** |
| `nhat-ky/`, `quyet-dinh.md` | Nhật ký làm việc và nhật ký quyết định |
| `bao-cao/`, `minh-chung/` | Báo cáo và ảnh/video minh chứng |
| `so-do/` | Bản vẽ hệ thống draw.io (8 trang, gồm app mẫu). Ghi chú ở `app/ghi-chu-ban-ve.md` |
| `tests/` | Kiểm thử không cần phần cứng |
| `docs/` | Nghiên cứu, kế hoạch kỹ thuật, slide, bảng số liệu đã kiểm chứng |
| `tai-lieu-phong-van/` | Bảng so sánh với ba sản phẩm gần nhất |

## Cài đặt
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Quy trình thu một phiên
1. Flash ESP32 theo `firmware/README.md`, cắm vào laptop, xem cổng (ví dụ `COM5`).
2. Chạy, mỗi phiên **một trạng thái**:
   ```
   python tools/csi_logger.py --port COM5 --label nam_yen --area phong_ngu --minutes 10 --who T
   ```
   Nhãn hợp lệ: `phong_trong`, `di_lai`, `ngoi_yen`, `dung_yen`, `nam_yen`, `nhieu`.
3. Script tự ghi file vào `data/raw/` và thêm một dòng vào `data/sessions.csv`. Điền thêm cột `ghi_chu` nếu có điều bất thường.
4. Phân tích: `python ml/baseline.py --feature motion` và `python ml/baseline.py --feature breath` (đánh giá chia train/test theo **ngày**, không chia ngẫu nhiên).

## Nguyên tắc
- Đo trước, xây sau. Chưa có số đo thì không nói độ chính xác.
- CSI thô chỉ nằm trên máy của đội, không đẩy lên GitHub.
- Mỗi quyết định thiết kế ghi vào `quyet-dinh.md`.

## Kiểm thử
```
python -m unittest discover -s tests
```

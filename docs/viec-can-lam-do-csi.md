# Việc cần làm: đo CSI lấy dữ liệu cho model học

Ghi ngày 28/12/2026 · Phulpe. **Trạng thái: chưa bắt đầu.** `data/sessions.csv` chưa có phiên nào.

Mục tiêu theo thứ tự:
1. Trả lời câu hỏi của Mốc A: CSI có phân biệt được **nằm yên** với **phòng trống** không?
2. Nếu có, thu tiếp động tác ngã giả và động tác dễ nhầm cho model Random Forest.

Số phút và số lần dưới đây là đề xuất để bắt đầu, chưa phải con số đã chứng minh là đủ.

## Bước 1. Chuẩn bị
- [ ] Đủ đồ: 1 mạch ESP32-S3, router cũ dùng riêng làm nguồn sóng đo (cấu hình theo `hai-router.md`), cáp USB **truyền được dữ liệu**, laptop, nệm, thước dây. Router phát, ESP32 thu, nên chỉ cần 1 mạch cho mỗi vị trí đo.
- [ ] Chốt firmware: Arduino hay ESP-IDF (`firmware/README.md`). Cách ít việc nhất là nạp nguyên ví dụ `csi_recv_router` của Espressif trên laptop cũ, vì máy đó đã cài ESP-IDF. Đi đường Arduino thì phải tự viết sketch thu CSI.
- [ ] Cố định kênh Wi-Fi của router. Không đổi cấu hình router giữa các buổi.
- [ ] Đặt router và mạch sao cho đường sóng đi chéo qua chỗ dễ ngã. Chụp ảnh, đo khoảng cách và độ cao, đánh dấu băng keo để lần sau đặt lại đúng chỗ.
- [ ] Điện an toàn: laptop, nguồn và mạch để ngoài vùng nước bắn. Không cầm thiết bị cắm điện khi tay ướt.
- [ ] Người tham gia đồng ý trước. Dùng **mã** (`N1`, `N2`) thay tên thật, vì `data/sessions.csv` được đưa lên GitHub.

## Bước 2. Đo thử 2 phút
- [ ] Chạy (đổi `COM5` thành cổng thật):

```powershell
.\.venv\Scripts\python.exe tools\csi_logger.py --port COM5 --label phong_trong --area nha_tam --minutes 2 --router "ten-router" --channel 6 --node "vi-tri-A"
```

- [ ] Kiểm tra số dòng: đích khoảng 100 gói mỗi giây, tức khoảng 12.000 dòng trong 2 phút. Thiếu nhiều hoặc có nhiều dòng hỏng thì sửa trước, chưa thu tiếp.
- [ ] Đo thêm 2 phút `di_lai`. Biên độ phải dao động rõ hơn phòng trống. Nếu không thì đổi chỗ hoặc xoay mạch.

## Bước 3. Thu trạng thái cơ bản (công cụ hiện có làm được ngay)
Mỗi phiên một trạng thái. Người vận hành đứng ngoài phòng, đóng cửa. Người diễn vào đúng tư thế rồi mới bấm ghi.

| Nhãn | Làm gì | Mỗi ngày |
|---|---|---|
| `phong_trong` | Không có ai, đóng cửa | 3 × 10 phút: đầu, giữa, cuối buổi |
| `di_lai` | Đi lại bình thường | 5 phút |
| `dung_yen` | Đứng yên | 5 phút |
| `ngoi_yen` | Ngồi yên trên bồn cầu | 10 phút |
| `nam_yen` | Nằm im trên nệm sát sàn | 3 vị trí × 10 phút |
| `nhieu` | Phòng trống, bật quạt. Ghi `--note quat` | 10 phút |
| `nhieu` | Phòng trống, mở vòi sen. Ghi `--note nuoc_chay` | 10 phút |

Tổng khoảng 100 phút ghi mỗi ngày.

- [ ] Thu ít nhất **3 ngày khác nhau**. Công cụ đánh giá chia theo ngày và cần tối thiểu 2 ngày.
- [ ] Xen kẽ thứ tự, không thu hết phòng trống rồi mới thu nằm yên. Nếu không, model có thể học sự trôi của sóng theo giờ thay vì học có người hay không.
- [ ] Có ít nhất 2–3 người, khác vóc dáng.
- [ ] Một lần để phòng trống liên tục 2–4 giờ, xem mức nền trôi bao nhiêu.

## Bước 4. Kiểm tra kết quả, quyết định đi tiếp
- [ ] Chạy hai lệnh:

```powershell
.\.venv\Scripts\python.exe ml\baseline.py --a phong_trong --b nam_yen --feature motion
```

```powershell
.\.venv\Scripts\python.exe ml\baseline.py --a phong_trong --b nam_yen --feature breath
```

- [ ] Ghi kết quả vào `nhat-ky/`, kể cả khi xấu. Độ chính xác cân bằng quanh 50% nghĩa là như đoán bừa: đổi vị trí hoặc độ cao mạch rồi đo lại, chưa sang bước 5.

## Bước 5. Sửa công cụ ghi trước khi thu động tác ngã
`tools/csi_logger.py` hiện **chưa thu được** phần này:
- [ ] Thêm nhãn: `nga_nhanh`, `guc_ngoi`, `ngoi_xuong`, `cui_nhat_do`, `tam_dung`, `co_giat_gia`, `nhieu_quat`, `nuoc_chay`.
- [ ] Thêm phím đánh dấu **thời điểm** xảy ra động tác. Hiện cả file chỉ có một nhãn, trong khi cú ngã chỉ kéo dài khoảng 1 giây.
- [ ] Ghi cả dòng `DOOR` của cảm biến cửa. Hiện công cụ bỏ mọi dòng không phải `CSI_DATA`.
- [ ] Thêm test đi kèm.

## Bước 6. Thu động tác ngã giả và động tác dễ nhầm
- [ ] Chỉ người trẻ khỏe trong đội diễn, trên nệm, sàn khô, luôn có người trông. **Không nhờ người cao tuổi diễn, không ngã thật.**
- [ ] Mỗi lần diễn: đứng hoặc ngồi 10 giây → làm động tác → giữ nguyên 60 giây.
- [ ] Mỗi động tác khoảng 20 lần mỗi người, chia ra nhiều ngày và nhiều vị trí:
  - Nguy hiểm: `nga_nhanh`, `guc_ngoi`.
  - Dễ nhầm: `ngoi_xuong`, `cui_nhat_do`, `tam_dung`. Phần này quan trọng ngang phần trên, vì dùng để đo báo nhầm.
- [ ] Lặp lại một phần khi bật quạt, và khi vòi sen chảy vào chỗ không có người và nệm.
- [ ] Lặp lại ở ít nhất một nhà khác, vì model hay kém đi khi đổi phòng.

## Bước 7. Sau mỗi buổi
- [ ] Xem lại `data/sessions.csv`, ghi chú điều bất thường (có người đi ngang, router khởi động lại).
- [ ] Sao lưu `data/raw/` sang ổ riêng của đội. **Không đưa CSI thô lên GitHub.**
- [ ] Phiên lỗi thì ghi rõ là lỗi, không xóa lặng lẽ.

## Bước 8. Cho model học
- [ ] Cắt cửa sổ, tính đặc trưng, huấn luyện Random Forest (`docs/nghien-cuu-model.md`).
- [ ] Đánh giá chia theo **ngày**, rồi bỏ-một-nhà. Không trộn ngẫu nhiên.
- [ ] Báo ba số: độ nhạy theo từng kịch bản, số báo nhầm, độ trễ. Ghi rõ là **kết quả diễn tập**, không gọi là độ chính xác phát hiện ngã thật.

## Cần đội trả lời
1. Ai giữ mạch và lo firmware? Dùng Arduino hay ESP-IDF?
2. Đo ở nhà tắm của ai, những ngày nào?
3. Ai sửa `tools/csi_logger.py` (bước 5)?

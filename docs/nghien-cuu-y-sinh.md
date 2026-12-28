# Nghiên cứu y sinh: các tình huống nguy hiểm trong nhà tắm và cách học máy nhận ra

**Ngày:** 28/12/2026 · **Phụ trách:** Phulpe · **Người viết:** Claude · **Trạng thái:** bản đầu, cần đội đọc lại.

**Số đã đối chiếu với bài gốc** (28/12/2026) nằm ở `so-lieu-dung-duoc.md` trên nhánh `workspace`. Số nào không có ở đó thì chưa được kiểm chứng.

**Lưu ý quan trọng:**
- SafeNest **không chẩn đoán bệnh**. Nghiên cứu này chỉ để hiểu các ca nguy hiểm trông thế nào qua sóng Wi-Fi và cảm biến cửa, từ đó thiết kế cảnh báo cho đúng.
- Số liệu lấy từ các bài báo nêu ở cuối file. Phần lớn là nghiên cứu nhỏ, hồi cứu, hoặc làm ở nước khác. Trước khi đưa con số nào vào hồ sơ, phải mở bài gốc kiểm tra rồi chép vào `so-lieu-dung-duoc.md` (nhánh `workspace`).

## 1. Vì sao là nhà tắm

- **Ngã trong nhà tắm dễ bị thương hơn.** Một nghiên cứu theo dõi 783 lần ngã trong nhà của người cao tuổi nguy cơ cao (thử nghiệm SAFE, Mỹ): ngã ở nhà tắm có khả năng gây chấn thương **gấp khoảng 2,4 lần** ngã ở phòng khách.
- **Chấn thương quanh bồn cầu tăng mạnh theo tuổi.** Theo CDC (Mỹ, 2008), từ 85 tuổi trở lên, 51,7% chấn thương trong nhà tắm xảy ra ở chỗ bồn cầu hoặc gần đó, và 81% chấn thương trong nhà tắm là do ngã.
- **Nhà tắm là nơi kín, ít người vào.** Người gặp nạn trong đó thường bị phát hiện muộn. Đó chính là khoảng trống SafeNest nhắm tới.

## 2. Các tình huống nguy hiểm

| Tình huống | Chuyện gì xảy ra | Vì sao hay xảy ra ở nhà tắm | Trông thế nào qua cảm biến | Mức khẩn |
|---|---|---|---|---|
| **Ngã rồi không tự dậy được** ("long lie") | Ngã, không đứng lên được, nằm trên sàn | Sàn ướt, phải đứng lên ngồi xuống, xoay người | Một cú cử động mạnh và ngắn, sau đó im hoặc chỉ cử động yếu kéo dài. Cửa vẫn đóng | Nằm trên sàn **hơn 1 giờ** là mốc nguy hiểm. Tiêu cơ vân (rhabdomyolysis) có thể dẫn tới suy thận. Một nghiên cứu ở Pháp: khoảng 90% ca tiêu cơ vân ở người từ 70 tuổi là do nằm lâu sau ngã, tử vong 30 ngày khoảng 10,5% (bệnh nhân nằm viện) |
| **Ngất** (tụt huyết áp tư thế, ngất khi đi tiểu hoặc đại tiện, tắm nước nóng) | Mất ý thức vài giây đến vài phút, gục xuống, thường tự tỉnh lại | Đứng dậy nhanh khỏi bồn cầu, rặn, nước nóng làm giãn mạch. Theo một tổng quan, tụt huyết áp tư thế gặp ở tới 30% người trên 75 tuổi | Gục xuống đột ngột, im một lúc. **Nếu tỉnh lại thì có cử động trở lại** | Nguy hiểm chủ yếu do chấn thương đầu khi ngã, hoặc đuối nước nếu ngất trong bồn |
| **Ngừng tim, rối loạn nhịp** | Tim ngừng bơm máu. Khoảng một nửa số ca có kiểu thở ngáp (agonal) vài phút đầu, sau đó ngừng thở | Rặn mạnh, nước nóng. Ở Nhật, một khảo sát cho thấy khoảng 33% sự cố liên quan đến tắm là ngừng tim. Ngừng tim khi đi vệ sinh cũng không hiếm | Gục đột ngột, có thể vài cử động hoặc thở ngáp ngắn, rồi **im hoàn toàn, không còn nhịp thở** | **Khẩn nhất: tính bằng phút.** SafeNest chỉ có thể báo sớm để người thân tới hoặc gọi 115, không thay được cấp cứu |
| **Đột quỵ** | Yếu hoặc liệt nửa người, nói khó, có thể ngã | Rặn, thay đổi huyết áp khi tắm. Một nghiên cứu Nhật ghi nhận 78 ca đột quỵ xảy ra khi đang tắm | Có thể ngã hoặc ngồi gục. **Vẫn thở, có thể còn cử động yếu** nhưng không đứng dậy ra ngoài được | Khẩn, vì điều trị càng sớm càng tốt |
| **Co giật** (động kinh, hạ đường huyết nặng…) | Cử động mạnh, nhịp nhàng, thường 1–3 phút, sau đó lơ mơ hoặc im | Không đặc trưng cho nhà tắm, nhưng nguy hiểm vì sàn cứng và nước | **Cử động mạnh, đều, kéo dài bất thường**, rồi im | Khẩn nếu kéo dài hoặc xảy ra trong nước |
| **Mệt lả, hạ đường huyết, mất nước** | Yếu dần, ngồi hoặc nằm lâu không đứng dậy | Ở lâu trong phòng nóng ẩm | Cử động **yếu dần**, ở trong phòng lâu hơn bình thường | Tùy mức độ |

**Bối cảnh Việt Nam:** nhà ở Việt Nam chủ yếu tắm vòi sen, ít bồn ngâm (giả định, cần kiểm chứng bằng khảo sát của đội). Vì vậy ngã và ngất quanh bồn cầu và chỗ tắm đứng có lẽ quan trọng hơn đuối nước trong bồn như các nghiên cứu Nhật mô tả.

## 3. Điều rút ra: dấu hiệu chung, không cần nhận ra từng bệnh

Gần như mọi tình huống trên đều **kết thúc giống nhau**: người **đã vào nhà tắm, cửa đóng, không ra, và cử động ít hơn hoặc ngắn hơn hẳn bình thường**. Vì vậy:

- **Tín hiệu chính** (luật an toàn, luôn bật) là "đã vào mà chưa ra, im quá lâu". Đây đúng là thiết kế trong bản vẽ (trang 3) và `demo/`. Không cần biết là ngất, đột quỵ hay ngừng tim mới báo.
- **Tín hiệu phụ** chỉ được **rút ngắn** thời gian chờ, không bao giờ được kéo dài hay tắt cảnh báo:
  1. **Cú cử động mạnh đột ngột rồi im ngay** → nghi ngã hoặc gục → báo sớm hơn. `demo/` đã có ý này ("im đột ngột" ở luật phòng ngủ).
  2. **Cử động mạnh nhịp nhàng kéo dài bất thường** → nghi co giật → báo.
  3. **Đang thấy nhịp thở rồi mất hẳn** → nghi ngừng thở → báo ngay. Tín hiệu này còn là **thử nghiệm**, chưa được dùng (theo `quyet-dinh.md` ngày 26/12).
- **Không suy ngược.** "Còn cử động" hay "còn thấy nhịp thở" **không có nghĩa là an toàn**. Người đột quỵ vẫn thở và cử động yếu. Vì vậy hết thời gian chờ thì vẫn phải báo.

## 4. Sóng Wi-Fi (CSI) và cảm biến cửa đo được gì

| Dấu hiệu | Đo được không | Mức tin cậy theo tài liệu |
|---|---|---|
| Có người vào hoặc ra | Cảm biến cửa | Cao (chỉ đếm cửa mở hoặc đóng, không đếm người) |
| Cử động lớn (đi lại, ngã) | CSI | Tốt sau khi hiệu chuẩn |
| Im, khi đã biết có người trong phòng | CSI + cửa | Tốt. Riêng CSI thì không phân biệt được người im với phòng trống (xem `docs/nghien-cuu-model.md`) |
| Cú ngã | CSI | Trong phòng thí nghiệm khoảng 80–94%. Khi đổi môi trường, FallDeFi giảm từ ~93% xuống ~80%. **Dễ nhầm với ngồi xuống.** Toàn là ngã giả do người trẻ đóng |
| Co giật | CSI | Một nghiên cứu (Korany & Mostofi 2021, ban đêm, trên giường): phát hiện 93,85%, báo nhầm 0,97%. Chưa thử ở nhà tắm |
| Nhịp thở | CSI | Chỉ mới có thí nghiệm nhỏ, có kiểm soát. Quạt và nước chảy gây nhiễu |
| Thở ngáp (dấu hiệu ngừng tim) | Chưa có nghiên cứu nào dùng Wi-Fi. Các nghiên cứu hiện có đều dùng **âm thanh** (micro), mà SafeNest không dùng micro | Không có |
| Nhịp tim | Ngoài khả năng của ESP32 trong nhà tắm | Không có |

## 5. Học máy phát hiện thế nào cho đúng

### Vấn đề lớn nhất: không có dữ liệu sự cố thật
- Ngã thật rất hiếm và khó ghi lại. Phần lớn nghiên cứu ngã thật có dưới 30 lần ngã. Một nghiên cứu lớn dùng 143 lần ngã thật của 40 người từ bộ FARSEEING, bằng cảm biến đeo, không phải Wi-Fi.
- **Mô hình học từ ngã giả có thể sụp đổ khi gặp ngã thật.** Một thiết bị đạt độ nhạy khoảng 94% trên ngã giả, nhưng chỉ còn **25%** trên ngã thật (Palmerini 2020). Một tổng quan khác: 13 cách phát hiện ngã có độ nhạy trung bình 91% trên ngã giả, chỉ còn 57% trên ngã thật.
- Ngất, đột quỵ, ngừng tim lại càng không thể đóng giả hay thu thập.

→ **Kết luận:** không nên để một model học máy "nhận ra bệnh" quyết định có báo hay không. Học máy chỉ nên **học thói quen** và **làm tín hiệu phụ để báo sớm hơn**.

### Ba lớp đề xuất

| Lớp | Làm gì | Loại học máy | Có cần nhãn | Quyền với cảnh báo |
|---|---|---|---|---|
| **1. Luật an toàn** | Cửa đóng + im quá ngưỡng → báo. Kèm một **trần tối đa** cố định | Không | Không | **Luôn báo.** Không lớp nào tắt được lớp này |
| **2. Học thói quen từng nhà** | Học bà thường ở nhà tắm bao lâu, vào giờ nào, và im bao lâu là bình thường. Ngưỡng là phân vị cao (ví dụ trung bình + 2 độ lệch chuẩn, như một nghiên cứu JMIR), nhưng **không vượt trần** của lớp 1. Học im lặng 14 ngày như bản vẽ | Thống kê, học không giám sát | Không (chỉ cần nhật ký sự kiện) | Chỉ được **hạ** ngưỡng so với trần |
| **3. Nhận ra dấu hiệu phụ** | (a) cú cử động mạnh đột ngột rồi im; (b) cử động nhịp nhàng kéo dài; (c) mất nhịp thở (sau này) | Có giám sát: Random Forest trên đặc trưng như FallDeFi dùng (độ dài sự kiện, entropy phổ, chiều fractal) cộng với đặc trưng `motion`, `breath` hiện có | Có: dữ liệu diễn tập | Chỉ được **rút ngắn** thời gian chờ |

Lớp 2 còn cho **thông tin chậm** để đưa vào báo cáo tuần, không dùng cho báo động. Ví dụ: số lần vào nhà tắm ban đêm tăng dần. Một nghiên cứu JMIR Aging thấy tín hiệu mạnh nhất là hoạt động nhà tắm từ 0 đến 6 giờ sáng, và tác giả liên hệ nó với nhiễm trùng tiểu. Chỉ được viết là "khác thường so với mọi tuần", **không được viết thành chẩn đoán**.

### Thu dữ liệu cho lớp 3
Người trẻ trong đội diễn trên nệm, như kế hoạch, không ngã thật. Gợi ý bộ nhãn:

| Nhãn | Diễn thế nào | Mục đích |
|---|---|---|
| `nga_nhanh` | Từ đứng khuỵu xuống nệm nhanh, rồi nằm im | Dấu hiệu (a) |
| `guc_ngoi` | Đang ngồi bồn cầu thì gục người, im | Ngất hoặc ngừng tim khi ngồi |
| `ngoi_xuong` | Ngồi xuống bồn cầu bình thường | Hay bị nhầm với ngã. Rất cần |
| `cui_nhat_do` | Cúi người nhặt đồ rồi đứng lên | Dễ nhầm |
| `co_giat_gia` | Rung tay chân đều 30–60 giây trên nệm | Dấu hiệu (b). Chỉ để thử đặc trưng, không có giá trị y khoa |
| `tam_dung` | Đứng tắm, có lúc đứng yên vài giây | Không được báo |
| `phong_trong`, `nhieu_quat`, `nuoc_chay` | Không có người, bật quạt, mở vòi sen | Đo báo nhầm |

Cách đánh giá giữ như quy tắc của dự án: chia theo ngày, rồi bỏ-một-nhà. Báo ba con số:
- độ nhạy theo từng kịch bản;
- số lần báo nhầm mỗi nhà mỗi tuần;
- độ trễ từ lúc bắt đầu im tới lúc chuông kêu.

**Không** gọi kết quả diễn tập là "độ chính xác phát hiện ngã thật".

## 6. Giới hạn phải nói thẳng với giám khảo
- SafeNest không biết người đó bị gì, chỉ biết là "ở trong nhà tắm, im quá lâu".
- Ngừng tim cần cứu trong vài phút. SafeNest chỉ rút ngắn thời gian phát hiện, không thay được người cấp cứu.
- Người đột quỵ hoặc mệt lả vẫn có thể cử động yếu, nên đồng hồ "im" có thể chạy chậm. Vì vậy cần thêm trần thời gian ở trong phòng (đã vào quá lâu mà chưa ra thì báo, dù còn cử động). **Điểm này chưa có trong `demo/` và bản vẽ. Nên bàn với đội.**
- Mọi con số độ chính xác trong tài liệu đều từ phòng thí nghiệm, người trẻ, ngã giả.

## 6b. Ngã rồi bất tỉnh nhiều giờ: khi nào ESP32-S3 (ăng-ten PCB) và học máy bắt được

### Trả lời ngắn
- **"Bất tỉnh nhiều giờ" không phải thứ học máy cần học.** Khi biết chắc có người trong phòng (nhờ cảm biến cửa), chỉ cần thấy họ im quá ngưỡng là báo được **trong vài phút**, không phải chờ vài giờ. Việc này do luật làm, không cần model.
- Học máy chỉ hữu ích ở **khoảnh khắc ngã**: một cú cử động mạnh, nhanh, rồi im hẳn. Nhận ra khoảnh khắc này thì báo sớm hơn. Ngoài ra, học máy còn giúp **không để nhiễu (nước chảy, quạt) che mất trạng thái im**.
- Những gì bắt được hay không phụ thuộc nhiều vào **chỗ đặt router và nút thu**, nhiều hơn là vào model.

### Bảng trường hợp

| Trường hợp | Bắt được không | Vì sao |
|---|---|---|
| Ngã **trên đường sóng** giữa router và nút thu, sau đó im hẳn, cửa đóng | **Có**, khá chắc | Lúc ngã, CSI thay đổi lớn trong khoảng 1 giây, rồi rơi về mức gần như phòng trống. Luật "cửa đóng + im" báo được. Model nhận ra cú ngã thì báo sớm hơn. Trong phòng thí nghiệm đạt 80–94%, nhưng khi đổi phòng giảm còn khoảng 80% (FallDeFi) |
| Ngã xong còn **cử động yếu** (cố gượng dậy, cựa quậy) | Có, nhờ luật | Cử động yếu và ngắn không đủ để xóa đồng hồ, vì `demo/` đòi cử động kéo dài khoảng 2 giây. Người cựa quậy liên tục thì đồng hồ có thể không chạy. Vì thế cần thêm **trần thời gian ở trong phòng** (mục 6) |
| **Gục từ từ** (trượt dựa tường, gục khi ngồi bồn cầu) | Luật bắt được. Model ngã thì **hay bỏ sót** | Động tác chậm giống ngồi xuống. Tài liệu ghi nhận đây là chỗ yếu của phát hiện ngã bằng Wi-Fi (WiFall, WmFall) |
| Người bất tỉnh **còn thở**, nằm trên đường sóng, gần nút thu, phòng yên | **Có thể** thấy nhịp thở | Chỉ mới có thí nghiệm nhỏ. Với ăng-ten PCB, chỉ đo biên độ, lại phụ thuộc tư thế nằm, nên **không ổn định trong nhiều giờ**. Chỉ dùng để xác nhận "còn người", **không** dùng để tắt cảnh báo |
| Ngã ở **góc khuất**: sau rèm, sau tường, ngoài đường sóng | Khó | Thân người nằm thấp, ngoài vùng sóng đi qua, nên CSI thay đổi rất ít. Lúc ngã vẫn có thể thấy cú cử động, nhưng yếu. Luật cửa + im vẫn báo được nếu CSI không bị nhiễu |
| **Vòi sen vẫn chảy** sau khi ngã | **Nguy cơ bỏ sót** | Nước chảy bị đo thành cử động liên tục, nên đồng hồ "im" không chạy. Đây là tình huống rất thật: ngã khi đang tắm. Cách xử lý: trần thời gian ở trong phòng, và model nhận ra "nước chảy đều" khác "người cử động" (xem dưới) |
| **Quạt hút, máy giặt** rung gần đó | Nguy cơ bỏ sót | Giống trường hợp nước chảy |
| Mạch **khởi động lại** hoặc **hiệu chuẩn lại** khi người đang nằm trên sàn | **Không**, nếu thiết kế sai | Mức nền mới sẽ "nuốt" luôn người nằm đó, coi như phòng trống. Sau khởi động lại, máy cũng quên là có người bên trong. Phải **cấm hiệu chuẩn lại khi cửa báo có người**, và **lưu trạng thái** (có người, đang đếm) vào bộ nhớ |
| Mức nền **trôi dần trong nhiều giờ** (nhiệt độ, độ ẩm, AGC) | Có thể sai sau vài giờ | Tài liệu cho thấy CSI trôi theo nhiệt độ và độ ẩm, và AGC làm biên độ nhảy. Cần chuẩn hóa theo tổng công suất (`breathing.py` đã làm) và **không cho mức nền tự cập nhật khi có người** |
| **Hai người** hoặc có thú cưng | Không phân biệt được | Cửa không đếm được người. Đã ghi ở trang 3 bản vẽ |
| Phân biệt **bất tỉnh** với **ngồi yên lặng lâu** | Không | Cả hai đều chỉ là "im". Phải dựa vào thời gian, và học thói quen từng nhà (lớp 2) |
| Nhịp tim, mức ý thức | Không | Ngoài khả năng của ESP32 |

### Điều kiện phần cứng với ESP32-S3 dùng ăng-ten PCB
- **Ăng-ten PCB có hướng.** Espressif viết rằng ăng-ten ngoài (IPEX) cho CSI tốt hơn ăng-ten PCB. Hướng của mạch quyết định vùng nào nhạy. Khi thử, xoay mạch theo vài hướng và ghi lại hướng tốt nhất. Mạch ESP32-S3-DevKitC-1**U** có đầu nối ăng-ten ngoài, đáng thử nếu bản PCB không đủ. Lưu ý: ăng-ten ngoài lắp hay đặt sai còn kém hơn ăng-ten PCB.
- **Người nằm trên sàn phải nằm trong vùng sóng.** Bản vẽ đặt nút thu "cao, chỗ khô". Nếu cả router và nút đều đặt cao, đường sóng đi qua ngang ngực người đứng nhưng **ở trên cao so với người nằm**, nên người nằm sàn có thể làm CSI thay đổi rất ít. Đây là giả định từ kiến thức sóng vô tuyến, tài liệu chưa đo. **Phải thử:** đặt đường sóng chéo qua chỗ dễ ngã (cạnh bồn cầu, chỗ tắm), ở vài độ cao. Đồng thời giữ an toàn điện: không để nước bắn tới.
- **Chip:** Espressif xếp chất lượng CSI là C5 > C6 > C3 ≈ S3. S3 dùng được nhưng không phải tốt nhất.
- **Gói tin phải đều**, khoảng 100 gói mỗi giây. Router bận hoặc đổi kênh sẽ làm mất gói. Mất gói phải được coi là **"không biết"**, không phải "im" (`demo/` đã làm như vậy).

### Học máy nên làm gì ở đây

| Việc | Đầu vào | Model | Được làm gì với cảnh báo |
|---|---|---|---|
| Nhận ra **cú ngã** (cử động mạnh đột ngột rồi im) | Cửa sổ khoảng 4 giây quanh sự kiện: độ lớn và độ dài cú cử động, entropy phổ, mức im ngay sau đó | Random Forest | Rút ngắn thời gian chờ |
| Nhận ra **nhiễu đều** (nước chảy, quạt) khác **người cử động** | Cửa sổ 10–30 giây: độ đều theo thời gian (người cử động thì từng đợt, nước chảy thì đều), phổ tần | Random Forest | Cho đồng hồ "im" tiếp tục chạy dù CSI "động". **Cẩn thận:** nhận sai thì báo nhầm khi người đang tắm bình thường, nên luôn kèm trần thời gian |
| Thấy **nhịp thở** của người nằm | Cửa sổ 30 giây, dải 0,1–0,5 Hz (`breathing.py`) | Ngưỡng hoặc Random Forest | Chỉ để ghi nhận và hiển thị, chưa dùng để báo |
| Học **thời gian bình thường** của từng nhà | Nhật ký các lần vào nhà tắm | Thống kê (phân vị) | Hạ ngưỡng, không vượt trần |

### Cách thử để biết nhà mình bắt được tới đâu
1. Người trẻ nằm trên nệm ở 4–5 vị trí trong nhà tắm (cạnh bồn cầu, chỗ tắm, sát cửa, góc), mỗi vị trí 5 phút nằm im. Thử ở 2–3 độ cao đặt nút thu. Ghi lại vị trí nào CSI còn thấy khác phòng trống, và có thấy nhịp thở không.
2. Diễn `nga_nhanh` và `guc_ngoi` ở các vị trí đó. Đo xem cú ngã có vượt ngưỡng không.
3. Lặp lại với vòi sen mở và quạt bật.
4. Để phòng trống liên tục 2–4 giờ, đếm báo nhầm và xem mức nền trôi bao nhiêu.
5. Rút điện mạch khi "có người" để thử: sau khi khởi động lại, máy có còn nhớ trạng thái không.

## 7. Việc tiếp theo (Phulpe)
1. Mở các bài gốc (mục Nguồn), kiểm tra lại những số định dùng, rồi chép vào `docs/so-lieu-dung-duoc.md`. Hiện file đó vẫn ghi "long lie" là chưa kiểm chứng. Bài BMC Geriatrics 2023 là nguồn tốt để kiểm.
2. Đề xuất với đội luật **trần thời gian ở trong phòng** (mục 6).
3. Hỏi ý kiến một bác sĩ hoặc điều dưỡng lão khoa về bảng ở mục 2 và các mốc thời gian.
4. Khi có mạch: thu bộ nhãn ở mục 5, rồi thử lớp 3 bằng Random Forest theo `docs/nghien-cuu-model.md`.

## Nguồn
- Thử nghiệm SAFE, hoàn cảnh ngã trong nhà: https://www.osti.gov/pages/biblio/1630057-circumstances-outcomes-falls-among-high-risk-community-dwelling-older-adults
- CDC MMWR, chấn thương trong nhà tắm: https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6022a1.htm
- Tiêu cơ vân ở người cao tuổi (BMC Geriatrics 2023): https://bmcgeriatr.biomedcentral.com/articles/10.1186/s12877-023-04620-8
- Tiêu cơ vân và người ngã (Journal of Paramedic Practice): https://www.paramedicpractice.com/content/features/rhabdomyolysis-and-elderly-fallers
- Nghiên cứu REED score, long lie hơn 1 giờ: https://clinicaltrials.gov/study/NCT07158554
- Tắm và đột tử (Circulation Journal): https://www.jstage.jst.go.jp/article/circj/81/8/81_CJ-17-0673/_html/-char/en
- Tử vong liên quan tắm, phòng ngừa: https://onlinelibrary.wiley.com/doi/10.1002/jgf2.17
- Yếu tố nguy cơ đột tử khi tắm nước nóng: https://www.sciencedirect.com/science/article/abs/pii/S0379073804003573
- Ngừng tim khi đi vệ sinh: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12359240/
- Ngất khi đi tiểu, đại tiện: https://www.medlink.com/articles/micturition-syncope-and-defecation-syncope
- Tụt huyết áp tư thế ở người cao tuổi: https://pmc.ncbi.nlm.nih.gov/articles/PMC4984568
- FallDeFi: https://dl.acm.org/doi/abs/10.1145/3161183
- WmFall (ngã và ngồi xuống): https://journals.sagepub.com/doi/full/10.1177/1550147718805718
- Phát hiện ngã bằng CSI trên ESP32: https://arxiv.org/pdf/2611.15532
- Học sâu phát hiện ngã bằng CSI: https://eprints.whiterose.ac.uk/id/eprint/202278/8/Deep_Learning_Based_Fall_Detection_Using_WiFi_Channel_State_Information.pdf
- Ngã thật và ngã giả: https://pmc.ncbi.nlm.nih.gov/articles/PMC6068511/
- FARSEEING, ngã thật: https://pmc.ncbi.nlm.nih.gov/articles/PMC7697900
- Đánh giá khi thiếu dữ liệu ngã thật: https://arxiv.org/pdf/2608.13197
- Phát hiện ngừng tim không tiếp xúc (âm thanh): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6584582/
- Phát hiện co giật ban đêm bằng Wi-Fi: https://arxiv.org/pdf/2103.13556
- Tổng quan cảm biến Wi-Fi cho sức khỏe: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9952765/
- Phát hiện bất thường trong sinh hoạt (JMIR): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9039812/
- Espressif, ESP-CSI (ăng-ten IPEX tốt hơn ăng-ten PCB có hướng; xếp hạng chip): https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/solution-introduction/esp-csi/esp-csi-solution.html
- Ăng-ten ESP32-S3-WROOM-1 so với ăng-ten ngoài, nhận biết hoạt động xuyên tường (arXiv 2401.01388): https://arxiv.org/html/2401.01388v1
- Ăng-ten ngoài không tự động tốt hơn: https://www.teachmemicro.com/adding-antenna-to-esp32/
- OpenCSI, mức nền nuốt người đang ở trong phòng, trôi theo giờ: https://arxiv.org/pdf/2607.26665
- AGC làm sai lệch CSI theo thời gian: https://arxiv.org/pdf/2605.26836
- CSI trôi theo nhiệt độ, độ ẩm: https://tu-chemnitz.de/informatik/CAS/publications/pdfs/Environmental2024.pdf
- Hoạt động nhà tắm ban đêm, theo dõi sa sút trí tuệ (JMIR Aging 2022). Kết quả tìm kiếm trả về hai bài, cần mở ra xem bài nào đúng: https://aging.jmir.org/2022/3/e38211 · https://aging.jmir.org/2022/2/e28260

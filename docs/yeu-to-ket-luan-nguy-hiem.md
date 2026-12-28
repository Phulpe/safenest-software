# Kết luận "có nguy hiểm" từ nhiều yếu tố: các yếu tố và model chạy tại chỗ

**Ngày:** 28/12/2026 · **Phụ trách:** Phulpe · **Người viết:** Claude · **Trạng thái:** đề xuất, chưa có code, chưa thử với dữ liệu thật.

Liên quan: `docs/nghien-cuu-y-sinh.md` (các tình huống nguy hiểm), `docs/nghien-cuu-model.md` (model CSI và LLM).

## 1. Ý tưởng

Không kết luận chỉ vì sóng bất thường. Hệ thống gom nhiều yếu tố, mỗi yếu tố được so với **thói quen của chính nhà đó**. Ví dụ: bà thường ở nhà vệ sinh khoảng 15 phút, hôm nay đã 60 phút chưa ra. Riêng việc này đã rất bất thường. Nếu thêm "ban đêm" và "có cú cử động mạnh rồi im", khả năng có chuyện càng cao.

**Một nguyên tắc an toàn không đổi:** các yếu tố chỉ được làm cảnh báo **đến sớm hơn**. Thiếu yếu tố thì **không được hoãn** cảnh báo quá một **trần thời gian** cố định. Model có thể sai, thói quen có thể đổi, cảm biến có thể hỏng. Bỏ sót người ngất nguy hiểm hơn báo nhầm (đúng với `AGENTS.md`).

## 2. Các yếu tố

Cột "Nguồn" cho biết lấy từ đâu. Cột "Cơ sở" là lý do y sinh hoặc tài liệu.

### A. Từ cảm biến cửa và thói quen (yếu tố chính)

| # | Yếu tố | Cách tính | Nguồn | Cơ sở |
|---|---|---|---|---|
| A1 | **Ở trong lâu bất thường so với thói quen** | Lấy các lần vào trước đó **cùng khung giờ**, tính tỷ lệ số lần kéo dài hơn thời gian hiện tại. Tỷ lệ càng nhỏ thì càng bất thường. Ví dụ: chỉ 2% số lần trước kéo dài quá 30 phút | Cửa | Một nghiên cứu báo động khi xác suất ở trong phòng lâu như vậy (tính trên 21 ngày trước) xuống dưới 5%. Nghiên cứu JMIR 2022 dùng khoảng trung bình ± 2 độ lệch chuẩn theo từng giờ, và thời lượng là đặc trưng quan trọng nhất |
| A2 | **Khung giờ** | Đêm (ví dụ 22–6 giờ) nâng mức thận trọng | Đồng hồ | Tụt huyết áp tư thế hay xảy ra khi dậy đi vệ sinh ban đêm. Ngất khi đi tiểu hay gặp ban đêm |
| A3 | **Loại lần vào**: đi vệ sinh hay tắm | Tắm thì lâu hơn và có nước chảy. Nhận ra qua dạng sóng "nước chảy đều" hoặc giờ tắm quen. Gắn thêm cảm biến độ ẩm rẻ tiền thì chắc hơn | Sóng, đồng hồ, (độ ẩm) | Để không so lần tắm 30 phút với lần đi vệ sinh 5 phút |
| A4 | **Số lần vào ban đêm tăng** | Đếm số lần trong đêm, so với các tuần trước. Đây là yếu tố nền: tăng thì cả đêm đó thận trọng hơn | Cửa | Tiểu đêm từ 2 lần trở lên làm tăng nguy cơ ngã, trên 3 lần thì tăng mạnh. Nghiên cứu 2025 dùng CUSUM để phát hiện số lần vào nhà tắm ban đêm tăng dần |
| A5 | **Cửa đóng nhưng không thấy cử động ra vào bình thường** | Ví dụ cửa đóng rồi im ngay từ đầu, không có giai đoạn đi lại | Cửa + sóng | Trang 3 bản vẽ: "vào rồi nằm im ngay" là điểm yếu đã biết |

### B. Từ sóng Wi-Fi trong lúc ở trong

| # | Yếu tố | Cách tính | Cơ sở |
|---|---|---|---|
| B1 | **Im liên tục lâu bất thường** | So với các lần trước: lúc ngồi bồn cầu bà thường im tối đa bao lâu | Đồng hồ "im" của `demo/`, nhưng theo thói quen từng nhà |
| B2 | **Dấu hiệu ngã hoặc gục**: cử động mạnh đột ngột rồi im ngay | Model Random Forest học từ dữ liệu diễn tập | `docs/nghien-cuu-y-sinh.md` mục 6b |
| B3 | **Cử động yếu dần** | So mức cử động của 5 phút gần nhất với đầu lần vào | Đột quỵ, mệt lả: còn cử động nhưng yếu |
| B4 | **Cử động mạnh, nhịp nhàng, kéo dài** | Phổ tần đều, kéo dài quá khoảng 30 giây | Co giật |
| B5 | **Nước chảy đều mà không thấy người cử động từng đợt** | Phân biệt nhiễu đều với cử động người | Ngã khi đang tắm, vòi vẫn chảy |
| B6 | **Nhịp thở biến mất** sau khi đang thấy | `breathing.py`. **Thử nghiệm, chưa được dùng để báo** | `quyet-dinh.md` 26/12 |

### C. Bối cảnh trong nhà

| # | Yếu tố | Nguồn | Cơ sở |
|---|---|---|---|
| C1 | **Có ai khác ở nhà không** | Điện thoại người nhà có trong Wi-Fi không (đã nêu trong `docs/product-plan.md`) | Ở một mình thì không ai nghe chuông, nên báo người thân sớm hơn. Bản vẽ trang 4: nhà không có ai thì báo thẳng |
| C2 | **Nhiệt độ phòng** (tùy chọn, cần thêm cảm biến) | Cảm biến nhiệt | Các nghiên cứu Nhật: tử vong khi tắm tăng vào mùa lạnh, do chênh nhiệt và tụt huyết áp |

### D. Hồ sơ sức khỏe (gia đình tự nguyện nhập)

| # | Yếu tố | Cơ sở |
|---|---|---|
| D1 | Từng ngất, từng ngã, từng đột quỵ | Ngã thường do nhiều yếu tố cộng lại. Càng nhiều yếu tố thì nguy cơ càng cao |
| D2 | Đang dùng thuốc lợi tiểu hoặc thuốc hạ huyết áp, **nhất là mới bắt đầu dùng** | Một nghiên cứu: nguy cơ ngã có chấn thương tăng 69% trong 45 ngày đầu dùng thuốc hạ huyết áp. Thuốc lợi tiểu gây mất nước và mót tiểu gấp |
| D3 | Tiểu đêm nhiều, đái tháo đường, bệnh tim | Tiểu đêm và tụt huyết áp tư thế. Hạ đường huyết. Ngừng tim |

Đây là **dữ liệu sức khỏe nhạy cảm**: chỉ nhập khi ông bà đồng ý, chỉ lưu trên hub trong nhà, và cho phép xóa (Luật Bảo vệ dữ liệu cá nhân 91/2025, như bản vẽ trang 7). Những yếu tố này chỉ **hạ ngưỡng chung**, không quyết định riêng một lần báo nào.

### E. Độ tin cậy của dữ liệu

| # | Yếu tố | Xử lý |
|---|---|---|
| E1 | Mất gói CSI, cảm biến cửa lỗi, pin yếu | Coi là **"không biết"**, không phải "an toàn". Thận trọng hơn. Một nghiên cứu 2024 tính điểm "im" có trọng số theo độ tin cậy của cảm biến |
| E2 | Mạch vừa khởi động lại hoặc vừa hiệu chuẩn | Không tin mức nền mới khi cửa báo có người (`nghien-cuu-y-sinh.md` mục 6b) |

### F. Phản hồi của gia đình

| # | Yếu tố | Xử lý |
|---|---|---|
| F1 | Các lần "Báo nhầm, bà ngồi lâu" trong bối cảnh giống nhau | Nới ngưỡng **một ít**, chỉ trong giới hạn, không vượt trần |
| F2 | Các lần "Đúng, bà cần giúp" | Ghi lại những yếu tố nào đã có mặt, để chỉnh trọng số sau này |

## 3. Kết hợp các yếu tố như thế nào

```
Cảm biến cửa ─┐
Sóng Wi-Fi ───┼─► Bước 1: mỗi yếu tố so với thói quen ─► Bước 2: gộp thành mức nguy cơ ─► Bước 3: hành động
Đồng hồ ──────┤        (model nhỏ, từng yếu tố)          (mạng Bayes hoặc cộng điểm)      chờ / chuông / báo người thân
Hồ sơ, bối cảnh┘                                                                          + LUẬT TRẦN THỜI GIAN luôn bật
```

**Bước 1. Mỗi yếu tố ra một điểm "bất thường so với thói quen".**
Với A1 (thời lượng), cách gọn nhất là **đường sống sót** (survival curve), tính từ các lần vào trước cùng khung giờ: "trong các lần trước, bao nhiêu phần trăm còn ở trong khi đã tới phút thứ t". Cách này có hai ưu điểm. Thứ nhất, nó dùng được ngay khi người còn đang ở trong, vì không cần biết lúc nào ra. Thứ hai, nó tự hiểu rằng "đã ở 20 phút thì khả năng ở thêm 10 phút nữa là bao nhiêu".

**Bước 2. Gộp các điểm thành một mức nguy cơ.** Có hai cách, nên bắt đầu bằng cách đơn giản:
- **Cộng điểm có trọng số** (kiểu naive Bayes, cộng log tỷ số khả năng). Trọng số ban đầu do đội và bác sĩ đặt, sau đó chỉnh bằng dữ liệu diễn tập và phản hồi. Cách này dễ cài, và **giải thích được** cho gia đình, ví dụ: "báo vì đã ở lâu gấp 4 lần thường lệ, lại vào ban đêm, và có cú cử động mạnh rồi im".
- **Mạng Bayes nhỏ** (thư viện pgmpy). Cấu trúc do người vẽ (ví dụ: "nguy hiểm" ảnh hưởng tới "thời lượng", "im", "cú ngã"). Mạng Bayes chịu được việc thiếu dữ liệu (ví dụ không có hồ sơ sức khỏe) và kết hợp được kiến thức chuyên gia khi chưa có nhiều dữ liệu. Các nghiên cứu về nguy cơ ngã đã dùng mạng Bayes động để gộp cảm biến với bối cảnh nhà.

**Bước 3. Từ mức nguy cơ ra hành động.**

| Mức nguy cơ | Hành động |
|---|---|
| Thấp | Tiếp tục theo dõi |
| Trung bình | Chuông nhẹ trong nhà (sau này có thể là loa hỏi "Bà ơi, bà có sao không?") |
| Cao | Chuông bậc 1 ngay. Nếu ở nhà một mình (C1) thì báo người thân luôn |
| **Bất kể mức nào** | Vượt **trần thời gian** (ví dụ gấp 3 lần thời lượng thường lệ, hoặc một mức tối đa cố định) thì chuông kêu |

### Ví dụ (con số minh họa, chưa đo)

Bà thường đi vệ sinh 10–15 phút, ở nhà với cháu.

| Tình huống | Các yếu tố | Kết luận dự kiến |
|---|---|---|
| 14 giờ, đã ở trong 18 phút, vẫn cử động lúc có lúc không | A1 hơi cao, B ổn | Chưa báo |
| 14 giờ, đã 40 phút, cử động yếu dần | A1 rất cao (gần như chưa lần nào lâu thế), B3 | Chuông bậc 1. **Không cần chờ tới 60 phút** |
| 3 giờ sáng, đã 4 phút, có cú cử động mạnh rồi im hẳn | A2 đêm, B2 nghi ngã, B1 im | Chuông ngay dù thời lượng còn ngắn |
| 19 giờ, vòi sen chảy 35 phút (thường tắm 20 phút) | A3 là tắm, A1 hơi cao, B5 nước đều nhưng không thấy người cử động | Chuông nhẹ, sau đó leo thang nếu không ai phản hồi |
| Bất kỳ lúc nào, đã quá trần | | Luôn chuông |

## 4. Model chạy được tại chỗ (local)

Các model dưới đây đều nhỏ, chạy bằng Python trên laptop hoặc Raspberry Pi 5 trong vài mili giây, không cần GPU, không cần mạng, không dùng dịch vụ bên thứ ba.

| Việc | Model hoặc thư viện | Cần dữ liệu có nhãn | Giấy phép |
|---|---|---|---|
| A1, B1: thời lượng và thời gian im so với thói quen | **Đường sống sót thực nghiệm** (Kaplan–Meier). Tự viết bằng numpy được. Nếu cần mô hình Weibull theo giờ thì dùng `lifelines` | Không | numpy: BSD. `lifelines`: bản cũ ghi MIT, cần kiểm tra lại bản mới |
| A1 lúc mới lắp (chưa có thói quen) | Ước lượng Bayes: bắt đầu từ ngưỡng chung do đội đặt, rồi dần nghiêng về thói quen của nhà khi có thêm dữ liệu | Không | |
| A4: thói quen thay đổi chậm (tiểu đêm tăng dần) | CUSUM, hoặc phát hiện trôi (drift) của **River** | Không | River: BSD-3 |
| Phát hiện **một lần vào khác thường** về tổng thể (giờ, thời lượng, mức cử động, số đợt cử động) | **Isolation Forest** (`scikit-learn`), hoặc bộ dò bất thường học liên tục của River | Không | scikit-learn: BSD-3 |
| B2, B4, B5: cú ngã, co giật, nước chảy đều | **Random Forest** (`scikit-learn`) trên đặc trưng sóng | Có: dữ liệu diễn tập (bộ nhãn ở `nghien-cuu-y-sinh.md`) | BSD-3 |
| Gộp các yếu tố | **Cộng điểm có trọng số**, viết tay. Hoặc **mạng Bayes** bằng `pgmpy` | Ban đầu không cần (dùng kiến thức chuyên gia). Có phản hồi thì chỉnh dần | pgmpy: MIT (cần kiểm tra) |
| (Tùy chọn) Các giai đoạn của một lần vào: đi lại → ngồi → im → ra | HMM (`hmmlearn`) | Không bắt buộc | BSD |

**Không nên:**
- Dùng LSTM hoặc transformer: không đủ dữ liệu, khó giải thích.
- Để **LLM** ra quyết định báo động: chậm, có thể bịa. LLM chỉ viết báo cáo tuần.
- Dùng một model hộp đen duy nhất thay cho luật trần thời gian.

**Vì sao không có "một model cài sẵn để nhận diện việc này":** mình không tìm thấy model huấn luyện sẵn nào cho bài toán "ở nhà vệ sinh lâu bất thường". Mỗi nhà có thói quen khác nhau, nên model phải **học ngay tại nhà đó**. Những thư viện trên chính là công cụ để học như vậy, và chúng đủ nhẹ để chạy trên hub.

## 5. Bắt đầu thế nào

1. **Ghi nhật ký mỗi lần vào** (chưa cần model): giờ vào, giờ ra, khung giờ, các đoạn im dài nhất, số đợt cử động, có nước chảy không, phản hồi của gia đình. Theo bản vẽ, đây là tệp CSV trên laptop.
2. **Học im lặng 14 ngày** như bản vẽ. Trong thời gian này luật trần vẫn bật, ngưỡng mặc định thận trọng.
3. Làm A1 bằng đường sống sót, cộng với luật trần. Chừng này đã giải quyết ví dụ "thường 15 phút, hôm nay 1 tiếng".
4. Thêm A2, C1 (dễ lấy) và B2 (khi có dữ liệu diễn tập).
5. Thử bằng cách **phát lại nhật ký giả lập** dài nhiều tuần, cài vào đó các ca nguy hiểm. Đo ba con số: độ trễ phát hiện, số lần báo nhầm mỗi tuần, số ca bỏ sót. Ghi rõ đây là số **mô phỏng**.

## 6. Rủi ro
- **Thói quen xấu đi từ từ** (bệnh làm các lần vào dài dần): model coi cái bất thường là bình thường mới. Cách giữ: học chậm, giữ trần cố định, và đưa xu hướng vào báo cáo tuần.
- **Nhiều người dùng chung nhà vệ sinh:** cửa không biết ai vào. Thói quen là của cả nhà, không phải của riêng bà. Ngưỡng sẽ rộng hơn.
- **Ít dữ liệu nguy hiểm thật:** trọng số ban đầu dựa vào chuyên gia và diễn tập. Phải hỏi ý kiến bác sĩ lão khoa.

## Nguồn
- Phát hiện bất thường trong sinh hoạt, ngưỡng ± 2 độ lệch chuẩn (JMIR Aging 2022): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9039812/
- Điểm "im" có trọng số theo độ tin cậy cảm biến; ngưỡng theo xác suất ở trong phòng trên 21 ngày (Sensors 2024): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11511007/
- Mô hình thống kê cho thời gian im bất thường (Monash): https://bridges.monash.edu/articles/journal_contribution/Statistical_models_for_unobtrusively_detecting_abnormal_periods_of_inactivity_in_older_adults/28945274
- Bất thường trong hành vi người cao tuổi, khả năng xảy ra của thời lượng sự kiện (Idiap 2016): https://www.idiap.ch/~gatica/publications/AranSanchezDoGatica-hbu16.pdf
- Bất thường theo đồ thị: không gian, thời điểm, thời lượng, trình tự: https://www.researchgate.net/publication/325296524_Anomaly_Detection_of_Elderly_Patient_Activities_in_Smart_Homes_using_a_Graph-Based_Approach
- Lượt vào nhà tắm ban đêm và nhiễm trùng tiểu (2025): https://arxiv.org/pdf/2511.18334
- Khung không xâm phạm, CUSUM cho lượt vào nhà tắm ban đêm (2025): https://www.researchgate.net/publication/415808243_A_Non-Intrusive_and_Privacy-Preserving_AI_Framework_for_Behavioral_Anomaly_Detection_in_Aged_Home_Care
- Tiểu đêm, thuốc và ngã ban đêm: https://pmc.ncbi.nlm.nih.gov/articles/PMC4859925 · https://patient.info/doctor/prevention-of-falls-in-the-elderly-pro
- Mạng Bayes động cho nguy cơ ngã theo bối cảnh (Sensors 2014): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4063049/
- Gộp cảm biến theo xác suất cho nhà thông minh: https://arxiv.org/pdf/1702.01209
- River (BSD-3): https://github.com/online-ml/river
- lifelines: https://lifelines.readthedocs.io/en/stable/Quickstart.html

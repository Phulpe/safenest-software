"""Tìm dao động đều giống nhịp thở trong biên độ CSI của một cửa sổ khoảng 30 giây.

Nhịp thở lúc nghỉ làm đường phản xạ dài ngắn đều đặn, tạo một đỉnh trong phổ.
Điểm = năng lượng đỉnh cao nhất ở 0,1-0,5 Hz (6-30 lần/phút) chia cho nền quanh đó.

Giới hạn: SCORE_THRESHOLD mới được thử trên dữ liệu mô phỏng. Quạt quay hay rèm
đung đưa đều có thể giống nhịp thở. Có vị trí nằm mà biên độ gần như không đổi,
nên "không thấy nhịp thở" KHÔNG có nghĩa là phòng trống.
"""
import numpy as np

BREATH_HZ = (0.1, 0.5)
MIN_SPAN_S = 20.0       # ngắn hơn thì không đủ vài chu kỳ thở
MAX_GAP_S = 1.0
GRID_HZ = 10            # đưa các gói đến không đều về lưới thời gian đều
SCORE_THRESHOLD = 15.0     # trôi ngẫu nhiên giả lập vẫn vượt khoảng 6% số lần


def breath_score(times, amps):
    """Trả về (điểm, số lần/phút của đỉnh), hoặc None nếu dữ liệu không đủ để kết luận."""
    times = np.asarray(times, dtype=float)
    if len(times) < 2 or times[-1] - times[0] < MIN_SPAN_S - 0.5 or np.diff(times).max() > MAX_GAP_S:
        return None

    level = amps.mean(axis=1)
    ok = level > 0
    times, x = times[ok], amps[ok] / level[ok, None]  # bỏ ảnh hưởng của AGC
    if len(times) < 2:
        return None
    x = x[:, np.median(x, axis=0) > 0.2]  # bỏ sóng mang con rỗng
    if not x.shape[1]:
        return None

    slot = ((times - times[0]) * GRID_HZ).astype(int)
    slots, first = np.unique(slot, return_index=True)
    binned = np.array([np.median(b, axis=0) for b in np.split(x, first[1:])])
    grid = np.arange(slots[-1] + 1)
    x = np.column_stack([np.interp(grid, slots, col) for col in binned.T])

    trend = np.vander(np.linspace(-1, 1, len(grid)), 3)  # trôi chậm: khớp bậc hai rồi trừ đi
    x = x - trend @ np.linalg.lstsq(trend, x, rcond=None)[0]
    power = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).sum(axis=1)
    freq = np.fft.rfftfreq(len(x), 1 / GRID_HZ)

    band = np.flatnonzero((freq >= BREATH_HZ[0]) & (freq <= BREATH_HZ[1]))
    peak = band[np.argmax(power[band])]
    if power[peak - 1] > power[peak]:  # sườn của một dao động chậm hơn nhịp thở
        return 0.0, float(freq[peak] * 60)
    # Trôi ngẫu nhiên mạnh dần về tần số thấp, nên nền là đường thẳng trên thang log-log.
    near = (freq >= BREATH_HZ[0]) & (freq <= 1.5) & (np.abs(np.arange(len(freq)) - peak) > 2)
    log_f, log_p = np.log(freq[near]), np.log(np.maximum(power[near], 1e-12))
    slope = min(0.0, np.polyfit(log_f, log_p, 1)[0])
    background = np.exp(np.median(log_p - slope * log_f) + slope * np.log(freq[peak]))
    return float(power[peak] / background), float(freq[peak] * 60)

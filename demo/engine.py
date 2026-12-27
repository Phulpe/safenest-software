"""Bộ xử lý của bản demo: dòng CSI -> mức cử động -> trạng thái -> cảnh báo.

Không đụng tới cổng serial, mạng hay đồng hồ hệ thống: mọi hàm nhận thời điểm t
(giây) từ bên ngoài để kiểm thử được.

Giới hạn cần nhớ khi trình bày: CSI ở đây chỉ đo cử động. "Bất động" được suy ra
từ việc vừa có cử động rồi dừng lại. Demo không tự biết người đã ra khỏi phòng.
Nhịp thở chỉ để hiển thị: chưa thử với người thật nên không bật hay tắt cảnh báo.
"""
import pathlib
import sys
from collections import Counter, deque
from dataclasses import dataclass

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "ml"), str(ROOT / "hub")]
from breathing import MIN_SPAN_S, SCORE_THRESHOLD, breath_score  # noqa: E402
from csi_parse import parse_line  # noqa: E402
from state_machine import ALERT_L1, ALERT_L2, NORMAL, STILL, Config, StillnessMonitor  # noqa: E402

UNCALIBRATED, CALIBRATING, RUNNING = "uncalibrated", "calibrating", "running"
BATHROOM, BEDROOM = "nha_ve_sinh", "phong_ngu"
# Vì sao chọn thời gian chờ này, chỉ dùng ở phòng ngủ.
ASLEEP, TURNED_OVER = "judged_sleep", "judged_turn_over"
SUDDEN, DAYTIME, UNCLEAR = "judged_sudden", "judged_daytime", "judged_unclear"


@dataclass
class DemoConfig:
    still_s: float = 20.0         # rút ngắn để demo; thực tế là nhiều phút
    ack_s: float = 10.0           # thời gian chờ bấm "Đã kiểm tra"
    calibrate_s: float = 15.0
    window_s: float = 1.5         # cửa sổ tính mức cử động
    motion_hold_s: float = 0.75   # phải vượt ngưỡng liên tục mới tính là cử động
    signal_loss_s: float = 3.0    # không có gói CSI quá lâu thì coi là mất tín hiệu
    min_packets: int = 10
    breath_window_s: float = 30.0
    breath_every_s: float = 1.0
    # Luật phòng ngủ. Các con số là giá trị khởi đầu, chưa thử với người thật.
    unsure_factor: float = 2.0    # không chắc là ngủ: chờ still_s x 2
    sleep_factor: float = 6.0     # giống đi ngủ: chờ still_s x 6, không bao giờ tắt hẳn
    settle_s: float = 3.0         # cử động yếu dần lâu hơn mức này mới tính là nằm xuống từ từ
    settle_window_s: float = 12.0
    turn_over_s: float = 8.0      # đang ngủ, cử động ngắn hơn mức này là trở mình


def motion_level(amps):
    """Độ dao động tương đối theo thời gian của biên độ (gói x sóng mang con).

    Dùng khoảng tứ phân vị thay cho độ lệch chuẩn để vài gói hỏng không tạo
    cử động giả. Mỗi gói được chia cho mức trung bình để giảm ảnh hưởng của AGC.
    """
    level = amps.mean(axis=1, keepdims=True)
    amps = amps[level[:, 0] > 0] / level[level[:, 0] > 0]
    if len(amps) < 4:
        return None
    med = np.median(amps, axis=0)
    used = med > 0.2  # bỏ sóng mang con rỗng ở biên và ở giữa băng
    if not used.any():
        return None
    q1, q3 = np.percentile(amps[:, used], [25, 75], axis=0)
    return float(np.mean((q3 - q1) / 1.349 / med[used]))


def parse_rssi(line):
    try:
        return int(line.split(",", 4)[3])
    except (IndexError, ValueError):
        return None


class DemoEngine:
    def __init__(self, config=None):
        self.cfg = config or DemoConfig()
        self.monitor = StillnessMonitor(
            Config(still_threshold_s=self.cfg.still_s, ack_timeout_s=self.cfg.ack_s))
        self.packets = deque()      # (t, biên độ)
        self.quiet = deque()        # như trên, chỉ từ lần cử động gần nhất, để dò nhịp thở
        self.breath = None          # (điểm, lần/phút), None là chưa biết
        self.breath_at = None
        self.phase = UNCALIBRATED
        self.base_threshold = None
        self.scale = 1.0            # chỉnh tay trên giao diện
        self.calib_start = None
        self.calib_levels = []
        self.calib_warning = False
        self.occupied = False       # đã thấy cử động và chưa ai xác nhận phòng trống
        self.above_since = None
        self.level = None
        self.rssi = None
        self.rate = 0.0
        self.signal = False
        self.last_tick = None
        self.last_level_t = None
        self.zone = BATHROOM
        self.night = False          # nơi gọi đặt theo đồng hồ hoặc nút giả lập
        self.levels = deque()       # (t, mức cử động) gần đây, để xem cách nằm xuống
        self.judgement = None       # lý do chọn thời gian chờ của lần nằm yên gần nhất
        self.active_since = None    # lúc lần nằm yên trước kết thúc vì có cử động

    @property
    def threshold(self):
        return None if self.base_threshold is None else self.base_threshold * self.scale

    def feed(self, t, line):
        amp = parse_line(line)
        if amp is None:
            return False
        self.packets.append((t, amp))
        self.quiet.append((t, amp))
        rssi = parse_rssi(line)
        if rssi is not None:
            self.rssi = rssi
        return True

    def start_calibration(self, t):
        self.phase, self.calib_start = CALIBRATING, t
        self.calib_levels, self.calib_warning = [], False
        self.clear_room()

    def clear_room(self):
        """Người vận hành xác nhận không còn ai trong phòng."""
        self.occupied, self.above_since = False, None
        self.judgement = self.active_since = None
        self.monitor.acknowledge()

    def acknowledge(self, false_alarm=False):
        """Có người đã kiểm tra. Chờ cử động mới rồi mới đếm lại."""
        events = self.monitor.acknowledge(false_alarm)
        if events:
            self.occupied, self.above_since = False, None
            self.judgement = self.active_since = None
        return events

    def tick(self, t):
        """Gọi đều đặn vài lần mỗi giây. Trả về danh sách sự kiện."""
        dt = 0.0 if self.last_tick is None else t - self.last_tick
        self.last_tick = t
        had_signal = self.signal
        self._measure(t)
        self._measure_breath(t)
        events = []
        if had_signal != self.signal:
            events.append("signal_ok" if self.signal else "signal_lost")

        if self.phase == CALIBRATING:
            return events + self._calibrate(t, dt)
        if self.phase != RUNNING:
            return events

        if not self.signal:
            # Không có dữ liệu thì không được kết luận "bất động": dừng đồng hồ đếm.
            # Chuông đang kêu thì vẫn leo thang như thường.
            self.above_since = None
            self.levels.clear()
            if self.monitor.state == ALERT_L1:
                events += self.monitor.update(t, "still")
            else:
                self.monitor.pause(dt)
            return events

        before = self.monitor.state
        events += self.monitor.update(t, self._observe(t))
        if before != NORMAL and self.monitor.state == NORMAL:
            self.active_since = t
        elif before == NORMAL and self.monitor.state == STILL:
            events += self._judge(t)
        return events

    def _judge(self, t):
        """Vừa bắt đầu nằm yên: chọn thời gian chờ theo nơi, giờ và cách nằm xuống.

        Chỉ khi mọi dấu hiệu đều giống đi ngủ mới chờ lâu. Thiếu một dấu hiệu là
        chờ ngắn hơn, vì bỏ sót người ngất nguy hiểm hơn kêu chuông thừa.
        """
        config = self.monitor.config
        if self.zone != BEDROOM:
            self.judgement, config.still_threshold_s = None, self.cfg.still_s
            return []
        slept = self.judgement in (ASLEEP, TURNED_OVER)
        settling = self._settling_time(t)
        if not self.night:
            self.judgement = DAYTIME
        elif slept and self.active_since is not None and t - self.active_since < self.cfg.turn_over_s:
            self.judgement = TURNED_OVER
        elif settling is None:
            self.judgement = UNCLEAR
        else:
            self.judgement = ASLEEP if settling >= self.cfg.settle_s else SUDDEN
        asleep = self.judgement in (ASLEEP, TURNED_OVER)
        config.still_threshold_s = self.cfg.still_s * (
            self.cfg.sleep_factor if asleep else self.cfg.unsure_factor)
        return [self.judgement]

    def _settling_time(self, t):
        """Số giây từ lúc còn cử động mạnh đến lúc im. None nếu không thấy cử động mạnh."""
        moving = [x for _, x in self.levels if x > self.threshold]
        if not moving or self.level is None:  # đang mất gói thì không được đoán
            return None
        peak = float(np.percentile(moving, 90))
        if peak < 2 * self.threshold:
            return None
        strong = self.threshold + 0.5 * (peak - self.threshold)
        return t - max(s for s, x in self.levels if x > strong)

    def _measure(self, t):
        while self.packets and t - self.packets[0][0] > self.cfg.window_s:
            self.packets.popleft()
        self.rate = len(self.packets) / self.cfg.window_s
        self.level = None
        if len(self.packets) >= self.cfg.min_packets:
            size = Counter(a.size for _, a in self.packets).most_common(1)[0][0]
            self.level = motion_level(np.vstack([a for _, a in self.packets if a.size == size]))
        if self.level is not None:
            self.last_level_t = t
            self.levels.append((t, self.level))
        while self.levels and t - self.levels[0][0] > self.cfg.settle_window_s:
            self.levels.popleft()
        # Quá ít gói để đo cũng là mất tín hiệu, không phải "không có cử động".
        self.signal = (self.last_level_t is not None
                       and t - self.last_level_t < self.cfg.signal_loss_s)

    def _measure_breath(self, t):
        moving = self.threshold is not None and self.level is not None and self.level > self.threshold
        if not self.signal or moving:
            self.quiet.clear()
            self.breath = None
            return
        while self.quiet and t - self.quiet[0][0] > self.cfg.breath_window_s:
            self.quiet.popleft()
        if not self.quiet or self.quiet[-1][0] - self.quiet[0][0] < MIN_SPAN_S:
            self.breath = None
            return
        if self.breath_at is not None and t - self.breath_at < self.cfg.breath_every_s:
            return
        self.breath_at = t
        size = Counter(a.size for _, a in self.quiet).most_common(1)[0][0]
        rows = [(s, a) for s, a in self.quiet if a.size == size]
        self.breath = breath_score([s for s, _ in rows], np.vstack([a for _, a in rows]))

    def _calibrate(self, t, dt):
        if self.level is None:
            self.calib_start += dt  # mất tín hiệu thì kéo dài thời gian hiệu chuẩn
            return []
        if t - self.calib_start >= self.cfg.window_s:  # bỏ dữ liệu trước khi bấm nút
            self.calib_levels.append(self.level)
        if t - self.calib_start < self.cfg.calibrate_s or len(self.calib_levels) < 5:
            return []
        x = np.array(self.calib_levels)
        med = float(np.median(x))
        spread = 1.4826 * float(np.median(np.abs(x - med)))
        self.base_threshold = max(1.6 * med, med + 6 * spread, 0.01)
        self.calib_warning = bool(np.percentile(x, 95) > self.base_threshold)
        self.phase = RUNNING
        return ["calibrated_noisy" if self.calib_warning else "calibrated"]

    def _observe(self, t):
        if self.level is not None and self.level > self.threshold:
            if self.above_since is None:
                self.above_since = t
            if t - self.above_since >= self.cfg.motion_hold_s:
                self.occupied = True
                return "moving"
        else:
            self.above_since = None
        return "still" if self.occupied else "empty"

    def snapshot(self, t):
        m = self.monitor
        remaining = None
        if m.state == STILL:
            remaining = m.config.still_threshold_s - (t - m.still_since)
        elif m.state == ALERT_L1:
            remaining = self.cfg.ack_s - (t - m.l1_at)
        elif self.phase == CALIBRATING:
            remaining = self.cfg.calibrate_s - (t - self.calib_start)
        if self.phase != RUNNING:
            view = self.phase
        elif m.state in (ALERT_L1, ALERT_L2):
            view = m.state
        elif not self.signal:
            view = "no_signal"
        elif m.state == STILL:
            view = "sleep" if self.judgement in (ASLEEP, TURNED_OVER) else "still"
        else:
            view = "moving" if self.occupied else "empty"
        seen = None if self.breath is None else self.breath[0] >= SCORE_THRESHOLD
        return {
            "breath": seen, "breath_rate": round(self.breath[1]) if seen else None,
            "view": view, "signal": self.signal, "level": self.level,
            "threshold": self.threshold, "scale": self.scale, "rate": round(self.rate),
            "rssi": self.rssi, "remaining": None if remaining is None else max(0.0, remaining),
            "still_s": self.cfg.still_s, "ack_s": self.cfg.ack_s,
            "unsure_s": self.cfg.still_s * self.cfg.unsure_factor,
            "sleep_s": self.cfg.still_s * self.cfg.sleep_factor,
            "zone": self.zone, "night": self.night, "judgement": self.judgement,
            "can_switch": m.state == NORMAL,
        }

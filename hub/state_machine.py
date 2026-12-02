"""Máy trạng thái phát hiện nằm yên bất thường và cảnh báo nấc thang.

Đầu vào mỗi nhịp: thời điểm (giây) và ước lượng của mô hình cho khu vực:
"empty" (không có người), "moving" (có cử động), "still" (có người nằm/ngồi yên).

Luồng:
  có người nằm yên liên tục >= still_threshold_s  -> sự kiện "alert_l1" (chuông trong nhà)
  không ai tắt chuông trong ack_timeout_s           -> sự kiện "alert_l2" (gọi người thân)
  có cử động trở lại hoặc người nhà tắt chuông      -> về bình thường

Ngưỡng là tham số theo từng nhà (học im lặng), không phải hằng số chung.
"""
from dataclasses import dataclass, field

NORMAL, STILL, ALERT_L1, ALERT_L2 = "normal", "still", "alert_l1", "alert_l2"


@dataclass
class Config:
    still_threshold_s: float = 600.0   # 10 phút, sẽ chỉnh theo thói quen từng nhà
    ack_timeout_s: float = 60.0        # thời gian chờ người trong nhà phản hồi chuông


@dataclass
class StillnessMonitor:
    config: Config = field(default_factory=Config)
    state: str = NORMAL
    still_since: float = None
    l1_at: float = None

    def update(self, t, observation):
        """Cập nhật theo một quan sát. Trả về danh sách sự kiện phát ra."""
        events = []
        if observation not in ("empty", "moving", "still"):
            raise ValueError(f"quan sát không hợp lệ: {observation}")

        if observation in ("empty", "moving"):
            if self.state in (ALERT_L1, ALERT_L2):
                events.append("resolved_by_motion" if observation == "moving" else "resolved_empty")
            self._reset()
            return events

        # observation == "still"
        if self.state == NORMAL:
            self.state, self.still_since = STILL, t
        if self.state == STILL and t - self.still_since >= self.config.still_threshold_s:
            self.state, self.l1_at = ALERT_L1, t
            events.append("alert_l1")
        if self.state == ALERT_L1 and t - self.l1_at >= self.config.ack_timeout_s:
            self.state = ALERT_L2
            events.append("alert_l2")
        return events

    def acknowledge(self, false_alarm=False):
        """Người nhà tắt chuông. false_alarm=True khi họ xác nhận là báo nhầm."""
        events = []
        if self.state in (ALERT_L1, ALERT_L2):
            events.append("ack_false_alarm" if false_alarm else "ack_confirmed")
        self._reset()
        return events

    def _reset(self):
        self.state, self.still_since, self.l1_at = NORMAL, None, None

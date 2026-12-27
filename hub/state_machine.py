"""Máy trạng thái phát hiện nằm yên bất thường và cảnh báo nấc thang.

Đầu vào mỗi nhịp: thời điểm (giây) và ước lượng của mô hình cho khu vực:
"empty" (không có người), "moving" (có cử động), "still" (có người nằm/ngồi yên).

Luồng:
  có người nằm yên liên tục >= still_threshold_s  -> sự kiện "alert_l1" (chuông trong nhà)
  không ai tắt chuông trong ack_timeout_s           -> sự kiện "alert_l2" (gọi người thân)
  có cử động trở lại hoặc người nhà tắt chuông      -> về bình thường

Một quan sát sai lẻ loi không được xóa đồng hồ: "moving" phải kéo dài
moving_confirm_s, "empty" phải kéo dài empty_confirm_s. "empty" chờ lâu hơn vì
người nằm yên rất dễ bị đọc nhầm thành phòng trống.

Ngưỡng là tham số theo từng nhà (học im lặng), không phải hằng số chung.
"""
from dataclasses import dataclass, field

NORMAL, STILL, ALERT_L1, ALERT_L2 = "normal", "still", "alert_l1", "alert_l2"


@dataclass
class Config:
    still_threshold_s: float = 600.0   # 10 phút, sẽ chỉnh theo thói quen từng nhà
    ack_timeout_s: float = 60.0        # thời gian chờ người trong nhà phản hồi chuông
    moving_confirm_s: float = 2.0      # cử động phải kéo dài chừng này mới xóa đồng hồ
    empty_confirm_s: float = 30.0      # không thấy người phải kéo dài chừng này mới xóa


@dataclass
class StillnessMonitor:
    config: Config = field(default_factory=Config)
    state: str = NORMAL
    still_since: float = None
    l1_at: float = None
    away_since: float = None     # bắt đầu chuỗi quan sát khác "still"
    moving_since: float = None   # bắt đầu chuỗi "moving" liên tục

    def update(self, t, observation):
        """Cập nhật theo một quan sát. Trả về danh sách sự kiện phát ra."""
        events = []
        if observation not in ("empty", "moving", "still"):
            raise ValueError(f"quan sát không hợp lệ: {observation}")

        if observation != "still":
            if self.state == NORMAL:
                return events
            if self._confirmed(t, observation):
                if self.state in (ALERT_L1, ALERT_L2):
                    events.append("resolved_by_motion" if observation == "moving" else "resolved_empty")
                self._reset()
            elif observation == "empty":
                self._escalate(t, events)  # chưa chắc phòng trống thì vẫn báo người thân
            return events

        self.away_since = self.moving_since = None
        if self.state == NORMAL:
            self.state, self.still_since = STILL, t
        if self.state == STILL and t - self.still_since >= self.config.still_threshold_s:
            self.state, self.l1_at = ALERT_L1, t
            events.append("alert_l1")
        self._escalate(t, events)
        return events

    def pause(self, dt):
        """Mất tín hiệu trong dt giây: không tính vào thời gian nằm yên hay cử động."""
        if self.state == STILL:
            self.still_since += dt
        self.away_since = self.moving_since = None

    def _confirmed(self, t, observation):
        if self.away_since is None:
            self.away_since = t
        if observation == "empty":
            self.moving_since = None
        elif self.moving_since is None:
            self.moving_since = t
        return (t - self.away_since >= self.config.empty_confirm_s
                or (self.moving_since is not None
                    and t - self.moving_since >= self.config.moving_confirm_s))

    def _escalate(self, t, events):
        if self.state == ALERT_L1 and t - self.l1_at >= self.config.ack_timeout_s:
            self.state = ALERT_L2
            events.append("alert_l2")

    def acknowledge(self, false_alarm=False):
        """Người nhà tắt chuông. false_alarm=True khi họ xác nhận là báo nhầm."""
        events = []
        if self.state in (ALERT_L1, ALERT_L2):
            events.append("ack_false_alarm" if false_alarm else "ack_confirmed")
        self._reset()
        return events

    def _reset(self):
        self.state, self.still_since, self.l1_at = NORMAL, None, None
        self.away_since = self.moving_since = None

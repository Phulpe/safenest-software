"""Chuông trên laptop và hàng đợi cảnh báo cho app SafeNest.

Không dùng dịch vụ bên thứ ba (Telegram, Zalo...). App của đội đọc cảnh báo qua
GET /alerts trên chính máy chạy demo; xem docs/app-api.md.
"""
import datetime as dt
import itertools
import threading
import time
from collections import deque

# Sự kiện của engine được đưa sang app, kèm mức độ để app chọn cách hiển thị.
ALERT_KINDS = {
    "alert_l1": "canh_bao",       # bậc 1: chuông trong nhà
    "alert_l2": "khan_cap",       # bậc 2: không ai phản hồi, báo người thân
    "resolved_by_motion": "da_xu_ly",
    "resolved_empty": "da_xu_ly",
    "ack_confirmed": "da_xu_ly",
    "ack_false_alarm": "da_xu_ly",
}


class AlertFeed:
    """Giữ các cảnh báo gần nhất, mỗi cái có id tăng dần để app hỏi phần mới."""

    def __init__(self, maxlen=200):
        self.items = deque(maxlen=maxlen)
        self._ids = itertools.count(1)
        self.last_id = 0

    def add(self, event, text, area, source):
        self.last_id = next(self._ids)
        self.items.append({
            "id": self.last_id,
            "time": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "event": event,
            "severity": ALERT_KINDS[event],
            "area": area,
            "source": source,
            "simulated": source != "live",
            "text": text,
        })
        return self.last_id

    def since(self, after_id=0):
        return [a for a in self.items if a["id"] > after_id]


class Bell:
    """Kêu lặp lại trong lúc ringing=True."""

    def __init__(self, mute=False):
        self.ringing = False
        if not mute:
            threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        try:
            import winsound
        except ImportError:
            winsound = None
        while True:
            if not self.ringing:
                time.sleep(0.1)
            elif winsound:
                try:
                    winsound.Beep(1100, 300)
                    winsound.Beep(800, 300)
                except RuntimeError:
                    time.sleep(0.5)
            else:
                print("\a", end="", flush=True)
                time.sleep(0.6)

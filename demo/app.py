"""Demo SafeNest theo thời gian thực, mở tại http://127.0.0.1:8000

    python demo/app.py --sim                       thử phần mềm, không cần ESP32
    python demo/app.py --port COM5 --record        ESP32 thật, đồng thời ghi lại
    python demo/app.py --replay data/raw/demo/x.csv    phát lại bản ghi thật
App SafeNest (do đội tự làm) đọc cảnh báo qua GET /alerts, xem docs/app-api.md.
"""
import argparse
import datetime as dt
import json
import pathlib
import queue
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine import ALERT_L1, ALERT_L2, BATHROOM, BEDROOM, NORMAL, DemoConfig, DemoEngine  # noqa: E402
from notify import ALERT_KINDS, AlertFeed, Bell  # noqa: E402
from sources import ReplaySource, SerialSource, SimSource  # noqa: E402

TICK_S = 0.25
EVENT_TEXT = {
    "calibrated": "Hiệu chuẩn xong, bắt đầu theo dõi",
    "calibrated_noisy": "Hiệu chuẩn xong nhưng có nhiễu hoặc cử động. Nên hiệu chuẩn lại",
    "signal_ok": "Có tín hiệu CSI",
    "signal_lost": "Mất tín hiệu CSI, tạm dừng đếm giờ",
    "alert_l1": "Bậc 1: chuông trong nhà",
    "alert_l2": "Bậc 2: không ai phản hồi, báo người thân",
    "resolved_by_motion": "Có cử động trở lại, tắt cảnh báo",
    "resolved_empty": "Tắt cảnh báo",
    "judged_sleep": "Ban đêm, nằm xuống từ từ: giống đi ngủ, chờ lâu",
    "judged_turn_over": "Đang ngủ, cử động ngắn: coi là trở mình, chờ lâu",
    "judged_sudden": "Đang cử động rồi im đột ngột: nghi té xỉu, không chờ lâu",
    "judged_daytime": "Im vào ban ngày: chưa chắc là ngủ, không chờ lâu",
    "judged_unclear": "Không rõ cách nằm xuống: chưa chắc là ngủ, không chờ lâu",
    "ack_confirmed": "Người nhà đã kiểm tra",
    "ack_false_alarm": "Người nhà đánh dấu báo nhầm",
}
AREAS = {BATHROOM: "nhà tắm / nhà vệ sinh", BEDROOM: "phòng ngủ"}
NIGHT_HOURS = (21, 6)  # từ 21 giờ tới trước 6 giờ sáng


def is_night(hour):
    return hour >= NIGHT_HOURS[0] or hour < NIGHT_HOURS[1]


PREFIX = {"sim": "[MÔ PHỎNG] ", "replay": "[PHÁT LẠI] ", "live": ""}


class App:
    def __init__(self, source, engine, area, bell, alerts=None):
        self.source, self.engine, self.area = source, engine, area
        self.bell = bell
        self.alerts = alerts if alerts is not None else AlertFeed()
        self.time_mode = "dong_ho"  # hoặc "ngay", "dem" khi người vận hành giả lập giờ
        self.lock = threading.Lock()
        self.lines = queue.Queue()
        self.stop = threading.Event()
        self.log = deque(maxlen=50)
        self.history = deque(maxlen=int(60 / TICK_S))

    def start(self):
        for target in (lambda: self.source.run(self._emit, self.stop), self._loop):
            threading.Thread(target=target, daemon=True).start()

    def _emit(self, line):
        self.lines.put((time.monotonic(), line))

    def _loop(self):
        while not self.stop.wait(TICK_S):
            with self.lock:
                self.step(time.monotonic())

    def step(self, t):
        while True:
            try:
                self.engine.feed(*self.lines.get_nowait())
            except queue.Empty:
                break
        self.engine.night = (is_night(dt.datetime.now().hour) if self.time_mode == "dong_ho"
                             else self.time_mode == "dem")
        self._handle(self.engine.tick(t))
        self.history.append(self.engine.level)

    def _handle(self, events):
        for e in events:
            self.add_log(EVENT_TEXT[e], alert=e.startswith("alert"))
            if e in ALERT_KINDS:
                self.alerts.add(e, f"{PREFIX[self.source.kind]}{EVENT_TEXT[e]}",
                                self.area, self.source.kind)
        self.bell.ringing = self.engine.monitor.state in (ALERT_L1, ALERT_L2)

    def add_log(self, text, alert=False):
        self.log.appendleft({"time": f"{dt.datetime.now():%H:%M:%S}", "text": text, "alert": alert})

    def command(self, name, value=None):
        with self.lock:
            now = time.monotonic()
            if name == "calibrate":
                self.engine.start_calibration(now)
                self.add_log("Bắt đầu hiệu chuẩn, giữ phòng yên")
            elif name in ("ack", "false_alarm"):
                self._handle(self.engine.acknowledge(name == "false_alarm"))
            elif name == "room_empty":
                self.engine.clear_room()
                self.add_log("Xác nhận phòng trống")
            elif name == "zone" and value in AREAS and self.engine.monitor.state == NORMAL:
                self.engine.zone, self.area = value, AREAS[value]
                self.engine.clear_room()
                self.add_log(f"Đổi luật sang {self.area}")
            elif (name == "time_mode" and value in ("dong_ho", "ngay", "dem")
                  and self.engine.monitor.state == NORMAL):
                self.time_mode = value
            elif name == "scale":
                self.engine.scale = min(5.0, max(0.2, float(value)))
            elif name == "sim" and self.source.kind == "sim" and value in self.source.MODES:
                self.source.mode = value
            else:
                raise ValueError("lệnh không hợp lệ")
            self._handle([])

    def state(self):
        with self.lock:
            return {**self.engine.snapshot(time.monotonic()), "area": self.area,
                    "time_mode": self.time_mode,
                    "source": self.source.kind, "source_status": self.source.status,
                    "sim_mode": getattr(self.source, "mode", None),
                    "last_alert_id": self.alerts.last_id,
                    "history": list(self.history), "log": list(self.log)}


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", f"{ctype}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlsplit(self.path)
            if url.path == "/":
                self._send(200, (HERE / "index.html").read_bytes(), "text/html")
            elif url.path == "/state":
                self._send(200, json.dumps(app.state()).encode())
            elif url.path == "/alerts":
                try:
                    since = int(parse_qs(url.query).get("since", ["0"])[0])
                except ValueError:
                    return self._send(400, b"{}")
                with app.lock:
                    body = {"alerts": app.alerts.since(since), "last_id": app.alerts.last_id}
                self._send(200, json.dumps(body, ensure_ascii=False).encode())
            else:
                self._send(404, b"{}")

        def do_POST(self):
            # Bắt buộc JSON: trang web khác không gửi lệnh vào được nếu không qua CORS.
            if self.path != "/command" or self.headers.get("Content-Type") != "application/json":
                return self._send(404, b"{}")
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                app.command(body["name"], body.get("value"))
            except (ValueError, KeyError, TypeError):
                return self._send(400, b"{}")
            self._send(200, b"{}")

        def log_message(self, *args):
            pass
    return Handler


class Server(ThreadingHTTPServer):
    # Trên Windows, giá trị mặc định cho phép hai bản demo cùng mở một cổng và
    # trình duyệt vẫn hiện bản cũ.
    allow_reuse_address = sys.platform != "win32"


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Demo SafeNest")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--port", help="Cổng serial của ESP32, ví dụ COM5")
    src.add_argument("--replay", help="File CSV đã ghi")
    src.add_argument("--sim", action="store_true", help="Dữ liệu mô phỏng")
    p.add_argument("--baud", type=int, default=921600)
    p.add_argument("--record", action="store_true", help="Ghi CSI vào data/raw/demo/")
    p.add_argument("--zone", choices=sorted(AREAS), default=BATHROOM,
                   help="Luật áp dụng. phong_ngu có phân biệt ngủ với té xỉu")
    p.add_argument("--area", help="Tên hiển thị, mặc định theo --zone")
    p.add_argument("--still", type=float, default=20, help="Số giây bất động trước khi kêu chuông")
    p.add_argument("--ack", type=float, default=10, help="Số giây chờ người trong nhà phản hồi")
    p.add_argument("--mute", action="store_true", help="Tắt chuông")
    p.add_argument("--http-port", type=int, default=8000)
    p.add_argument("--host", default="127.0.0.1",
                   help="0.0.0.0 để điện thoại cùng Wi-Fi mở được (chưa có mật khẩu)")
    return p.parse_args(argv)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    if args.record and not args.port:
        sys.exit("--record chỉ dùng cùng --port")
    try:
        if args.port:
            source = SerialSource(args.port, args.baud, args.record)
        else:
            source = ReplaySource(args.replay) if args.replay else SimSource()
    except ImportError:
        sys.exit("Thiếu pyserial: pip install -r requirements.txt")
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"Không đọc được bản ghi: {e}")

    engine = DemoEngine(DemoConfig(still_s=args.still, ack_s=args.ack))
    engine.zone = args.zone
    app = App(source, engine, args.area or AREAS[args.zone], Bell(args.mute))
    try:
        server = Server((args.host, args.http_port), make_handler(app))
    except OSError:
        sys.exit(f"Cổng {args.http_port} đang được dùng, có thể demo cũ chưa tắt. "
                 "Bấm Ctrl+C ở cửa sổ cũ, hoặc thêm --http-port 8001")
    app.start()
    print(f"Mở http://127.0.0.1:{args.http_port}  (Ctrl+C để dừng)")
    if args.host != "127.0.0.1":
        print(f"Đang mở cho mạng ngoài ({args.host}). Chưa có mật khẩu: chỉ dùng trong Wi-Fi tin cậy.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        app.stop.set()
        time.sleep(0.6)  # chờ luồng serial đóng file ghi


if __name__ == "__main__":
    main()

"""Nguồn dòng CSI cho bản demo: ESP32 thật, bản ghi cũ, hoặc mô phỏng.

Mỗi nguồn có run(emit, stop): gọi emit(dòng) cho tới khi stop được đặt.
"""
import csv
import datetime as dt
import math
import pathlib
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]


class SerialSource:
    kind = "live"

    def __init__(self, port, baud=921600, record=False):
        import serial  # pyserial
        self.serial, self.port, self.baud = serial, port, baud
        self.status = f"đang mở {port}"
        self.record_path = None
        if record:
            folder = ROOT / "data" / "raw" / "demo"  # data/raw/ không đưa lên git
            folder.mkdir(parents=True, exist_ok=True)
            self.record_path = folder / f"{dt.datetime.now():%Y%m%d_%H%M%S}_demo.csv"

    def run(self, emit, stop):
        out = open(self.record_path, "w", newline="", encoding="utf-8") if self.record_path else None
        writer = csv.writer(out) if out else None
        if writer:
            writer.writerow(["host_time", "label", "line"])
        try:
            while not stop.is_set():
                try:
                    with self.serial.Serial(self.port, self.baud, timeout=0.5) as ser:
                        self.status = f"đã kết nối {self.port}"
                        self._read(ser, emit, stop, writer)
                except (self.serial.SerialException, OSError):
                    self.status = f"không mở được {self.port}, đang thử lại"
                    stop.wait(1.0)
        finally:
            if out:
                out.close()

    def _read(self, ser, emit, stop, writer):
        buf = b""
        while not stop.is_set():
            buf += ser.read(max(1, ser.in_waiting))
            *lines, buf = buf.split(b"\n")
            for raw in lines:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("CSI_DATA") or not line.endswith((']"', "]")):
                    continue
                if writer:
                    writer.writerow([f"{time.time():.6f}", "demo", line])
                emit(line)


class ReplaySource:
    """Phát lại một file do csi_logger.py hoặc --record ghi, đúng nhịp thời gian gốc."""
    kind = "replay"

    def __init__(self, path):
        self.path = pathlib.Path(path)
        with open(self.path, encoding="utf-8") as f:
            self.rows = [(float(r["host_time"]), r["line"]) for r in csv.DictReader(f)]
        if not self.rows:
            raise ValueError(f"{path} không có dòng CSI nào")
        self.status = f"phát lại {self.path.name}"

    def run(self, emit, stop):
        start, first = time.monotonic(), self.rows[0][0]
        for t, line in self.rows:
            wait = (t - first) - (time.monotonic() - start)
            if wait > 0 and stop.wait(wait):
                return
            emit(line)
        self.status = f"đã phát hết {self.path.name}"


class SimSource:
    """CSI giả: các đường truyền cố định cộng một đường phản xạ từ người.

    Chỉ dùng để thử phần mềm. Không phải bằng chứng cảm biến hoạt động.
    """
    kind = "sim"
    MODES = ("phong_trong", "di_lai", "nam_yen", "nam_ngu", "mat_tin_hieu")

    def __init__(self, rate=100, seed=1):
        self.rate, self.mode, self.status = rate, "phong_trong", "mô phỏng"
        self.rng = np.random.default_rng(seed)
        self.sub = np.arange(-32, 32)
        self.null = (np.abs(self.sub) > 26) | (self.sub == 0)
        phases = self.rng.uniform(0, 2 * np.pi, 4)
        delays = np.array([0.0, 0.05, 0.11, 0.19])
        gains = np.array([18, 7, 5, 3])
        self.static = sum(g * np.exp(1j * (p + self.sub * d))
                          for g, p, d in zip(gains, phases, delays))
        self.path, self.n = 0.0, 0
        self.lying_since = None     # lúc bắt đầu nằm xuống từ từ

    def line(self, t):
        gain = 0.0
        if self.mode != "nam_ngu":
            self.lying_since = None
        elif self.lying_since is None:
            self.lying_since = t
        if self.mode == "di_lai":
            self.path += (1.0 + 0.5 * math.sin(t)) / self.rate  # mét, đi bộ khoảng 1 m/s
            gain = 6.0
        elif self.mode == "nam_yen":
            gain = 3.0
        elif self.mode == "nam_ngu":  # cử động yếu dần trong 8 giây rồi im
            left = 1 - (t - self.lying_since) / 8
            gain = 3.0
            if left > 0:
                self.path += 1.0 / self.rate
                gain = 6.0 * left
        lying = self.mode in ("nam_yen", "nam_ngu")
        breath = 0.003 * math.sin(2 * math.pi * 0.25 * t) if lying else 0.0
        phase = 2 * math.pi * (self.path + breath) / 0.125  # bước sóng 12,5 cm
        h = self.static + gain * np.exp(1j * (phase + self.sub * 0.14))
        h = h + self.rng.normal(0, 0.5, 64) + 1j * self.rng.normal(0, 0.5, 64)
        h[self.null] = 0
        pairs = np.column_stack([h.imag, h.real]).round().astype(int).ravel()
        self.n += 1
        return (f"CSI_DATA,{self.n},00:00:00:00:00:00,-55,11,1,6,0,0,0,0,0,0,0,-95,0,6,0,0,0,0,1,"
                f"128,0,\"[{','.join(map(str, pairs))}]\"")

    def run(self, emit, stop):
        start, i = time.monotonic(), 0
        while not stop.is_set():
            i += 1
            wait = i / self.rate - (time.monotonic() - start)
            if wait > 0:
                stop.wait(wait)
            if self.mode != "mat_tin_hieu":
                emit(self.line(i / self.rate))

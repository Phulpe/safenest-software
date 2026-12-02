"""Ghi CSI từ ESP32 (cổng serial) ra file, mỗi phiên một nhãn.

Mỗi dòng bắt đầu bằng "CSI_DATA" được ghi nguyên văn, kèm mốc thời gian
của laptop (giây, epoch). Giữ dòng gốc để có thể phân tích lại về sau.

Ví dụ:
    python tools/csi_logger.py --port COM5 --label nam_yen --area phong_ngu --minutes 10 --who T
"""
import argparse
import csv
import datetime as dt
import pathlib
import sys
import time

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")  # cửa sổ lệnh Windows

LABELS = {"phong_trong", "di_lai", "ngoi_yen", "dung_yen", "nam_yen", "nhieu"}
ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
SESSIONS = ROOT / "data" / "sessions.csv"


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Ghi CSI từ ESP32 ra file")
    p.add_argument("--port", required=True, help="Cổng serial, ví dụ COM5")
    p.add_argument("--baud", type=int, default=921600, help="Tốc độ baud (xem cấu hình esp-csi)")
    p.add_argument("--label", required=True, choices=sorted(LABELS))
    p.add_argument("--area", required=True, help="Khu vực, ví dụ phong_ngu, nha_tam")
    p.add_argument("--minutes", type=float, default=5.0)
    p.add_argument("--who", default="", help="Người thực hiện")
    p.add_argument("--router", default="", help="Model router")
    p.add_argument("--channel", default="", help="Kênh Wi-Fi")
    p.add_argument("--node", default="", help="Vị trí đặt nút")
    p.add_argument("--note", default="")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        import serial  # pyserial
    except ImportError:
        sys.exit("Thiếu pyserial: pip install -r requirements.txt")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    start = dt.datetime.now()
    name = f"{start:%Y%m%d_%H%M%S}_{args.area}_{args.label}.csv"
    out = RAW_DIR / name
    deadline = time.time() + args.minutes * 60
    n = 0
    bad = 0

    print(f"Ghi vào {out} trong {args.minutes} phút. Ctrl+C để dừng sớm.")
    with serial.Serial(args.port, args.baud, timeout=1) as ser, open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["host_time", "label", "line"])
        try:
            while time.time() < deadline:
                raw = ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("CSI_DATA"):
                    continue
                if not line.endswith("]") and not line.endswith(']"'):
                    bad += 1  # dòng bị cắt giữa chừng
                    continue
                w.writerow([f"{time.time():.6f}", args.label, line])
                n += 1
                if n % 500 == 0:
                    print(f"  {n} dòng")
        except KeyboardInterrupt:
            print("Dừng sớm theo yêu cầu.")

    minutes = (dt.datetime.now() - start).total_seconds() / 60
    new_file = not SESSIONS.exists()
    with open(SESSIONS, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["ngay", "gio_bat_dau", "file", "nhan", "khu_vuc", "nguoi", "phut",
                        "router", "kenh", "vi_tri_nut", "so_dong", "ghi_chu"])
        w.writerow([f"{start:%Y-%m-%d}", f"{start:%H:%M:%S}", name, args.label, args.area,
                    args.who, f"{minutes:.1f}", args.router, args.channel, args.node, n,
                    (args.note + (f" | {bad} dòng hỏng" if bad else "")).strip(" |")])
    print(f"Xong: {n} dòng CSI, {bad} dòng hỏng. Đã ghi vào data/sessions.csv")
    if n == 0:
        print("Không nhận được dòng CSI_DATA nào: kiểm tra cổng, baud và firmware.")


if __name__ == "__main__":
    main()

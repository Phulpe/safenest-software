"""So mức cử động giả giữa lúc mạng rảnh và lúc mạng bận, cả hai lần PHÒNG TRỐNG.

Ngưỡng lấy từ 15 giây đầu của bản ghi lúc rảnh, rồi giữ nguyên cho các bản ghi sau,
giống cách demo chạy thật. Đầu vào là file do csi_logger.py ghi.

    python tools/so_sanh_router.py --ranh data/raw/B1.csv data/raw/B2.csv data/raw/C.csv

Phòng trống nên mọi lần báo cử động đều là báo sai.
"""
import argparse
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "demo"))
from engine import RUNNING, DemoEngine  # noqa: E402

TICK_S = 0.1


def doc(path):
    with open(path, encoding="utf-8") as f:
        rows = [(float(r["host_time"]), r["line"]) for r in csv.DictReader(f)]
    if not rows:
        raise ValueError(f"{path} không có dòng CSI nào")
    return rows


def kieu_phat(line):
    """(rate, sig_mode, mcs, độ rộng kênh) theo thứ tự cột của csi_recv_router."""
    cot = line.split(",", 8)
    return tuple(cot[4:8]) if len(cot) > 8 else None


def do(rows, nguong=None):
    """Trả về (kết quả, ngưỡng). Không có ngưỡng thì hiệu chuẩn bằng đầu bản ghi."""
    e = DemoEngine()
    t0 = rows[0][0]
    if nguong is None:
        e.start_calibration(t0)
    else:
        e.base_threshold, e.phase = nguong, RUNNING
    i, k = 0, 0
    giay_do = giay_cu_dong = giay_mat = 0
    so_lan, dang = 0, False
    while i < len(rows):
        t = t0 + k * TICK_S
        k += 1
        while i < len(rows) and rows[i][0] <= t:
            e.feed(*rows[i])
            i += 1
        chay = e.phase == RUNNING
        e.tick(t)
        if not chay or t - t0 < e.cfg.window_s:
            continue
        giay_do += 1
        if not e.signal:
            giay_mat += 1
            dang = False
            continue
        cu_dong = e.above_since is not None and t - e.above_since >= e.cfg.motion_hold_s
        giay_cu_dong += cu_dong
        so_lan += cu_dong and not dang
        dang = cu_dong
    if e.phase != RUNNING or not giay_do:
        raise ValueError("bản ghi quá ngắn để hiệu chuẩn và đo, cần ít nhất 30 giây")
    kieu = [x for x in (kieu_phat(d) for _, d in rows) if x]
    dai = max(rows[-1][0] - t0, TICK_S)
    return {
        "giay": giay_do * TICK_S,
        "phan_tram_cu_dong": 100 * giay_cu_dong / giay_do,
        "so_lan": so_lan,
        "phan_tram_mat": 100 * giay_mat / giay_do,
        "goi_moi_giay": len(rows) / dai,
        "doi_kieu_phat": sum(a != b for a, b in zip(kieu, kieu[1:])),
    }, e.base_threshold


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="So cử động giả khi phòng trống")
    p.add_argument("--ranh", required=True, help="Bản ghi phòng trống, mạng rảnh (để lấy ngưỡng)")
    p.add_argument("khac", nargs="+", help="Các bản ghi phòng trống khác, cùng vị trí")
    a = p.parse_args(argv)
    try:
        kq, nguong = do(doc(a.ranh))
        bang = [(a.ranh, kq)] + [(f, do(doc(f), nguong)[0]) for f in a.khac]
    except (ValueError, OSError, KeyError) as loi:
        sys.exit(f"Lỗi: {loi}")
    print(f"Ngưỡng lấy lúc rảnh: {nguong:.4f}\n")
    print("Báo sai %  Số lần  Mất sóng %  Gói/giây  Đổi kiểu phát  Đo (giây)  File")
    for f, k in bang:
        print(f"{k['phan_tram_cu_dong']:9.1f}  {k['so_lan']:6d}  {k['phan_tram_mat']:10.1f}  "
              f"{k['goi_moi_giay']:8.0f}  {k['doi_kieu_phat']:13d}  {k['giay']:9.0f}  {pathlib.Path(f).name}")
    print("\nMột lần đo ở một phòng. Ghi cả kết quả xấu.")


if __name__ == "__main__":
    main()

"""Baseline: đặc trưng biên độ CSI theo cửa sổ thời gian.

Câu hỏi của Mốc A: CSI có phân biệt được "nằm yên" với "phòng trống" không?

Cách làm:
- Cắt mỗi phiên thành cửa sổ W giây.
- --feature motion: trung bình qua các sóng mang con của (độ lệch chuẩn theo thời gian
  / trung bình theo thời gian) của biên độ.
- --feature breath: độ nổi của nhịp thở (xem breathing.py), cần cửa sổ >= 20 giây.
- Chọn ngưỡng trên các ngày train, thử trên ngày còn lại (bỏ-một-ngày).
  Không chia ngẫu nhiên: cửa sổ cùng một phiên rất giống nhau.

Chạy:  python ml/baseline.py --a phong_trong --b nam_yen --feature motion
       python ml/baseline.py --a phong_trong --b nam_yen --feature breath
"""
import argparse
import datetime as dt
import pathlib
import sys

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cửa sổ lệnh Windows
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from breathing import MIN_SPAN_S, breath_score  # noqa: E402
from csi_parse import load_session, raw_files  # noqa: E402


def motion_feature(times, block):
    if len(block) < 10:
        return None
    return float(np.mean(block.std(axis=0) / np.maximum(block.mean(axis=0), 1e-6)))


def breath_feature(times, block):
    result = breath_score(times, block)
    return None if result is None else result[0]


FEATURES = {"motion": (motion_feature, 2.0), "breath": (breath_feature, 30.0)}  # hàm, cửa sổ mặc định


def window_features(times, amps, window_s, feature=motion_feature):
    feats = []
    if len(times) == 0:
        return feats
    t0 = times[0]
    idx = ((times - t0) // window_s).astype(int)
    for k in np.unique(idx):
        value = feature(times[idx == k], amps[idx == k])
        if value is not None:
            feats.append(value)
    return feats


def best_threshold(xa, xb):
    """Ngưỡng tách hai nhóm, tối đa hóa độ chính xác cân bằng. Trả về (ngưỡng, b_lớn_hơn)."""
    vals = np.unique(np.concatenate([xa, xb]))
    best = (-1.0, float(vals[0]), True)
    for t in vals:
        for b_high in (True, False):
            ra = np.mean(xa < t) if b_high else np.mean(xa >= t)
            rb = np.mean(xb >= t) if b_high else np.mean(xb < t)
            score = (ra + rb) / 2
            if score > best[0]:
                best = (score, float(t), b_high)
    return best[1], best[2]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--a", default="phong_trong")
    p.add_argument("--b", default="nam_yen")
    p.add_argument("--feature", choices=sorted(FEATURES), default="motion")
    p.add_argument("--window", type=float, default=None, help="Giây, mặc định 2 (motion) hoặc 30 (breath)")
    p.add_argument("--raw", default=None, help="Thư mục dữ liệu, mặc định data/raw")
    args = p.parse_args(argv)
    feature, default_window = FEATURES[args.feature]
    window = args.window or default_window
    if args.feature == "breath" and window < MIN_SPAN_S:
        p.error(f"--feature breath cần --window từ {MIN_SPAN_S:g} giây trở lên")

    data = {}  # ngày -> {nhãn: [đặc trưng]}
    for f in raw_files(args.raw):
        times, amps, label = load_session(f)
        if label not in (args.a, args.b) or len(times) == 0:
            continue
        day = dt.datetime.fromtimestamp(times[0]).strftime("%Y-%m-%d")
        data.setdefault(day, {}).setdefault(label, []).extend(window_features(times, amps, window, feature))

    days = sorted(d for d in data if data[d].get(args.a) and data[d].get(args.b))
    print(f"So sánh '{args.a}' với '{args.b}', đặc trưng {args.feature}, cửa sổ {window:g} s")
    for d in sorted(data):
        print(f"  {d}: " + ", ".join(f"{k}={len(v)} cửa sổ" for k, v in data[d].items()))
    if len(days) < 2:
        print("Cần ít nhất 2 ngày có đủ cả hai nhãn để đánh giá chia theo ngày. Thu thêm dữ liệu.")
        return 1

    print("\nNgày test | ngưỡng | đúng a | đúng b | chính xác cân bằng")
    scores = []
    for test in days:
        tr_a = np.concatenate([data[d][args.a] for d in days if d != test])
        tr_b = np.concatenate([data[d][args.b] for d in days if d != test])
        t, b_high = best_threshold(tr_a, tr_b)
        te_a, te_b = np.array(data[test][args.a]), np.array(data[test][args.b])
        ra = np.mean(te_a < t) if b_high else np.mean(te_a >= t)
        rb = np.mean(te_b >= t) if b_high else np.mean(te_b < t)
        scores.append((ra + rb) / 2)
        print(f"{test} | {t:.4f} | {ra:.1%} | {rb:.1%} | {(ra + rb) / 2:.1%}")
    print(f"\nTrung bình chính xác cân bằng: {np.mean(scores):.1%} trên {len(days)} ngày")
    print("Ghi kết quả này vào nhật ký. Đây là số đo baseline, chưa phải hiệu năng sản phẩm.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

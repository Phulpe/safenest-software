"""Đọc dòng CSI_DATA của esp-csi thành biên độ theo sóng mang con.

Dữ liệu CSI nằm trong cặp ngoặc vuông cuối dòng: dãy số nguyên theo cặp
(ảo, thực) cho mỗi sóng mang con. Biên độ = sqrt(a^2 + b^2) nên không phụ
thuộc thứ tự trong cặp. Kiểm tra lại định dạng với bản esp-csi đang dùng.
"""
import csv
import pathlib

import numpy as np


def parse_line(line):
    """Trả về mảng biên độ, hoặc None nếu dòng không hợp lệ."""
    start = line.rfind("[")
    end = line.rfind("]")
    if start < 0 or end <= start:
        return None
    body = line[start + 1:end].replace(",", " ").split()
    try:
        vals = np.array([int(v) for v in body], dtype=np.float32)
    except ValueError:
        return None
    if vals.size < 2 or vals.size % 2:
        return None
    pairs = vals.reshape(-1, 2)
    return np.sqrt((pairs ** 2).sum(axis=1))


def load_session(path):
    """Đọc một file trong data/raw/. Trả về (thời gian, ma trận biên độ, nhãn)."""
    times, amps, label = [], [], None
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            a = parse_line(row["line"])
            if a is None:
                continue
            if amps and a.size != amps[0].size:
                continue  # bỏ gói có số sóng mang con khác
            times.append(float(row["host_time"]))
            amps.append(a)
            label = row["label"]
    if not amps:
        return np.array([]), np.empty((0, 0)), label
    return np.array(times), np.vstack(amps), label


def raw_files(root=None):
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parents[1] / "data" / "raw")
    return sorted(root.glob("*.csv"))

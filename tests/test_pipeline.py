"""Kiểm thử đọc CSI và baseline bằng dữ liệu giả (không cần ESP32)."""
import csv
import pathlib
import sys
import tempfile
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ml"))
from baseline import main as baseline_main  # noqa: E402
from csi_parse import load_session, parse_line  # noqa: E402


def fake_line(amp_scale, rng, n_sub=64):
    pairs = rng.normal(0, amp_scale, size=(n_sub, 2)).round().astype(int) + 20
    data = " ".join(str(v) for v in pairs.ravel())
    return f'CSI_DATA,1,aa:bb:cc:dd:ee:ff,-50,11,1,6,0,{n_sub * 2},"[{data}]"'


def write_session(folder, day_epoch, label, noise, rng, n=400):
    path = folder / f"{int(day_epoch)}_{label}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["host_time", "label", "line"])
        for i in range(n):
            w.writerow([f"{day_epoch + i * 0.05:.3f}", label, fake_line(noise, rng)])
    return path


class TestParse(unittest.TestCase):
    def test_parse_line(self):
        a = parse_line('CSI_DATA,1,x,-50,"[3 4 0 5]"')
        np.testing.assert_allclose(a, [5.0, 5.0])

    def test_bad_lines(self):
        self.assertIsNone(parse_line("CSI_DATA,no data"))
        self.assertIsNone(parse_line('CSI_DATA,"[1 2 3]"'))
        self.assertIsNone(parse_line('CSI_DATA,"[a b]"'))


class TestBaseline(unittest.TestCase):
    def test_runs_on_synthetic_days(self):
        rng = np.random.default_rng(0)
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d)
            for day in (1_765_000_000, 1_765_100_000, 1_765_200_000):
                write_session(folder, day, "phong_trong", 0.5, rng)
                write_session(folder, day + 1000, "nam_yen", 3.0, rng)
            _, amps, label = load_session(next(folder.glob("*nam_yen.csv")))
            self.assertEqual(label, "nam_yen")
            self.assertEqual(amps.shape[1], 64)
            self.assertEqual(baseline_main(["--raw", d]), 0)


if __name__ == "__main__":
    unittest.main()

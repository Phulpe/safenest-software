"""Kiểm thử bộ dò nhịp thở bằng CSI giả. Không phải bằng chứng cảm biến hoạt động."""
import csv
import pathlib
import sys
import tempfile
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "ml"), str(ROOT / "demo")]
from baseline import main as baseline_main  # noqa: E402
from breathing import SCORE_THRESHOLD, breath_score  # noqa: E402
from csi_parse import parse_line  # noqa: E402
from sources import SimSource  # noqa: E402


def record(mode, seconds=30, rate=50, seed=1):
    sim = SimSource(rate=rate, seed=seed)
    sim.mode = mode
    t = np.arange(int(seconds * rate)) / rate
    return t, np.vstack([parse_line(sim.line(x)) for x in t])


class TestBreathScore(unittest.TestCase):
    def test_finds_breathing_and_its_rate(self):
        for seed in range(1, 6):
            score, per_minute = breath_score(*record("nam_yen", seed=seed))
            self.assertGreater(score, SCORE_THRESHOLD)
            self.assertAlmostEqual(per_minute, 15, delta=2)  # bộ mô phỏng thở 0,25 Hz

    def test_empty_room_has_no_breathing(self):
        for seed in range(1, 6):
            self.assertLess(breath_score(*record("phong_trong", seed=seed))[0], SCORE_THRESHOLD)

    def test_slow_drift_is_not_breathing(self):
        t, amps = record("phong_trong")
        tilt = np.linspace(-1, 1, amps.shape[1])
        drift = 1 + 0.2 * np.outer((t / t[-1]) ** 2, tilt)
        self.assertLess(breath_score(t, amps * drift)[0], SCORE_THRESHOLD)

    def test_random_drift_is_rarely_breathing(self):
        rng = np.random.default_rng(0)
        t, tilt = np.arange(600) / 20, np.linspace(-1, 1, 52)
        wrong = 0
        for _ in range(100):
            drift = np.cumsum(rng.normal(0, 0.002, 600))
            amps = 20 * (1 + np.outer(drift, tilt)) + rng.normal(0, 0.05, (600, 52))
            wrong += breath_score(t, amps)[0] >= SCORE_THRESHOLD
        self.assertLessEqual(wrong, 10)

    def test_gain_jumps_are_not_breathing(self):
        t, amps = record("phong_trong")
        gain = 1 + 0.3 * np.sign(np.sin(2 * np.pi * 0.25 * t))
        self.assertLess(breath_score(t, amps * gain[:, None])[0], SCORE_THRESHOLD)

    def test_survives_random_packet_loss(self):
        t, amps = record("nam_yen")
        keep = np.random.default_rng(0).random(len(t)) > 0.4
        self.assertGreater(breath_score(t[keep], amps[keep])[0], SCORE_THRESHOLD)

    def test_too_short_is_unknown(self):
        self.assertIsNone(breath_score(*record("nam_yen", seconds=10)))

    def test_long_gap_is_unknown(self):
        t, amps = record("nam_yen")
        keep = (t < 10) | (t > 13)
        self.assertIsNone(breath_score(t[keep], amps[keep]))

    def test_no_packets_is_unknown(self):
        self.assertIsNone(breath_score(np.array([]), np.empty((0, 0))))


class TestBaselineBreath(unittest.TestCase):
    def test_breath_feature_runs_by_day(self):
        with tempfile.TemporaryDirectory() as d:
            for k, day in enumerate((1_765_000_000, 1_765_100_000)):
                for j, label in enumerate(("phong_trong", "nam_yen")):
                    sim = SimSource(rate=20, seed=k + 1)
                    sim.mode = label
                    with open(pathlib.Path(d) / f"{day}_{label}.csv", "w", newline="", encoding="utf-8") as f:
                        w = csv.writer(f)
                        w.writerow(["host_time", "label", "line"])
                        w.writerows([[day + j * 1000 + i / 20, label, sim.line(i / 20)]
                                     for i in range(20 * 61)])
            self.assertEqual(baseline_main(["--raw", d, "--feature", "breath"]), 0)


if __name__ == "__main__":
    unittest.main()

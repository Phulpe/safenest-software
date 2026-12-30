"""Kiểm thử so_sanh_router bằng CSI giả. Không phải bằng chứng về cảm biến."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "demo")]
from so_sanh_router import do  # noqa: E402
from sources import SimSource  # noqa: E402


def ban_ghi(giay, che_do=lambda t: "phong_trong", bo=lambda t: False):
    sim, rows = SimSource(rate=50), []
    for i in range(giay * 50):
        t = i / 50
        sim.mode = che_do(t)
        if not bo(t):
            rows.append((1000.0 + t, sim.line(t)))
    return rows


class SoSanhRouter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ranh, cls.nguong = do(ban_ghi(40))

    def test_phong_trong_khong_bao_sai(self):
        self.assertEqual(self.ranh["so_lan"], 0)
        kq, _ = do(ban_ghi(20), self.nguong)
        self.assertEqual(kq["phan_tram_cu_dong"], 0)
        self.assertAlmostEqual(kq["goi_moi_giay"], 50, delta=1)

    def test_dem_dung_mot_dot_cu_dong(self):
        kq, _ = do(ban_ghi(20, lambda t: "di_lai" if 8 <= t < 13 else "phong_trong"), self.nguong)
        self.assertEqual(kq["so_lan"], 1)
        self.assertTrue(15 < kq["phan_tram_cu_dong"] < 40)

    def test_mat_song_khong_tinh_la_cu_dong(self):
        kq, _ = do(ban_ghi(20, bo=lambda t: 5 <= t < 15), self.nguong)
        self.assertGreater(kq["phan_tram_mat"], 20)
        self.assertEqual(kq["so_lan"], 0)

    def test_ban_ghi_ngan_thi_bao_loi(self):
        with self.assertRaises(ValueError):
            do(ban_ghi(5))


if __name__ == "__main__":
    unittest.main()

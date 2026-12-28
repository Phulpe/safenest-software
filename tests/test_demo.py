"""Kiểm thử bản demo bằng CSI giả (không cần ESP32, không gửi ra ngoài máy)."""
import csv
import json
import pathlib
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "demo"))
from app import App, Server, is_night, make_handler  # noqa: E402
from engine import BEDROOM, DemoConfig, DemoEngine, motion_level  # noqa: E402
from notify import AlertFeed  # noqa: E402
from sources import ReplaySource, SimSource  # noqa: E402

RATE = 100


class Runner:
    """Chạy bộ xử lý theo đồng hồ giả."""

    def __init__(self, **cfg):
        self.sim = SimSource(rate=RATE)
        self.engine = DemoEngine(DemoConfig(**cfg))
        self.n, self.events = 0, []

    @property
    def t(self):
        return self.n / RATE

    def run(self, mode, seconds):
        self.sim.mode = mode
        new = []
        for _ in range(int(seconds * RATE)):
            self.n += 1
            if mode != "mat_tin_hieu":
                self.engine.feed(self.t, self.sim.line(self.t))
            if self.n % 25 == 0:
                new += [(self.t, e) for e in self.engine.tick(self.t)]
        self.events += new
        return [e for _, e in new]

    def calibrated(self):
        self.run("phong_trong", 2)
        self.engine.start_calibration(self.t)
        self.run("phong_trong", 17)
        return self


class TestDemoEngine(unittest.TestCase):
    def test_full_escalation(self):
        r = Runner().calibrated()
        self.assertEqual(r.events[-1][1], "calibrated")
        self.assertEqual(r.run("di_lai", 5), [])
        self.assertEqual(r.engine.snapshot(r.t)["view"], "moving")
        self.assertEqual(r.run("nam_yen", 18), [])
        self.assertEqual(r.run("nam_yen", 16), ["alert_l1", "alert_l2"])
        l1, l2 = (t for t, _ in r.events[-2:])
        self.assertAlmostEqual(l2 - l1, 10, delta=0.5)

    def test_empty_room_never_alerts(self):
        r = Runner().calibrated()
        self.assertEqual(r.run("phong_trong", 90), [])

    def test_ack_stops_and_waits_for_new_motion(self):
        r = Runner().calibrated()
        r.run("di_lai", 5)
        self.assertEqual(r.run("nam_yen", 24), ["alert_l1"])
        self.assertEqual(r.engine.acknowledge(), ["ack_confirmed"])
        self.assertEqual(r.run("nam_yen", 40), [])
        r.run("di_lai", 5)
        self.assertEqual(r.run("nam_yen", 24), ["alert_l1"])

    def test_motion_resolves_alert(self):
        r = Runner().calibrated()
        r.run("di_lai", 5)
        r.run("nam_yen", 24)
        self.assertEqual(r.run("di_lai", 5), ["resolved_by_motion"])

    def test_short_movement_does_not_restart_timer(self):
        r = Runner().calibrated()
        r.run("di_lai", 5)
        r.run("nam_yen", 12)
        r.run("di_lai", 1)
        self.assertEqual(r.run("nam_yen", 10), ["alert_l1"])

    def test_breathing_reported_for_still_person(self):
        r = Runner(still_s=60).calibrated()
        r.run("di_lai", 5)
        self.assertIsNone(r.engine.snapshot(r.t)["breath"])
        r.run("nam_yen", 30)
        s = r.engine.snapshot(r.t)
        self.assertTrue(s["breath"])
        self.assertAlmostEqual(s["breath_rate"], 15, delta=2)

    def test_missing_breathing_does_not_stop_alert(self):
        r = Runner().calibrated()
        r.run("di_lai", 5)
        ev = r.run("phong_trong", 34)
        self.assertIs(r.engine.snapshot(r.t)["breath"], False)
        self.assertEqual(ev, ["alert_l1", "alert_l2"])

    def test_breathing_unknown_after_signal_loss(self):
        r = Runner(still_s=60).calibrated()
        r.run("di_lai", 5)
        r.run("nam_yen", 30)
        r.run("mat_tin_hieu", 5)
        self.assertIsNone(r.engine.snapshot(r.t)["breath"])

    def test_signal_loss_is_not_stillness(self):
        r = Runner().calibrated()
        r.run("di_lai", 5)
        r.run("nam_yen", 5)
        self.assertEqual(r.run("mat_tin_hieu", 60), ["signal_lost"])
        self.assertEqual(r.engine.snapshot(r.t)["view"], "no_signal")
        self.assertEqual(r.run("nam_yen", 5), ["signal_ok"])

    def test_signal_loss_does_not_stop_escalation(self):
        r = Runner().calibrated()
        r.run("di_lai", 5)
        r.run("nam_yen", 24)
        self.assertEqual(r.run("mat_tin_hieu", 12), ["signal_lost", "alert_l2"])

    def test_calibration_flags_movement(self):
        r = Runner()
        r.run("phong_trong", 2)
        r.engine.start_calibration(r.t)
        r.run("phong_trong", 11)
        self.assertIn("calibrated_noisy", r.run("di_lai", 5))

    def test_bad_packets_do_not_look_like_motion(self):
        rng = np.random.default_rng(0)
        clean = 20 + rng.normal(0, 0.5, (150, 52))
        dirty = clean.copy()
        dirty[::20] = rng.uniform(0, 100, (8, 52))
        self.assertLess(motion_level(dirty), 1.6 * motion_level(clean))

    def test_garbage_line_ignored(self):
        self.assertFalse(DemoEngine().feed(0, "CSI_DATA,hỏng"))


class TestSleepRule(unittest.TestCase):
    """CSI giả được dựng theo đúng giả định của luật, nên chỉ kiểm tra phần mềm."""

    def bedroom(self, night=True):
        r = Runner().calibrated()
        r.engine.zone, r.engine.night = BEDROOM, night
        r.run("di_lai", 6)
        return r

    def test_lying_down_slowly_at_night_is_sleep(self):
        r = self.bedroom()
        self.assertEqual(r.run("nam_ngu", 60), ["judged_sleep"])
        self.assertEqual(r.engine.snapshot(r.t)["view"], "sleep")

    def test_sleep_still_alerts_eventually(self):
        r = self.bedroom()
        self.assertEqual(r.run("nam_ngu", 145), ["judged_sleep", "alert_l1", "alert_l2"])

    def test_sudden_stillness_at_night_alerts_sooner(self):
        for walk in (0, 0.5, 1, 1.5, 2.5):  # dừng ở các thời điểm khác nhau
            r = self.bedroom()
            r.run("di_lai", walk)
            self.assertEqual(r.run("nam_yen", 44), ["judged_sudden", "alert_l1"])

    def test_daytime_is_never_sleep(self):
        r = self.bedroom(night=False)
        self.assertEqual(r.run("nam_ngu", 53), ["judged_daytime", "alert_l1"])

    def test_turning_over_keeps_sleep(self):
        r = self.bedroom()
        r.run("nam_ngu", 30)
        r.run("di_lai", 4)
        self.assertEqual(r.run("nam_yen", 60), ["judged_turn_over"])

    def test_getting_up_then_collapsing_is_not_sleep(self):
        r = self.bedroom()
        r.run("nam_ngu", 30)
        r.run("di_lai", 15)
        self.assertEqual(r.run("nam_yen", 44), ["judged_sudden", "alert_l1"])

    def test_signal_loss_while_lying_down_is_unclear(self):
        r = self.bedroom()
        self.assertIn("judged_unclear", r.run("mat_tin_hieu", 6) + r.run("nam_yen", 5))

    def test_bathroom_ignores_sleep_signs(self):
        r = Runner().calibrated()
        r.engine.night = True
        r.run("di_lai", 6)
        self.assertEqual(r.run("nam_ngu", 31), ["alert_l1"])

    def test_threshold_returns_to_short_in_bathroom(self):
        r = self.bedroom()
        r.run("nam_ngu", 30)
        r.engine.clear_room()
        r.engine.zone = "nha_ve_sinh"
        r.run("di_lai", 5)
        self.assertEqual(r.run("nam_yen", 24), ["alert_l1"])

    def test_night_hours(self):
        self.assertEqual([is_night(h) for h in (20, 21, 23, 0, 5, 6, 12)],
                         [False, True, True, True, True, False, False])


class FakeBell:
    ringing = False


class TestApp(unittest.TestCase):
    def test_bell_and_alert_feed(self):
        r = Runner().calibrated()
        app = App(r.sim, r.engine, "phòng ngủ", FakeBell())
        app._handle(["alert_l2"])
        [a] = app.alerts.since(0)
        self.assertEqual((a["event"], a["severity"], a["area"]), ("alert_l2", "khan_cap", "phòng ngủ"))
        self.assertTrue(a["simulated"])
        self.assertTrue(a["text"].startswith("[MÔ PHỎNG]"))
        r.run("di_lai", 5)
        r.run("nam_yen", 24)
        app._handle([])
        self.assertTrue(app.bell.ringing)
        app.command("ack")
        self.assertFalse(app.bell.ringing)
        self.assertEqual([x["severity"] for x in app.alerts.since(a["id"])], ["da_xu_ly"])

    def test_log_only_events_are_not_sent_to_app(self):
        app = App(SimSource(), DemoEngine(), "x", FakeBell())
        app._handle(["signal_ok", "calibrated", "judged_sleep"])
        self.assertEqual(app.alerts.since(0), [])

    def test_alerts_endpoint(self):
        r = Runner().calibrated()
        app = App(r.sim, r.engine, "nhà tắm", FakeBell())
        app._handle(["alert_l1", "alert_l2"])
        with Server(("127.0.0.1", 0), make_handler(app)) as srv:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            with urllib.request.urlopen(f"{base}/alerts?since=1") as resp:
                body = json.load(resp)
            with self.assertRaises(urllib.error.HTTPError) as bad:
                urllib.request.urlopen(f"{base}/alerts?since=abc")
            srv.shutdown()
        self.assertEqual(body["last_id"], 2)
        self.assertEqual([a["event"] for a in body["alerts"]], ["alert_l2"])
        self.assertEqual(bad.exception.code, 400)

    def test_cannot_switch_rule_while_counting(self):
        r = Runner().calibrated()
        app = App(r.sim, r.engine, "x", FakeBell())
        app.command("zone", BEDROOM)
        self.assertEqual(app.area, "phòng ngủ")
        app.command("time_mode", "dem")
        r.run("di_lai", 5)
        r.run("nam_yen", 5)
        for name, value in (("zone", "nha_ve_sinh"), ("time_mode", "ngay")):
            with self.assertRaises(ValueError):
                app.command(name, value)

    def test_second_copy_cannot_share_port(self):
        with Server(("127.0.0.1", 0), make_handler(None)) as first:
            with self.assertRaises(OSError):
                Server(first.server_address, make_handler(None))

    def test_unknown_command(self):
        app = App(SimSource(), DemoEngine(), "x", FakeBell())
        with self.assertRaises(ValueError):
            app.command("xoa_het")


class TestFiles(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "a.csv"
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["host_time", "label", "line"])
                w.writerows([[1000 + i * 0.01, "demo", SimSource().line(0)] for i in range(5)])
            got = []
            ReplaySource(path).run(got.append, threading.Event())
            self.assertEqual(len(got), 5)
            self.assertTrue(DemoEngine().feed(0, got[0]))

    def test_alert_feed_keeps_newest(self):
        feed = AlertFeed(maxlen=2)
        for _ in range(3):
            feed.add("alert_l1", "x", "nhà tắm", "live")
        self.assertEqual([a["id"] for a in feed.since(0)], [2, 3])
        self.assertFalse(feed.since(0)[0]["simulated"])


if __name__ == "__main__":
    unittest.main()

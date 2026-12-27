import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "hub"))
from state_machine import ALERT_L1, ALERT_L2, NORMAL, Config, StillnessMonitor  # noqa: E402


def run(m, seq):
    out = []
    for t, obs in seq:
        out += [(t, e) for e in m.update(t, obs)]
    return out


class TestStillnessMonitor(unittest.TestCase):
    def setUp(self):
        self.m = StillnessMonitor(Config(
            still_threshold_s=10, ack_timeout_s=5, moving_confirm_s=2, empty_confirm_s=6))

    def test_short_stillness_no_alert(self):
        self.assertEqual(run(self.m, [(0, "still"), (9, "still"), (10, "moving"), (12, "moving")]), [])
        self.assertEqual(self.m.state, NORMAL)

    def test_long_stillness_escalates(self):
        ev = run(self.m, [(0, "still"), (10, "still"), (14, "still"), (15, "still")])
        self.assertEqual(ev, [(10, "alert_l1"), (15, "alert_l2")])
        self.assertEqual(self.m.state, ALERT_L2)

    def test_ack_stops_escalation(self):
        run(self.m, [(0, "still"), (10, "still")])
        self.assertEqual(self.m.state, ALERT_L1)
        self.assertEqual(self.m.acknowledge(false_alarm=True), ["ack_false_alarm"])
        self.assertEqual(run(self.m, [(12, "still"), (16, "still")]), [])

    def test_motion_resolves_alert(self):
        run(self.m, [(0, "still"), (10, "still")])
        self.assertEqual(run(self.m, [(11, "moving"), (13, "moving")]), [(13, "resolved_by_motion")])
        self.assertEqual(self.m.state, NORMAL)

    def test_alert_fires_once(self):
        ev = run(self.m, [(0, "still"), (10, "still"), (11, "still"), (12, "still")])
        self.assertEqual([e for _, e in ev], ["alert_l1"])
        self.assertEqual(self.m.state, ALERT_L1)

    def test_one_bad_reading_does_not_restart_timer(self):
        for bad in ("moving", "empty"):
            m = StillnessMonitor(self.m.config)
            ev = run(m, [(0, "still"), (8, "still"), (9, bad), (9.5, "still"), (10, "still")])
            self.assertEqual(ev, [(10, "alert_l1")], bad)

    def test_separate_blips_do_not_add_up(self):
        ev = run(self.m, [(0, "still"), (3, "moving"), (4, "still"), (6, "moving"), (7, "still"), (10, "still")])
        self.assertEqual(ev, [(10, "alert_l1")])

    def test_one_bad_reading_does_not_silence_bell(self):
        run(self.m, [(0, "still"), (10, "still")])
        self.assertEqual(run(self.m, [(12, "empty"), (13, "still"), (15, "still")]), [(15, "alert_l2")])

    def test_empty_needs_longer_than_motion(self):
        run(self.m, [(0, "still"), (10, "still")])
        ev = run(self.m, [(11, "empty"), (13, "empty"), (14, "empty"), (17, "empty")])
        self.assertEqual(ev, [(17, "resolved_empty")])

    def test_escalates_while_empty_is_unconfirmed(self):
        run(self.m, [(0, "still"), (10, "still")])
        self.assertEqual(run(self.m, [(14, "empty"), (15, "empty")]), [(15, "alert_l2")])

    def test_flicker_between_moving_and_empty_still_clears(self):
        ev = run(self.m, [(0, "still")] + [(1 + i, "moving" if i % 2 else "empty") for i in range(8)])
        self.assertEqual(ev, [])
        self.assertEqual(self.m.state, NORMAL)

    def test_pause_stops_timer_and_forgets_unconfirmed_motion(self):
        run(self.m, [(0, "still"), (5, "moving")])
        self.m.pause(60)
        ev = run(self.m, [(65, "moving"), (66, "still"), (69, "still"), (70, "still")])
        self.assertEqual(ev, [(70, "alert_l1")])

    def test_invalid_observation(self):
        with self.assertRaises(ValueError):
            self.m.update(0, "lying")


if __name__ == "__main__":
    unittest.main()

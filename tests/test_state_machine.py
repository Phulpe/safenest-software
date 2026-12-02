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
        self.m = StillnessMonitor(Config(still_threshold_s=10, ack_timeout_s=5))

    def test_short_stillness_no_alert(self):
        self.assertEqual(run(self.m, [(0, "still"), (9, "still"), (10, "moving")]), [])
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
        self.assertEqual(self.m.update(11, "moving"), ["resolved_by_motion"])
        self.assertEqual(self.m.state, NORMAL)

    def test_alert_fires_once(self):
        ev = run(self.m, [(0, "still"), (10, "still"), (11, "still"), (12, "still")])
        self.assertEqual([e for _, e in ev], ["alert_l1"])
        self.assertEqual(self.m.state, ALERT_L1)

    def test_invalid_observation(self):
        with self.assertRaises(ValueError):
            self.m.update(0, "lying")


if __name__ == "__main__":
    unittest.main()

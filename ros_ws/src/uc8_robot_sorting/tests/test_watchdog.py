import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from watchdog import Watchdog  # noqa: E402


def item(y, now=0.0):
    w = Watchdog()
    w.update("item_1", y, 0.05, 0.0, now)  # reach 0.0975 m, default 0.1 m/s
    return w


class TestWatchdog(unittest.TestCase):
    def test_arrives_during_the_drop(self):
        self.assertEqual(item(0.2).threat(0.0, 0.0, 2.0), "item_1")

    def test_too_far_to_matter(self):
        self.assertIsNone(item(0.5).threat(0.0, 0.0, 2.0))

    def test_gone_before_the_drop_starts(self):
        self.assertIsNone(item(0.1).threat(0.0, 3.0, 5.0))

    def test_ahead_until_it_clears(self):
        w = item(0.0)
        self.assertTrue(w.ahead("item_1", 0.5))
        w.update("item_1", -0.2, 0.05, 2.0, 2.0)
        self.assertFalse(w.ahead("item_1", 2.0))

    def test_removed_or_stale(self):
        w = item(0.0)
        self.assertIsNone(w.threat(1.5, 0.0, 2.0))
        w.remove("item_1")
        self.assertFalse(w.ahead("item_1", 0.0))


if __name__ == "__main__":
    unittest.main()

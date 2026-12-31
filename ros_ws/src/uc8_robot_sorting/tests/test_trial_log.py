import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from trial_log import ContactLog  # noqa: E402
from reverse_traj import path_clear  # noqa: E402


def msg(gap, hit=False, item="item_1", part="gripper"):
    return json.dumps({"t_unity": 1.0, "item_id": item, "in_contact": hit, "min_clearance_m": gap, "part": part})


class TestContactLog(unittest.TestCase):
    def test_no_data_is_blank(self):
        self.assertEqual(ContactLog().take(), ["", "", "", ""])

    def test_keeps_contact_and_smallest_gap_then_clears(self):
        log = ContactLog()
        log.add(msg(0.2))
        log.add(msg(0.0, True, "item_2", "cube"))
        log.add(msg(0.3))
        self.assertEqual(log.take(), [True, "0.0000", "cube", "item_2"])
        self.assertEqual(log.take(), ["", "", "", ""])


class TestPathClear(unittest.TestCase):
    def test_clear(self):
        self.assertTrue(path_clear([[0.0], [1.0]], lambda q: True))

    def test_blocked_between_two_waypoints(self):
        self.assertFalse(path_clear([[0.0], [1.0]], lambda q: not 0.4 < q[0] < 0.6))


if __name__ == "__main__":
    unittest.main()

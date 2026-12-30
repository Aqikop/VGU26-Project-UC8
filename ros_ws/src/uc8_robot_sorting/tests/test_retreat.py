import os
import sys
import unittest
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from retreat import retreat  # noqa: E402


class Group:
    def __init__(self, z, fraction=1.0):
        self.pose = NS(position=NS(x=-0.6, y=0.1, z=z), orientation="down")
        self.fraction, self.waypoints, self.executed = fraction, None, False

    def get_current_pose(self):
        return NS(pose=self.pose)

    def compute_cartesian_path(self, waypoints, step, avoid_collisions):
        self.waypoints = waypoints
        return "plan", self.fraction

    def execute(self, plan, wait):
        self.executed = True
        return True


class TestRetreat(unittest.TestCase):
    def test_lifts_straight_up(self):
        g = Group(0.245)
        self.assertTrue(retreat(g, 0.34))
        p = g.waypoints[0]
        self.assertEqual((p.position.x, p.position.y, p.position.z, p.orientation), (-0.6, 0.1, 0.34, "down"))
        self.assertTrue(g.executed)

    def test_partial_path_is_not_executed(self):
        g = Group(0.245, fraction=0.5)
        self.assertFalse(retreat(g, 0.34))
        self.assertFalse(g.executed)

    def test_already_high_does_not_move(self):
        g = Group(0.40)
        self.assertTrue(retreat(g, 0.34))
        self.assertIsNone(g.waypoints)


if __name__ == "__main__":
    unittest.main()

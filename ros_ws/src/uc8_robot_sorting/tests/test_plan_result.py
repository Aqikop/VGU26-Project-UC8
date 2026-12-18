import os, sys, unittest
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plan_result import unpack_plan


def traj(n):
    return NS(joint_trajectory=NS(points=[object()] * n))


class UnpackPlan(unittest.TestCase):
    def test_tuple_success(self):
        self.assertTrue(unpack_plan((True, traj(3), 0.1, 1))[0])

    def test_tuple_failed_empty(self):  # P1: the old code executed this
        self.assertFalse(unpack_plan((False, traj(0), 0.1, -1))[0])

    def test_tuple_failed_flag_with_points(self):
        self.assertFalse(unpack_plan((False, traj(3), 0.1, -1))[0])

    def test_tuple_success_but_empty(self):
        self.assertFalse(unpack_plan((True, traj(0), 0.1, 1))[0])

    def test_old_style_plan(self):
        self.assertTrue(unpack_plan(traj(2))[0])
        self.assertFalse(unpack_plan(traj(0))[0])


if __name__ == "__main__":
    unittest.main()

import os, sys, unittest
from types import SimpleNamespace as P
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from reverse_traj import reverse_to


def pt(x, t):
    return P(positions=[x], velocities=[1.0], accelerations=[2.0], time_from_start=t)


class TestReverse(unittest.TestCase):
    def test_reverses_retimes_and_cuts_at_target(self):
        src = [pt(0.0, 0), pt(1.0, 1), pt(2.0, 3), pt(3.0, 6)]
        out = reverse_to(src, [1.1])
        self.assertEqual([p.positions[0] for p in out], [3.0, 2.0, 1.1])
        self.assertEqual([p.time_from_start for p in out], [0, 3, 5])
        self.assertEqual(out[0].velocities, [-1.0])
        self.assertEqual(out[-1].velocities, [0.0])
        self.assertEqual(src[-1].velocities, [1.0])  # input untouched

    def test_none_when_path_never_near_target(self):
        self.assertIsNone(reverse_to([pt(0.0, 0), pt(1.0, 1)], [5.0]))

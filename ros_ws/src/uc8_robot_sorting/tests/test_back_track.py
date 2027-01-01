import os, sys, unittest
from types import SimpleNamespace as P
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from path_list import back_track


def pt(x, t):
    return P(positions=[x], velocities=[1.0], accelerations=[2.0], time_from_start=t)


class TestBackTrack(unittest.TestCase):
    def test_from_stop_point_back_to_start(self):
        src = [pt(0.0, 0), pt(1.0, 10), pt(2.0, 30), pt(3.0, 60)]
        out = back_track(src, [2.1], 2)
        self.assertEqual([p.positions[0] for p in out], [2.1, 1.0, 0.0])
        self.assertEqual([p.time_from_start for p in out], [0, 22, 32])
        self.assertEqual(out[1].velocities, [-1.0])
        self.assertEqual(out[0].velocities, [0.0])
        self.assertEqual(src[2].positions, [2.0])  # input untouched

    def test_stopped_at_start(self):
        self.assertEqual(len(back_track([pt(0.0, 0), pt(1.0, 10)], [0.0], 2)), 1)

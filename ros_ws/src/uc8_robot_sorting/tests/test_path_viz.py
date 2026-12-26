import os, sys, unittest
from types import SimpleNamespace as P
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from path_viz import interpolate, first_hit


class TestPathViz(unittest.TestCase):
    def test_interpolate_ends_on_both_poses(self):
        self.assertEqual(interpolate([0.0, 2.0], [1.0, 0.0], n=2), [[0.0, 2.0], [0.5, 1.0], [1.0, 0.0]])

    def test_first_hit(self):
        check = lambda q: P(valid=q[0] < 0.5)
        states = [[0.0], [0.6], [0.9]]
        self.assertEqual(first_hit(states, check)[0], [0.6])
        self.assertIsNone(first_hit(states[:1], check))

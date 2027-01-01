import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from item_window import grow


class TestGrow(unittest.TestCase):
    def test_each_shape_grows_by_margin_on_every_side(self):
        for got, want in ((grow(1, [0.1, 0.1, 0.3], 0.03), [0.16, 0.16, 0.36]),
                          (grow(2, [0.08], 0.03), [0.11]),
                          (grow(3, [0.25, 0.06], 0.03), [0.31, 0.09])):
            for a, b in zip(got, want):
                self.assertAlmostEqual(a, b)

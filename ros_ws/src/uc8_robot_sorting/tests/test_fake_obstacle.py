import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from fake_obstacle import position  # noqa: E402

MID = {"red": (-0.35, 0.275), "yellow": (-0.35, -0.275), "blue": (0.40, 0.20)}


class TestPosition(unittest.TestCase):
    def test_starts_outside_reaches_the_path_and_leaves(self):
        for route, mid in MID.items():
            start = position(route, 0.0, 0.1, 5.0)
            self.assertGreater(math.hypot(*start), math.hypot(*mid))  # away from the base
            self.assertAlmostEqual(math.dist(start, mid), 0.35)
            for a, b in zip(position(route, 6.0, 0.1, 5.0), mid):
                self.assertAlmostEqual(a, b)
            self.assertIsNone(position(route, 12.1, 0.1, 5.0))


if __name__ == "__main__":
    unittest.main()

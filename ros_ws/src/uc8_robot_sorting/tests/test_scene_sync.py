import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from gripper_box import allow
from item_window import ItemWindow


class TestItemWindow(unittest.TestCase):
    def test_enters_and_leaves_window(self):
        w = ItemWindow()
        self.assertIsNone(w.update("item_1", 0.7, 0.0))
        self.assertTrue(w.update("item_1", 0.5, 0.1))
        self.assertFalse(w.update("item_1", -0.5, 0.2))
        self.assertIsNone(w.update("item_1", -0.6, 0.3))

    def test_stale(self):
        w = ItemWindow()
        w.update("item_1", 0.0, 0.0)
        self.assertEqual(w.expire(0.9), [])
        self.assertEqual(w.expire(1.1), ["item_1"])
        self.assertFalse(w.remove("item_1"))


class TestAllow(unittest.TestCase):
    def test_adds_once_and_keeps_others(self):
        acm = N(entry_names=["a", "b"], entry_values=[N(enabled=[False, True]), N(enabled=[True, False])])
        self.assertTrue(allow(acm, "box", "cube", N))
        self.assertEqual(acm.entry_names, ["a", "b", "box", "cube"])
        self.assertEqual([e.enabled for e in acm.entry_values],
                         [[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
        self.assertFalse(allow(acm, "box", "cube", N))


if __name__ == "__main__":
    unittest.main()

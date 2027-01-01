import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from path_list import first_clear

LIST = [("normal", "a"), ("higher", "b"), ("around", "c")]


class TestFirstClear(unittest.TestCase):
    def test_takes_first_complete_path_in_order(self):
        fractions = {"a": 0.4, "b": 1.0, "c": 1.0}
        self.assertEqual(first_clear(LIST, lambda w: (w, fractions[w])), ("higher", "b"))

    def test_logs_every_path_it_tried(self):
        seen = []
        fractions = {"a": 0.4, "b": 1.0, "c": 1.0}
        first_clear(LIST, lambda w: (w, fractions[w]), lambda n, f: seen.append((n, f)))
        self.assertEqual(seen, [("normal", 0.4), ("higher", 1.0)])

    def test_none_when_all_blocked(self):
        self.assertIsNone(first_clear(LIST, lambda w: (w, 0.5)))

import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from hold import HoldGate, hold_while, CUBE_HELD


class HoldWhile(unittest.TestCase):
    def test_not_active_no_hold(self):
        h = HoldGate()
        self.assertTrue(hold_while(h, CUBE_HELD, lambda: False, lambda: None, lambda: False))
        self.assertFalse(h.holding)

    def test_held_then_reset_clears(self):
        h, st, waits = HoldGate(), {"a": True}, []

        def wait():
            waits.append(h.reason)
            h.reset()
            st["a"] = False  # release took effect
        self.assertTrue(hold_while(h, CUBE_HELD, lambda: st["a"], wait, lambda: False))
        self.assertEqual(len(waits), 1)
        self.assertTrue(waits[0].startswith(CUBE_HELD))

    def test_still_held_after_reset_holds_again(self):
        h, st, n = HoldGate(), {"a": True}, {"n": 0}

        def wait():
            n["n"] += 1
            h.reset()
            if n["n"] == 2:
                st["a"] = False
        self.assertTrue(hold_while(h, CUBE_HELD, lambda: st["a"], wait, lambda: False))
        self.assertEqual(n["n"], 2)

    def test_stop_returns_false(self):
        h = HoldGate()
        self.assertFalse(hold_while(h, CUBE_HELD, lambda: True, lambda: None, lambda: True))


if __name__ == "__main__":
    unittest.main()

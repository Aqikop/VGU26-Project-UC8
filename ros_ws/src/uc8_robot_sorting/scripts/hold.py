"""Stop state for the state machine. Pure Python, no ROS."""


class HoldGate:
    def __init__(self):
        self._reason = ""

    @property
    def holding(self):
        return bool(self._reason)

    @property
    def reason(self):
        return self._reason

    def enter(self, outcome, planners):
        if not self._reason:  # keep the first reason
            self._reason = f"{outcome} (planners tried: {', '.join(planners)})"

    def reset(self):
        was_holding = self.holding
        self._reason = ""
        return was_holding


CUBE_HELD = "cube_already_held"


def hold_while(hold, reason, is_active, wait, stop):
    """While is_active(): enter hold, wait() for the reset, re-check. False if stop() fires first."""
    while is_active():
        if stop():
            return False
        hold.enter(reason, ["-"])
        wait()
    return True

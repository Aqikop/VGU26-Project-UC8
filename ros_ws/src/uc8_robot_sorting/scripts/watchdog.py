"""Will a belt item be under the gripper while the arm is down there? No ROS imports."""
import threading

from belt_tracker import BeltTracker

# shortcut: the only motion checked is the vertical drop at the intercept plane (y = 0), and every
# item is on the belt centre line and taller than the grasp clearance. Carrying needs a real check.
HALF_GRIPPER = 0.0625   # gripper_box.SIZE[1] / 2
CLEARANCE = 0.01
DEFAULT_SPEED = 0.1     # until the item has enough poses
STALE_S = 1.0


class Watchdog:
    def __init__(self):
        self.items = {}  # id -> (tracker, y, half length, receive time)
        self.lock = threading.Lock()

    def update(self, item_id, y, length, stamp, now):
        with self.lock:
            tracker = self.items[item_id][0] if item_id in self.items else BeltTracker()
            tracker.update(stamp, y)
            self.items[item_id] = (tracker, y, length / 2, now)

    def remove(self, item_id):
        with self.lock:
            self.items.pop(item_id, None)

    def _window(self, item_id, now):
        """(enter, leave): seconds from now that the item is under the gripper. None if gone."""
        if item_id not in self.items:
            return None
        tracker, y, half, rx = self.items[item_id]
        if now - rx > STALE_S:
            return None
        v = tracker.speed() or DEFAULT_SPEED
        if v <= 1e-3:
            v = DEFAULT_SPEED
        y_now = y - v * (now - rx)
        reach = HALF_GRIPPER + half + CLEARANCE
        return (y_now - reach) / v, (y_now + reach) / v

    def threat(self, now, t0, t1):
        """Id of an item under the gripper at some time between t0 and t1 seconds from now."""
        with self.lock:
            for item_id in self.items:
                w = self._window(item_id, now)
                if w and w[0] <= t1 and w[1] >= t0:
                    return item_id
        return None

    def ahead(self, item_id, now):
        """True while the item has not yet cleared the gripper."""
        with self.lock:
            w = self._window(item_id, now)
        return bool(w) and w[1] >= 0

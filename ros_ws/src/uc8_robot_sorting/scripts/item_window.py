"""Which belt items belong in the planning scene (watch window + stale timeout). No ROS imports."""


class ItemWindow:
    def __init__(self, y_min=-0.40, y_max=0.60, stale_s=1.0):
        self.y_min, self.y_max, self.stale_s = y_min, y_max, stale_s
        self.seen = {}  # item id -> receive time of the last update

    def update(self, item_id, y, now):
        """True: add or move it. False: take it out. None: nothing to do."""
        if self.y_min <= y <= self.y_max:
            self.seen[item_id] = now
            return True
        return False if self.remove(item_id) else None

    def remove(self, item_id):
        """True if the item was in the scene."""
        return self.seen.pop(item_id, None) is not None

    def expire(self, now):
        """Ids with no update for stale_s seconds; they are forgotten."""
        old = [i for i, t in self.seen.items() if now - t > self.stale_s]
        for i in old:
            del self.seen[i]
        return old

"""Contact result of one trial, from the /uc8/contact JSON messages. No ROS imports."""
import json
import threading

COLUMNS = ["contact", "min_clearance_m", "closest_part", "closest_item"]


class ContactLog:
    def __init__(self):
        self.lock = threading.Lock()
        self.contact, self.closest = False, None

    def add(self, text):
        d = json.loads(text)
        with self.lock:
            self.contact = self.contact or d["in_contact"]
            if self.closest is None or d["min_clearance_m"] < self.closest["min_clearance_m"]:
                self.closest = d

    def take(self):
        """Values for COLUMNS since the last call. All blank if nothing arrived: no data is not 'no contact'."""
        with self.lock:
            contact, c = self.contact, self.closest
            self.contact, self.closest = False, None
        if c is None:
            return [""] * len(COLUMNS)
        return [contact, f"{c['min_clearance_m']:.4f}", c["part"], c["item_id"]]

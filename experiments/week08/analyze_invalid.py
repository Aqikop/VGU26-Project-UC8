#!/usr/bin/env python3
"""Summarise 'Computed path is not valid' events in a move_group rosout.log.

Usage: python3 analyze_invalid.py [~/.ros/log/latest/rosout.log]
Prints, per event: waypoints N, invalid count, number of separate invalid
stretches, where they sit along the path, and which collision pairs MoveIt
logged right after the event. No ROS needed.
"""
import os
import re
import statistics as st
import sys
from collections import Counter

ERR = re.compile(r"^(\d+\.\d+) ERROR .*Computed path is not valid\. "
                 r"Invalid states at index locations: \[([\d\s]*)\] out of (\d+)")
CON = re.compile(r"^(\d+\.\d+) INFO .*Found a contact between '([^']+)' "
                 r"\(type '[^']*'\) and '([^']+)'")
WINDOW_S = 1.0  # contacts logged this soon after an event belong to it


def stretches(idx):
    return sum(1 for a, b in zip([None] + idx, idx) if a is None or b != a + 1)


def main(path):
    events = []  # dicts
    for line in open(path, errors="replace"):
        m = ERR.match(line)
        if m:
            idx = [int(x) for x in m.group(2).split()]
            events.append({"t": float(m.group(1)), "n": int(m.group(3)),
                           "idx": idx, "pairs": Counter()})
            continue
        m = CON.match(line)
        if m and events and float(m.group(1)) - events[-1]["t"] < WINDOW_S:
            events[-1]["pairs"][tuple(sorted(m.group(2, 3)))] += 1

    if not events:
        print("no 'Computed path is not valid' events found")
        return
    print(f"{len(events)} events in {path}\n")
    first = [e["idx"][0] / e["n"] for e in events if e["idx"]]
    last = [e["idx"][-1] / e["n"] for e in events if e["idx"]]
    frac = [len(e["idx"]) / e["n"] for e in events]
    print("waypoints N per path: median %d, min %d, max %d" % (
        st.median(e["n"] for e in events), min(e["n"] for e in events),
        max(e["n"] for e in events)))
    print("invalid share of path: median %.0f%%, max %.0f%%" % (
        100 * st.median(frac), 100 * max(frac)))
    print("separate invalid stretches: median %d, max %d" % (
        st.median(stretches(e["idx"]) for e in events),
        max(stretches(e["idx"]) for e in events)))
    print("first invalid index / N: min %.2f, median %.2f, max %.2f" % (
        min(first), st.median(first), max(first)))
    print("last invalid index / N:  min %.2f, median %.2f, max %.2f" % (
        min(last), st.median(last), max(last)))
    print("goal waypoint (N-1) invalid in %d events; start waypoint (0) invalid in %d" % (
        sum(e["idx"] and e["idx"][-1] == e["n"] - 1 for e in events),
        sum(e["idx"] and e["idx"][0] == 0 for e in events)))

    per_event = Counter()
    lines = Counter()
    for e in events:
        for p, c in e["pairs"].items():
            per_event[p] += 1
            lines[p] += c
    print("\ncollision pairs MoveIt logged after each event (first contact per state):")
    print("| pair | events | contact lines |\n|---|---|---|")
    for p, n in per_event.most_common():
        print(f"| {p[0]} / {p[1]} | {n} | {lines[p]} |")
    def wall(p):
        return any(x.startswith("wall") for x in p)

    with_wall = sum(any(wall(p) for p in e["pairs"]) for e in events)
    no_wall = sum(bool(e["pairs"]) and not any(wall(p) for p in e["pairs"]) for e in events)
    print(f"\nevents touching a wall: {with_wall}; events with NO wall contact "
          f"(other objects only): {no_wall}")
    none = sum(1 for e in events if not e["pairs"])
    if none:
        print(f"\n{none} events had no contact line within {WINDOW_S:.0f} s.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1
         else os.path.expanduser("~/.ros/log/latest/rosout.log"))
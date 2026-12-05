#!/usr/bin/env python3
"""Summarise results_S*.csv into markdown tables. No ROS needed.

Usage: python3 summary.py [results_S1.csv ...] > summary.md
Default input: results_S*.csv in the current directory.
"""
import csv
import glob
import json
import statistics as st
import sys
from collections import Counter, defaultdict

ORDER = ["RRTConnect", "BiTRRT", "PRMstar", "RRTstar", "cartesian"]


def num(x):
    return float(x) if x not in ("", None) else None


def pct(v, p):
    v = sorted(v)
    return v[round(p * (len(v) - 1))]


def spread(v, nd):
    """median [p25-p75]"""
    if not v:
        return "-"
    return f"{st.median(v):.{nd}f} [{pct(v, .25):.{nd}f}-{pct(v, .75):.{nd}f}]"


def planner_key(p):
    return ORDER.index(p) if p in ORDER else len(ORDER)


def wall_table(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["planner"]].append(r)
    out = ["| Planner | runs (per query) | success % | invalid plan | no solution "
           "| time s, successes | path rad, successes | clearance m, median (min) |",
           "|---|---|---|---|---|---|---|---|"]
    for p in sorted(by, key=planner_key):
        rs = by[p]
        ok = [r for r in rs if r["outcome"] == "success"]
        bad = [r for r in rs if r["outcome"] != "success"]
        invalid = sum(r["error_code"] == "INVALID_MOTION_PLAN" for r in bad)
        nq = len({r["query_id"] for r in rs})
        t = [num(r["plan_time_s"]) for r in ok if num(r["plan_time_s"]) is not None]
        L = [num(r["path_len_rad"]) for r in ok if num(r["path_len_rad"]) is not None]
        C = [num(r["min_clearance_m"]) for r in ok if num(r["min_clearance_m"]) is not None]
        clr = f"{st.median(C):.3f} ({min(C):.3f})" if C else "-"
        is_cart = p == "cartesian"
        out.append(f"| {p} | {len(rs)} ({len(rs) // nq}) | {100 * len(ok) / len(rs):.1f} "
                   f"| {invalid} | {len(bad) - invalid} "
                   f"| {'-' if is_cart else spread(t, 3)} "
                   f"| {'-' if is_cart else spread(L, 2)} | {'-' if is_cart else clr} |")
    cart = [num(r["cartesian_fraction"]) for r in by.get("cartesian", [])
            if num(r["cartesian_fraction"]) is not None]
    if cart:
        out.append(f"\nCartesian fraction achieved: median {st.median(cart):.2f}, "
                   f"max {max(cart):.2f}, over {len(cart)} queries.")
    return "\n".join(out)


def s4_table(rows):
    c = Counter()
    wall = defaultdict(list)
    for r in rows:
        k = (r["planner"], r["outcome"], r["error_code"])
        c[k] += 1
        if num(r["plan_time_wall_s"]) is not None:
            wall[k].append(num(r["plan_time_wall_s"]))
    out = ["| Planner | outcome (validity service) | raw error code | n | median wall time s |",
           "|---|---|---|---|---|"]
    for k in sorted(c, key=lambda k: (planner_key(k[0]), k[1], k[2])):
        out.append(f"| {k[0]} | {k[1]} | {k[2]} | {c[k]} "
                   f"| {st.median(wall[k]):.3f} |" if wall[k] else f"| {k[0]} | {k[1]} | {k[2]} | {c[k]} | - |")
    return "\n".join(out)


def load_dirs(path="queries.json"):
    try:
        q = json.load(open(path))
        q = q["queries"] if isinstance(q, dict) else q
        return {str(x["id"]): x["direction"] for x in q}
    except OSError:
        return {}


def dir_table(rows, dirs):
    names = list(dict.fromkeys(dirs.values()))
    by = defaultdict(list)
    for r in rows:
        by[r["planner"]].append(r)
    out = ["| Planner | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    for p in sorted(by, key=planner_key):
        cells = []
        for d in names:
            rs = [r for r in by[p] if dirs.get(r["query_id"]) == d]
            cells.append(f"{sum(r['outcome'] == 'success' for r in rs)}/{len(rs)}")
        out.append(f"| {p} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def s4_dir_table(rows, dirs):
    c = Counter((dirs.get(r["query_id"], "?"), r["outcome"]) for r in rows)
    out = ["| direction | outcome | n (all planners) |", "|---|---|---|"]
    out += [f"| {d} | {o} | {n} |" for (d, o), n in sorted(c.items())]
    return "\n".join(out)


def main(paths):
    rows = [r for f in paths for r in csv.DictReader(open(f))]
    dirs = load_dirs()
    scenes = defaultdict(list)
    for r in rows:
        scenes[r["scene"]].append(r)
    for s in sorted(scenes):
        print(f"\n## {s} ({len(scenes[s])} rows)\n")
        print(s4_table(scenes[s]) if s == "S4" else wall_table(scenes[s]))
        if dirs:
            print("\nBy query direction (queries.json; S1-S3 cells are successes/runs, S4 is outcome counts):\n")
            print(s4_dir_table(scenes[s], dirs) if s == "S4" else dir_table(scenes[s], dirs))
    print("\nNotes: time/length/clearance are over successful runs only. "
          "[a-b] = 25th-75th percentile. PRM*/RRT* use their full 5 s budget "
          "on success, so their time says nothing about speed. "
          "Clearance uses link origins only (upper-bound estimate).")


if __name__ == "__main__":
    main(sys.argv[1:] or sorted(glob.glob("results_S*.csv")))
#!/usr/bin/env python3
"""R7 10-point test. Belt stopped, task_state_machine NOT running, exactly one cube in the pick window.
Per point: set the cube's Unity Position in the Inspector (y stays 0.18), wait 1 s for it to settle,
type the Inspector Position here as 'x y z'. Vision pose is compared with that truth in base_link."""
import csv, math, rospy
from geometry_msgs.msg import Pose

N, WAIT_S, LIMIT_MM = 10, 6.0, 20.0


def main():
    rospy.init_node("r7_test")
    last = {"p": None, "t": 0.0}

    def cb(m):
        last["p"], last["t"] = m, rospy.get_time()

    rospy.Subscriber("/detected_object_pose", Pose, cb)
    rows, prev = [], None
    for i in range(1, N + 1):
        s = input("Point %d/%d: Unity Position x y z (blank = stop): " % (i, N)).split()
        if not s:
            break
        ux, uy, uz = map(float, s)
        tx, ty, tz = uz, -ux, uy                         # Unity -> base_link
        t0 = rospy.get_time()
        while last["t"] <= t0 and rospy.get_time() - t0 < WAIT_S and not rospy.is_shutdown():
            rospy.sleep(0.05)
        if last["t"] <= t0:
            print("  no pose in %.0f s: MISS" % WAIT_S)
            rows.append([i, tx, ty, tz, "", "", "", "", "", "miss"])
            continue
        p = last["p"].position
        ex, ey, ez = (p.x - tx) * 1000, (p.y - ty) * 1000, (p.z - tz) * 1000
        exy, e3 = math.hypot(ex, ey), math.sqrt(ex ** 2 + ey ** 2 + ez ** 2)
        print("  vision (%.4f, %.4f, %.4f)" % (p.x, p.y, p.z))
        print("  err mm: X %+.1f  Y %+.1f  Z %+.1f   xy %.1f  3d %.1f" % (ex, ey, ez, exy, e3))
        # same vision pose as the last point although the truth moved: the cube did not move or vision sees another cube
        stuck = prev is not None and math.dist((p.x, p.y), prev[0]) < 0.001 and math.dist((tx, ty), prev[1]) > 0.02
        prev = ((p.x, p.y), (tx, ty))
        if stuck:
            print("  STUCK: same vision pose as the last point. Not counted. Did the cube move in Unity?")
        rows.append([i, tx, ty, tz, p.x, p.y, p.z, round(exy, 1), round(e3, 1), "stuck" if stuck else ("ok" if e3 <= LIMIT_MM else "over")])

    with open("r7_test.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["point", "true_x", "true_y", "true_z", "vis_x", "vis_y", "vis_z", "err_xy_mm", "err_3d_mm", "result"])
        w.writerows(rows)
    errs = [r[8] for r in rows if r[9] in ("ok", "over")]
    print("\n%d points, %d misses, %d stuck" % (len(rows), sum(r[9] == "miss" for r in rows), sum(r[9] == "stuck" for r in rows)))
    if errs:
        print("3d error mm: mean %.1f  max %.1f  (limit %.0f)" % (sum(errs) / len(errs), max(errs), LIMIT_MM))
    print("written r7_test.csv; report misses and overs as they are")


if __name__ == "__main__":
    main()
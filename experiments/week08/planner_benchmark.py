#!/usr/bin/env python3
"""Week 8 planner benchmark.

  python3 planner_benchmark.py selftest      # no ROS needed
  python3 planner_benchmark.py queries       # needs `roslaunch ur10e_moveit_config demo.launch`

The timed harness (`run`) is not written yet.
"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

import yaml

HERE = Path(__file__).parent
CFG = yaml.safe_load((HERE / "scenes.yaml").read_text())


def scene_boxes(name, gap=None):
    """{object_name: [x, y, z, sx, sy, sz]} for scene `name`; `gap` overrides the YAML gap."""
    s = CFG["scenes"][name]
    boxes = dict(CFG["base"])
    if s.get("wings"):
        boxes.update(CFG["wings"])
        return boxes
    gap = s["gap"] if gap is None else gap
    if gap is None:
        raise ValueError(f"{name}: gap not set in scenes.yaml (D12 min-gap search first)")
    w = CFG["wall"]
    x, hw, t, h = w["x"], w["half_width"], w["thickness"], w["height"]
    if gap <= 0:
        boxes["wall"] = [x, 0.0, h / 2, t, 2 * hw, h]
    else:
        side = hw - gap / 2  # length of each half-wall in y
        yc = gap / 2 + side / 2
        boxes["wall_left"] = [x, yc, h / 2, t, side, h]
        boxes["wall_right"] = [x, -yc, h / 2, t, side, h]
    return boxes


ANYTIME = {"PRMstar", "RRTstar"}  # use the full time budget on success, so they get fewer runs
COLS = ["run_id", "scene", "query_id", "planner", "run_idx", "query_seed", "start_valid", "goal_valid",
        "success", "outcome", "error_code", "plan_time_s", "plan_time_wall_s", "path_len_rad",
        "min_clearance_m", "n_waypoints", "cartesian_fraction"]


def box_dist(p, b):
    """Distance from point p to axis-aligned box b=[x,y,z,sx,sy,sz]; 0 inside."""
    return sum(max(abs(p[i] - b[i]) - b[3 + i] / 2, 0.0) ** 2 for i in range(3)) ** 0.5


def path_len(pts):
    """Joint-space length in rad: sum of L2 distances between consecutive points."""
    return sum(sum((a - b) ** 2 for a, b in zip(p, q)) ** 0.5 for p, q in zip(pts, pts[1:]))


def classify(start_ok, goal_ok, ok, code):
    # Validity first: planners report an invalid goal inconsistently (TIMED_OUT vs GOAL_STATE_INVALID).
    if not start_ok:
        return "start_invalid"
    if not goal_ok:
        return "goal_invalid"
    if ok:
        return "success"
    return "no_path_timeout" if code in ("TIMED_OUT", "PLANNING_FAILED") else "other"  # RRT* ends its 5 s budget with PLANNING_FAILED


def selftest():
    s1 = scene_boxes("S1")
    assert "shield_left" in s1 and not any(k.startswith("wall") for k in s1)
    s2 = scene_boxes("S2")
    assert "shield_left" not in s2
    l, r = s2["wall_left"], s2["wall_right"]
    assert abs((l[1] - l[4] / 2) - 0.22) < 1e-9   # inner edge = gap/2
    assert abs((l[1] + l[4] / 2) - CFG["wall"]["half_width"]) < 1e-9
    assert r[1] == -l[1]
    s4 = scene_boxes("S4")
    assert "wall" in s4 and "wall_left" not in s4
    keep, CFG["scenes"]["S3"]["gap"] = CFG["scenes"]["S3"]["gap"], None
    try:
        scene_boxes("S3")
        raise AssertionError("S3 should refuse while gap is null")
    except ValueError:
        pass
    finally:
        CFG["scenes"]["S3"]["gap"] = keep
    assert "wall_left" in scene_boxes("S3", gap=0.3)
    b = [1, 0, 0, 0.2, 0.2, 0.2]
    assert abs(box_dist((0, 0, 0), b) - 0.9) < 1e-9 and box_dist((1, 0, 0), b) == 0
    assert path_len([[0, 0], [3, 4], [3, 4]]) == 5
    assert classify(True, False, False, "TIMED_OUT") == "goal_invalid"
    assert classify(True, True, False, "TIMED_OUT") == "no_path_timeout"
    assert classify(True, True, True, "SUCCESS") == "success"
    assert classify(True, True, False, "PLANNING_FAILED") == "no_path_timeout"
    assert classify(True, True, False, "INCOMPLETE") == "other"
    print("selftest ok")


# ---- ROS side (imports are local so selftest runs without ROS) ----

def load_scene(psi, frame, boxes):
    from geometry_msgs.msg import PoseStamped
    for n in psi.get_known_object_names():
        psi.remove_world_object(n)
    for n, (x, y, z, sx, sy, sz) in boxes.items():
        p = PoseStamped()
        p.header.frame_id = frame
        p.pose.position.x, p.pose.position.y, p.pose.position.z = x, y, z
        p.pose.orientation.w = 1.0
        psi.add_box(n, p, size=(sx, sy, sz))
    t0 = time.time()
    while set(psi.get_known_object_names()) != set(boxes):
        if time.time() - t0 > 5:
            raise RuntimeError("scene did not update: " + str(psi.get_known_object_names()))
        time.sleep(0.1)
    time.sleep(0.5)  # let move_group's monitored scene catch up before validity checks


def make_validity_checker(group_name, joint_names):
    import rospy
    from moveit_msgs.srv import GetStateValidity, GetStateValidityRequest
    rospy.wait_for_service("/check_state_validity", 10)
    srv = rospy.ServiceProxy("/check_state_validity", GetStateValidity)

    def valid(joints):
        req = GetStateValidityRequest()
        req.group_name = group_name
        req.robot_state.joint_state.name = joint_names
        req.robot_state.joint_state.position = list(joints)
        return srv(req).valid
    return valid


def ros_setup(node):
    import rospy
    import moveit_commander
    moveit_commander.roscpp_initialize(sys.argv[:1])
    rospy.init_node(node, anonymous=True)
    g = moveit_commander.MoveGroupCommander(CFG["group"])
    psi = moveit_commander.PlanningSceneInterface()
    valid = make_validity_checker(CFG["group"], g.get_active_joints())
    return g, psi, g.get_planning_frame(), valid


def make_fk(jn, frame):
    import rospy
    from moveit_msgs.srv import GetPositionFK, GetPositionFKRequest
    rospy.wait_for_service("/compute_fk", 10)
    fk = rospy.ServiceProxy("/compute_fk", GetPositionFK)

    def fk_poses(q, link_list):
        r = GetPositionFKRequest()
        r.header.frame_id = frame
        r.fk_link_names = link_list
        r.robot_state.joint_state.name = jn
        r.robot_state.joint_state.position = list(q)
        res = fk(r)
        assert res.error_code.val == 1, f"FK failed: {res.error_code.val}"
        return [x.pose for x in res.pose_stamped]
    return fk_poses


def cmd_queries(a):
    g, psi, frame, valid = ros_setup("bench_queries")

    wp = CFG["waypoints"]
    dirs = [("standby", b) for b in ("Red", "Yellow", "Blue")] + \
           [(b, "standby") for b in ("Red", "Yellow", "Blue")]
    cands = []
    for i in range(a.n * 5):
        d = dirs[i % len(dirs)]
        rng = random.Random(a.seed + i)
        j = lambda q: [v + rng.uniform(-a.jitter, a.jitter) for v in q]
        cands.append({"cand": i, "seed": a.seed + i, "direction": f"{d[0]}->{d[1]}",
                      "start": j(wp[d[0]]), "goal": j(wp[d[1]])})

    rejected = {}
    for sc in a.scenes:
        load_scene(psi, frame, scene_boxes(sc))
        for c in cands:
            if not (valid(c["start"]) and valid(c["goal"])):
                c["bad"] = True
                rejected[sc] = rejected.get(sc, 0) + 1
    kept = [c for c in cands if not c.get("bad")][:a.n]
    for k, c in enumerate(kept):
        c["id"] = k
        del c["cand"]
    per_dir = {}
    for c in kept:
        per_dir[c["direction"]] = per_dir.get(c["direction"], 0) + 1
    out = {"seed": a.seed, "jitter_rad": a.jitter, "validated_in": a.scenes,
           "queries": kept}
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(f"kept {len(kept)}/{a.n} -> {a.out}\nper direction: {per_dir}\nrejected candidates per scene: {rejected}")


def cmd_mingap(a):
    """D12: smallest S2-style gap where every state in queries.json is still valid."""
    g, psi, frame, valid = ros_setup("bench_mingap")
    qs = json.loads(Path(a.queries).read_text())["queries"]
    states = [q[k] for q in qs for k in ("start", "goal")]

    def ok(gap):
        load_scene(psi, frame, scene_boxes("S2", gap=gap))
        return all(valid(x) for x in states)

    lo, hi = 0.0, CFG["scenes"]["S2"]["gap"]
    if not ok(hi):
        raise RuntimeError(f"queries not valid even at gap {hi} m; regenerate queries")
    if ok(lo):
        raise RuntimeError("queries valid with a closed wall; wall geometry is wrong")
    while hi - lo > a.tol:  # validity is monotone in gap: a wider gap only removes obstacle
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if ok(mid) else (mid, hi)
    out = {"min_gap_m": round(hi, 4), "tolerance_m": a.tol, "n_states": len(states)}
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(out, "-> set S3 gap = min + margin in scenes.yaml (margin is your call)")


def cmd_run(a):
    import csv
    import rospy
    import moveit_commander
    from moveit_msgs.msg import MoveItErrorCodes, RobotState
    from sensor_msgs.msg import JointState

    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; pick another --out")
    g, psi, frame, valid = ros_setup("bench_run")
    names = {getattr(MoveItErrorCodes, k): k for k in dir(MoveItErrorCodes) if k.isupper()}
    jn, ee = g.get_active_joints(), g.get_end_effector_link()
    links = moveit_commander.RobotCommander().get_link_names(CFG["group"])
    fk_poses = make_fk(jn, frame)

    def clearance(pts, obs):  # link ORIGINS only, so this overestimates true clearance (D7)
        best = float("inf")
        for q in pts:
            for pose in fk_poses(q, links):
                pt = (pose.position.x, pose.position.y, pose.position.z)
                best = min(best, *(box_dist(pt, b) for b in obs))
        return best

    g.set_planning_time(a.timeout)
    g.set_num_planning_attempts(1)
    g.allow_replanning(False)
    qs = json.loads(Path(a.queries).read_text())["queries"][: a.nq]
    f = out.open("w", newline="")
    w = csv.DictWriter(f, COLS)
    w.writeheader()
    rid = 0
    for sc in a.scenes:
        boxes = scene_boxes(sc)
        load_scene(psi, frame, boxes)
        obs = [b for n, b in boxes.items() if n.startswith(("wall", "shield"))]
        for q in qs:
            sv, gv = valid(q["start"]), valid(q["goal"])
            rs = RobotState()
            rs.joint_state = JointState(name=jn, position=q["start"])
            goal_pose = fk_poses(q["goal"], [ee])[0]
            for pl in a.planners + ["cartesian"]:
                n = 1 if pl == "cartesian" else (a.runs_anytime if pl in ANYTIME else a.runs)  # cartesian is deterministic
                for k in range(n):
                    g.set_start_state(rs)  # every run starts from the query's start, never from the last run's end
                    frac = ""
                    if pl == "cartesian":
                        t0 = time.perf_counter()
                        traj, frac = g.compute_cartesian_path([goal_pose], 0.01, True)  # Noetic: no jump_threshold arg
                        wall = time.perf_counter() - t0
                        ok, ret, code = frac >= 0.999999, wall, None
                        code = "SUCCESS" if ok else "INCOMPLETE"
                    else:
                        g.set_planner_id(pl)
                        g.set_joint_value_target(q["goal"])
                        t0 = time.perf_counter()
                        ok, traj, ret, ec = g.plan()
                        wall = time.perf_counter() - t0
                        code = names.get(ec.val, str(ec.val))
                    pts = [list(x.positions) for x in traj.joint_trajectory.points] if ok else []
                    rid += 1
                    w.writerow({
                        "run_id": rid, "scene": sc, "query_id": q["id"], "planner": pl, "run_idx": k,
                        "query_seed": q["seed"], "start_valid": sv, "goal_valid": gv, "success": int(ok),
                        "outcome": classify(sv, gv, ok, code), "error_code": code,
                        "plan_time_s": round(ret if ok else wall, 4), "plan_time_wall_s": round(wall, 4),
                        "path_len_rad": round(path_len(pts), 4) if ok else "",
                        "min_clearance_m": round(clearance(pts, obs), 4) if ok else "",
                        "n_waypoints": len(pts) if ok else "", "cartesian_fraction": frac})
                    f.flush()
            print(f"{sc} query {q['id']} done ({rid} rows)", flush=True)
    f.close()


def cmd_clr(a):
    """Debug: which link origins are closest to the obstacle boxes at a query's start and goal."""
    import moveit_commander
    g, psi, frame, valid = ros_setup("bench_clr")
    boxes = scene_boxes(a.scene)
    load_scene(psi, frame, boxes)
    obs = {n: b for n, b in boxes.items() if n.startswith(("wall", "shield"))}
    links = moveit_commander.RobotCommander().get_link_names(CFG["group"])
    fk_poses = make_fk(g.get_active_joints(), frame)
    q = json.loads(Path(a.queries).read_text())["queries"][a.query]
    print("planning frame:", frame, "| obstacles:", obs)
    for end in ("start", "goal"):
        rows = []
        for ln, pose in zip(links, fk_poses(q[end], links)):
            pt = (pose.position.x, pose.position.y, pose.position.z)
            d, nm = min((box_dist(pt, b), n) for n, b in obs.items())
            rows.append((d, ln, nm, tuple(round(v, 3) for v in pt)))
        print(f"{end} valid={valid(q[end])}")
        for r in sorted(rows)[:4]:
            print("  %.4f m  %s -> %s  at %s" % r)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    q = sub.add_parser("queries")
    q.add_argument("--n", type=int, default=18)          # 3 per direction
    q.add_argument("--seed", type=int, default=1000)
    q.add_argument("--jitter", type=float, default=0.05)  # rad per joint, TBD
    q.add_argument("--scenes", nargs="+", default=["S1", "S2"])
    q.add_argument("--out", default=str(HERE / "queries.json"))
    m = sub.add_parser("mingap")
    m.add_argument("--queries", default=str(HERE / "queries.json"))
    m.add_argument("--tol", type=float, default=0.005)
    m.add_argument("--out", default=str(HERE / "min_gap.json"))
    r = sub.add_parser("run")
    r.add_argument("--scenes", nargs="+", default=["S1", "S2", "S3", "S4"])
    r.add_argument("--planners", nargs="+", default=["RRTConnect", "BiTRRT", "PRMstar", "RRTstar"])
    r.add_argument("--runs", type=int, default=50)
    r.add_argument("--runs-anytime", type=int, default=10)  # PRMstar/RRTstar burn the full timeout per run
    r.add_argument("--nq", type=int, default=1000)          # use first N queries (smoke tests)
    r.add_argument("--timeout", type=float, default=5.0)
    r.add_argument("--queries", default=str(HERE / "queries.json"))
    r.add_argument("--out", default=str(HERE / "results.csv"))
    c = sub.add_parser("clr")
    c.add_argument("--scene", default="S1")
    c.add_argument("--query", type=int, default=1)
    c.add_argument("--queries", default=str(HERE / "queries.json"))
    a = ap.parse_args()
    {"selftest": lambda: selftest(), "queries": lambda: cmd_queries(a),
     "mingap": lambda: cmd_mingap(a), "run": lambda: cmd_run(a),
     "clr": lambda: cmd_clr(a)}[a.cmd]()
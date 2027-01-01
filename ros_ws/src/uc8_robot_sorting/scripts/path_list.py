"""Fixed, ordered candidate paths around a crossing obstacle. No ROS imports."""
import copy

HIGH_Z = 0.70  # tool0 height that carries the cube over a 0.55 m obstacle top
VIA = {"Red": (-0.22, 0.15), "Blue": (-0.22, 0.15), "Yellow": (-0.22, -0.15)}  # inward of the first leg


def first_clear(candidates, plan, log=None):
    """First (name, trajectory) that plan(waypoints) -> (trajectory, fraction) completes, else None."""
    for name, waypoints in candidates:
        trajectory, fraction = plan(waypoints)
        if log:
            log(name, fraction)
        if fraction >= 0.999:  # a partial path stops short of the bin
            return name, trajectory
    return None


def back_track(points, joints, lead):
    """Trajectory from `joints` (stopped on `points`) back to points[0]. lead = time to reach the next point."""
    gap = [max(abs(a - b) for a, b in zip(p.positions, joints)) for p in points]
    i = gap.index(min(gap))
    first = copy.deepcopy(points[i])
    first.positions = list(joints)
    first.time_from_start = lead - lead  # zero, for ints and rospy.Duration alike
    out = [first]
    for p in reversed(points[:i]):
        q = copy.deepcopy(p)
        q.time_from_start = points[i].time_from_start - p.time_from_start + lead
        q.velocities = [-v for v in p.velocities]
        out.append(q)
    for q in (out[0], out[-1]):
        q.velocities = [0.0] * len(q.velocities)
        q.accelerations = [0.0] * len(q.accelerations)
    return out

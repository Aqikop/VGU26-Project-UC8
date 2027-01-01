"""Fixed, ordered candidate paths around a crossing obstacle. No ROS imports."""

HIGH_Z = 0.70  # tool0 height that carries the cube over a 0.55 m obstacle top
VIA = {"Red": (-0.22, 0.15), "Blue": (-0.22, 0.15), "Yellow": (-0.22, -0.15)}  # inward of the first leg


def first_clear(candidates, plan):
    """First (name, trajectory) that plan(waypoints) -> (trajectory, fraction) completes, else None."""
    for name, waypoints in candidates:
        trajectory, fraction = plan(waypoints)
        if fraction >= 0.999:  # a partial path stops short of the bin
            return name, trajectory
    return None

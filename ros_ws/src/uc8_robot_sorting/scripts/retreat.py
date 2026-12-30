"""Retreat: lift tool0 straight up out of an item's path. No ROS imports."""
import copy


def retreat(group, z, speed=2.4):
    """Move straight up to height z (base_link). False if it could not be done."""
    pose = copy.deepcopy(group.get_current_pose().pose)
    if pose.position.z >= z:
        return True
    pose.position.z = z
    # Collision check off on purpose: an item already touching the gripper box must not
    # block the escape. Safe only because the move is short and straight up over the belt.
    plan, fraction = group.compute_cartesian_path([pose], 0.01, avoid_collisions=False)
    if fraction < 0.99:
        return False
    for p in plan.joint_trajectory.points:  # same speed-up as the escape lift
        t = p.time_from_start
        p.time_from_start = type(t).from_sec(t.to_sec() / speed)
        p.velocities = [v * speed for v in p.velocities]
        p.accelerations = [a * speed * speed for a in p.accelerations]
    return group.execute(plan, wait=True)

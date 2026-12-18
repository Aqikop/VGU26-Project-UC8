def unpack_plan(res):
    """group.plan() -> (ok, plan). Noetic 1.1.x returns (success, plan, time, err); older returns the plan."""
    if isinstance(res, tuple):
        success, plan = bool(res[0]), res[1]
    else:
        success, plan = True, res
    return success and len(plan.joint_trajectory.points) > 0, plan

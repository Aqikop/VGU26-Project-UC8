"""Approximate gripper volume on tool0, so MoveIt sees the fingers. ROS imports stay inside functions."""

GRIPPER_BOX_ID = "gripper_box"
SIZE = (0.125, 0.125, 0.075)  # from tool0 along its z axis
TOUCH_LINKS = ["tool0", "flange", "wrist_3_link"]


def allow(acm, a, b, new_entry):
    """Allow a<->b in an AllowedCollisionMatrix message. True if the matrix changed."""
    names = list(acm.entry_names)
    rows = [list(e.enabled) for e in acm.entry_values]
    for name in (a, b):
        if name not in names:
            names.append(name)
            for row in rows:
                row.append(False)
            rows.append([False] * len(names))
    i, j = names.index(a), names.index(b)
    if rows[i][j] and rows[j][i]:
        return False
    rows[i][j] = rows[j][i] = True
    acm.entry_names = names
    acm.entry_values = [new_entry(enabled=r) for r in rows]
    return True


def ensure_allowed(a, b):
    """Read the live matrix and apply the a<->b entry only if it is missing."""
    import rospy
    from moveit_msgs.msg import AllowedCollisionEntry, PlanningScene, PlanningSceneComponents
    from moveit_msgs.srv import ApplyPlanningScene, GetPlanningScene

    get = rospy.ServiceProxy("/get_planning_scene", GetPlanningScene)
    parts = PlanningSceneComponents(components=PlanningSceneComponents.ALLOWED_COLLISION_MATRIX)
    acm = get(parts).scene.allowed_collision_matrix
    if allow(acm, a, b, AllowedCollisionEntry):
        diff = PlanningScene(is_diff=True, allowed_collision_matrix=acm)
        diff.robot_state.is_diff = True
        rospy.ServiceProxy("/apply_planning_scene", ApplyPlanningScene)(diff)


def attach_gripper_box(scene, link="tool0"):
    from geometry_msgs.msg import PoseStamped

    pose = PoseStamped()
    pose.header.frame_id = link
    pose.pose.position.z = SIZE[2] / 2
    pose.pose.orientation.w = 1.0
    scene.attach_box(link, GRIPPER_BOX_ID, pose, SIZE, touch_links=TOUCH_LINKS)

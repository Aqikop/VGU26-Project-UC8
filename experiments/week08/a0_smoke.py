import sys, time, moveit_commander, rospy
from moveit_msgs.srv import GetStateValidity, GetStateValidityRequest
from sensor_msgs.msg import JointState

moveit_commander.roscpp_initialize(sys.argv)
rospy.init_node("a0_smoke")
g = moveit_commander.MoveGroupCommander("manipulator")

rospy.sleep(2.0)                       # let the current-state monitor fill
print("start joints:", [round(j, 3) for j in g.get_current_joint_values()])
g.set_planning_time(5.0)
g.set_num_planning_attempts(1)
for trial in range(3):
    g.set_start_state_to_current_state()
    g.set_random_target()
    target = g.get_joint_value_target()          # same target for every planner
    print(f"--- target {trial}: {[round(j, 2) for j in target]}")
    for pid in ["RRTConnect", "BiTRRT", "PRMstar", "RRTstar"]:
        g.set_planner_id(pid)
        g.set_joint_value_target(target)
        t0 = time.time()
        ok, traj, t, code = g.plan()
        print(pid, ok, round(t, 3), round(time.time() - t0, 3), len(traj.joint_trajectory.points), code.val)



# rospy.wait_for_service("/check_state_validity")
# svc = rospy.ServiceProxy("/check_state_validity", GetStateValidity)
# def valid(joints):
#     req = GetStateValidityRequest(); req.group_name = "manipulator"
#     req.robot_state.joint_state = JointState(name=g.get_active_joints(), position=list(joints))
#     return svc(req).valid
# print(valid([-3.24, -0.76, -1.31, 2.13, 2.72, -2.98]))   # target 0
# print(valid([4.64, -5.14, 0.16, 3.6, 2.24, -4.4]))       # target 1
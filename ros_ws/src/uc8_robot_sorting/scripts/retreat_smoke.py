#!/usr/bin/env python3
"""Live check: go down to the grasp pose, wait for Enter, lift straight up.
Run with the workcell up and Unity NOT in Play, so no cycle starts."""
import copy
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moveit_commander  # noqa: E402
import rospy  # noqa: E402
from retreat import retreat  # noqa: E402

# shortcut: copied from task_state_machine.py, update if those change
STANDBY = [0.2945, -1.4760, -2.1278, -1.1022, 1.5708, 0.2945]
GRASP_Z, RETREAT_Z = 0.245, 0.410  # cube centre 0.18 + 0.065, about standby height

moveit_commander.roscpp_initialize(sys.argv[:1])
rospy.init_node("retreat_smoke", anonymous=True)
group = moveit_commander.MoveGroupCommander("manipulator")


def show(label):
    p = group.get_current_pose().pose.position
    print("%-7s x=%.3f y=%.3f z=%.3f" % (label, p.x, p.y, p.z))


group.set_joint_value_target(STANDBY)
group.go(wait=True)
down = copy.deepcopy(group.get_current_pose().pose)
down.position.z = GRASP_Z
plan, fraction = group.compute_cartesian_path([down], 0.01, True)
if fraction < 0.99 or not group.execute(plan, wait=True):
    sys.exit("FAIL: could not reach the grasp pose (fraction %.2f)" % fraction)
show("grasp")
input("Watch RViz, then press Enter to retreat...")
t0 = time.time()
ok = retreat(group, RETREAT_Z)
print("retreat took %.2f s" % (time.time() - t0))
show("retreat")
print("retreat ok=%s" % ok)

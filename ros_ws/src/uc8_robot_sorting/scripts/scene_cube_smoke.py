#!/usr/bin/env python3
"""Smoke check: cube appears, moves, attaches, detaches, disappears. Watch it in RViz."""
import os
import sys

import moveit_commander
import rospy
from geometry_msgs.msg import PoseStamped

from scene_cube import SceneCube
from scene_cube_adapter import CUBE_ID, SceneCubeAdapter


PAUSE = float(os.environ.get("SMOKE_PAUSE", "3"))


def pose(frame, x, y, z):
    p = PoseStamped()
    p.header.frame_id = frame
    p.pose.position.x, p.pose.position.y, p.pose.position.z = x, y, z
    p.pose.orientation.w = 1.0
    return p


def check(ad, label, in_world, attached):
    world = CUBE_ID in ad.scene.get_known_object_names()
    att = CUBE_ID in ad.scene.get_attached_objects([CUBE_ID])
    ok = world == in_world and att == attached
    print("%s %-8s world=%s attached=%s" % ("OK  " if ok else "FAIL", label, world, att))
    return ok


def main():
    moveit_commander.roscpp_initialize(sys.argv)
    rospy.init_node("scene_cube_smoke")
    frame = moveit_commander.RobotCommander().get_planning_frame()
    ad, cube, ok = SceneCubeAdapter(), SceneCube(), True
    try:
        ad.apply(cube.on_pose(rospy.get_time(), pose(frame, -0.6, 0.0, 0.18)))
        ok &= check(ad, "add", True, False)
        rospy.sleep(PAUSE)
        ad.apply(cube.on_pose(rospy.get_time(), pose(frame, -0.6, 0.1, 0.18)))
        y = ad.scene.get_object_poses([CUBE_ID])[CUBE_ID].position.y
        ok &= check(ad, "move", True, False) and abs(y - 0.1) < 1e-3
        rospy.sleep(PAUSE)
        ad.apply(cube.on_grasp_command(rospy.get_time()))
        ad.apply(cube.on_status(rospy.get_time(), True))
        ok &= check(ad, "attach", False, True)
        rospy.sleep(PAUSE)
        ad.apply(cube.on_release_command(rospy.get_time()))
        ad.apply(cube.on_status(rospy.get_time(), False))
        ok &= check(ad, "release", False, False)
    finally:   # leave no cube behind if a step failed
        ad.scene.remove_attached_object(ad.ee_link, CUBE_ID)
        ad.scene.remove_world_object(CUBE_ID)
    print("SMOKE", "PASSED" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

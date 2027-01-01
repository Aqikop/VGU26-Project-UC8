#!/usr/bin/env python3
"""Mirror /uc8/items into the MoveIt planning scene (Week 13 Step 4)."""
import sys
import threading

import moveit_commander
import rospy
from moveit_msgs.msg import CollisionObject

from item_window import ItemWindow, grow

PREFIX = ("item_", "obst_")  # this node never touches any other object, e.g. scene_cube


def main():
    moveit_commander.roscpp_initialize(sys.argv)
    rospy.init_node("scene_sync")
    scene = moveit_commander.PlanningSceneInterface(synchronous=True)
    window = ItemWindow()
    lock = threading.Lock()

    def drop(item_id):
        scene.remove_world_object(item_id)
        rospy.loginfo("[scene_sync] removed %s", item_id)

    def on_item(msg):
        if not msg.id.startswith(PREFIX):
            return
        with lock:
            if msg.operation == CollisionObject.REMOVE:
                if window.remove(msg.id):
                    drop(msg.id)
                return
            new = msg.id not in window.seen
            # crossing obstacles leave the belt, so the belt watch window does not apply to them
            y = msg.primitive_poses[0].position.y if msg.id.startswith("item_") else 0.0
            keep = window.update(msg.id, y, rospy.get_time())
            if keep:
                msg.header.stamp = rospy.Time(0)  # Unity stamps are not ROS time
                if msg.id.startswith("obst_"):
                    shape = msg.primitives[0]
                    shape.dimensions = grow(shape.type, shape.dimensions)
                scene.add_object(msg)
                if new:
                    rospy.loginfo("[scene_sync] added %s", msg.id)
            elif keep is False:
                drop(msg.id)

    def on_timer(_event):
        with lock:
            for item_id in window.expire(rospy.get_time()):
                rospy.logwarn("[scene_sync] %s stale", item_id)
                drop(item_id)

    for name in scene.get_known_object_names():  # leftovers from an earlier run
        if name.startswith(PREFIX):
            drop(name)
    rospy.Subscriber("/uc8/items", CollisionObject, on_item, queue_size=50)
    rospy.Timer(rospy.Duration(0.2), on_timer)
    rospy.loginfo("[scene_sync] ready")
    rospy.spin()


if __name__ == "__main__":
    main()

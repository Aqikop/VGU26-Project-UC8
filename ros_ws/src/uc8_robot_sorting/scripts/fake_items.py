#!/usr/bin/env python3
"""Publish one fake belt item on /uc8/items, moving toward -y (Week 13 Step 2).

  python3 fake_items.py _variant:=tall _speed:=0.1 _id:=1
"""
import rospy
from geometry_msgs.msg import Pose
from moveit_msgs.msg import CollisionObject, ExecuteTrajectoryActionGoal
from shape_msgs.msg import SolidPrimitive

# size across the belt (x), along the belt (y), height (z), metres
VARIANTS = {"low": (0.04, 0.04, 0.04), "tall": (0.05, 0.05, 0.08), "wide": (0.12, 0.12, 0.05)}
BELT_X, BELT_TOP = -0.60, 0.149
START_Y, END_Y = 0.60, -0.40  # watch window


def item_msg(item_id, size, y, operation):
    msg = CollisionObject()
    msg.header.frame_id = "base_link"
    msg.header.stamp = rospy.Time.now()
    msg.id = item_id
    msg.operation = operation
    msg.pose.orientation.w = 1.0
    if operation == CollisionObject.ADD:
        centre = Pose()
        centre.position.x, centre.position.y, centre.position.z = BELT_X, y, BELT_TOP + size[2] / 2
        centre.orientation.w = 1.0
        msg.primitives = [SolidPrimitive(type=SolidPrimitive.BOX, dimensions=list(size))]
        msg.primitive_poses = [centre]
    return msg


def main():
    rospy.init_node("fake_items", anonymous=True)
    size = VARIANTS[rospy.get_param("~variant", "tall")]
    speed = float(rospy.get_param("~speed", 0.1))
    if speed <= 0:
        raise ValueError("speed must be positive")
    item_id = "item_%d" % int(rospy.get_param("~id", 1))
    pub = rospy.Publisher("/uc8/items", CollisionObject, queue_size=10)
    rospy.sleep(1.0)  # let subscribers connect

    start_y = float(rospy.get_param("~start_y", START_Y))
    if rospy.get_param("~on_motion", False):  # appear the moment the arm starts its next motion
        rospy.loginfo("waiting for the arm to move...")
        rospy.wait_for_message("/execute_trajectory/goal", ExecuteTrajectoryActionGoal)
        rospy.sleep(float(rospy.get_param("~delay", 0.0)))
    rate = rospy.Rate(10)
    start = rospy.Time.now()
    y = start_y
    while not rospy.is_shutdown() and y >= END_Y:
        pub.publish(item_msg(item_id, size, y, CollisionObject.ADD))
        rate.sleep()
        y = start_y - speed * (rospy.Time.now() - start).to_sec()
    pub.publish(item_msg(item_id, size, y, CollisionObject.REMOVE))
    rospy.loginfo("%s left the window", item_id)
    rospy.sleep(0.5)  # let the REMOVE go out before exit


if __name__ == "__main__":
    main()
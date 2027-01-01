#!/usr/bin/env python3
"""Publish one obstacle that slides across a carry path, waits, and slides back (new plan, Step 5).

  python3 fake_obstacle.py _shape:=sphere _route:=red _speed:=0.1 _hold:=20
"""
import math

PICK = (-0.60, 0.0)
ROUTES = {"red": (-0.10, 0.55), "yellow": (-0.10, -0.55)}  # Blue shares the red route's first leg
TOP_Z = 0.55    # every shape reaches this high, so all of them block a carry at 0.52
START_D = 0.35  # metres outward from the path

# shape -> (SolidPrimitive dimensions, height). Box [x, y, z], cylinder [height, radius], sphere [radius]
SHAPES = {
    "small_box": ([0.10, 0.10, 0.10], 0.10),
    "tall_box": ([0.10, 0.10, 0.30], 0.30),
    "cylinder": ([0.25, 0.06], 0.25),
    "sphere": ([0.08], 0.16),
}


def position(route, t, speed, hold, start=START_D):
    """(x, y) at t seconds, or None when finished. Moves square to the path, on the side away from the base."""
    bx, by = ROUTES[route]
    mx, my = (PICK[0] + bx) / 2, (PICK[1] + by) / 2
    nx, ny = -(by - PICK[1]), bx - PICK[0]
    length = math.hypot(nx, ny) * (1 if nx * mx + ny * my > 0 else -1)
    nx, ny = nx / length, ny / length
    slide = start / speed
    if t > 2 * slide + hold:
        return None
    d = max(0.0, start - speed * t, speed * (t - slide - hold))
    return mx + nx * d, my + ny * d


def main():
    import rospy
    from geometry_msgs.msg import Pose
    from moveit_msgs.msg import CollisionObject
    from shape_msgs.msg import SolidPrimitive

    rospy.init_node("fake_obstacle", anonymous=True)
    shape = rospy.get_param("~shape", "small_box")
    dims, height = SHAPES[shape]
    route = rospy.get_param("~route", "red")
    speed = float(rospy.get_param("~speed", 0.1))
    if speed <= 0:
        raise ValueError("speed must be positive")
    hold = float(rospy.get_param("~hold", 20.0))
    kind = {"cylinder": SolidPrimitive.CYLINDER, "sphere": SolidPrimitive.SPHERE}.get(shape, SolidPrimitive.BOX)
    pub = rospy.Publisher("/uc8/items", CollisionObject, queue_size=10)
    rospy.sleep(1.0)  # let subscribers connect

    msg = CollisionObject()
    msg.header.frame_id = "base_link"
    msg.id = "obst_%s" % shape
    msg.pose.orientation.w = 1.0
    rate, start = rospy.Rate(10), rospy.Time.now()
    while not rospy.is_shutdown():
        xy = position(route, (rospy.Time.now() - start).to_sec(), speed, hold)
        if xy is None:
            break
        centre = Pose()
        centre.position.x, centre.position.y, centre.position.z = xy[0], xy[1], TOP_Z - height / 2
        centre.orientation.w = 1.0
        msg.header.stamp = rospy.Time.now()
        msg.operation = CollisionObject.ADD
        msg.primitives = [SolidPrimitive(type=kind, dimensions=dims)]
        msg.primitive_poses = [centre]
        pub.publish(msg)
        rate.sleep()
    msg.operation, msg.primitives, msg.primitive_poses = CollisionObject.REMOVE, [], []
    pub.publish(msg)
    rospy.sleep(0.5)  # let the REMOVE go out before exit


if __name__ == "__main__":
    main()

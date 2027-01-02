#!/usr/bin/env python3
"""Publish obstacles that slide across carry paths, wait, and slide back (new plan, Step 5).

  python3 fake_obstacle.py _shape:=sphere _route:=red _speed:=0.1 _hold:=20
  python3 fake_obstacle.py _route:=red _on_carry:=true _repeat:=true _hold:=20
  python3 fake_obstacle.py _route:=follow _on_carry:=true _repeat:=true
  python3 fake_obstacle.py _shape:=random _at:=random _route:=all _seed:=1 _hold:=60
"""
import math
import random

# the straight piece of each bin path that gets blocked (Blue also shares Red's first piece)
ROUTES = {"red": ((-0.60, 0.0), (-0.10, 0.55)),
          "yellow": ((-0.60, 0.0), (-0.10, -0.55)),
          "blue": ((0.30, 0.40), (0.50, 0.0))}
TOP_Z = 0.55    # every shape reaches this high, so all of them block a carry at 0.52
START_D = 0.35  # metres outward from the path
SPOTS = (0.35, 0.5, 0.65)  # fraction of the way along that piece

# shape -> (SolidPrimitive dimensions, height). Box [x, y, z], cylinder [height, radius], sphere [radius]
SHAPES = {
    "small_box": ([0.10, 0.10, 0.10], 0.10),
    "tall_box": ([0.10, 0.10, 0.30], 0.30),
    "cylinder": ([0.25, 0.06], 0.25),
    "sphere": ([0.08], 0.16),
}


def pick_random(seed, shape, at):
    """Replace "random" values. The same seed gives the same obstacle."""
    rng = random.Random(seed)
    chosen_shape, chosen_at = rng.choice(sorted(SHAPES)), rng.choice(SPOTS)
    return (chosen_shape if shape == "random" else shape,
            chosen_at if at == "random" else float(at))


def position(route, t, speed, hold, start=START_D, at=0.5):
    """(x, y) at t seconds, or None when finished. Moves square to the path, on the side away from the base."""
    (ax, ay), (bx, by) = ROUTES[route]
    mx, my = ax + (bx - ax) * at, ay + (by - ay) * at
    nx, ny = -(by - ay), bx - ax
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
    speed = float(rospy.get_param("~speed", 0.1))
    if speed <= 0:
        raise ValueError("speed must be positive")
    hold = float(rospy.get_param("~hold", 20.0))
    seed = int(rospy.get_param("~seed", random.randrange(1000)))
    route_param = rospy.get_param("~route", "red")
    any_carry = route_param in ("all", "follow")
    routes = sorted(ROUTES) if any_carry else [route_param]

    on_carry = rospy.get_param("~on_carry", False)  # appear while the arm carries to this bin
    delay = float(rospy.get_param("~delay", 0.3))
    repeat = rospy.get_param("~repeat", False)  # with on_carry: come back on every matching carry
    start_d = float(rospy.get_param("~start", 0.0 if on_carry else START_D))  # 0 = appear on the path
    def roll(n):  # n = how many times it has appeared before
        obstacles = []  # (route, spot, height, message)
        for i, route in enumerate(routes):
            shape, at = pick_random(seed + 1000 * n + i, rospy.get_param("~shape", "small_box"), rospy.get_param("~at_" + route, rospy.get_param("~at", 0.5)))
            dims, height = SHAPES[shape]
            kind = {"cylinder": SolidPrimitive.CYLINDER, "sphere": SolidPrimitive.SPHERE}.get(shape, SolidPrimitive.BOX)
            msg = CollisionObject()
            msg.header.frame_id = "base_link"
            msg.id = "obst_%s_%s" % (shape, route)
            msg.pose.orientation.w = 1.0
            msg.primitives = [SolidPrimitive(type=kind, dimensions=dims)]
            obstacles.append((route, at, height, msg))
            rospy.loginfo("[OBSTACLE] seed=%s #%d shape=%s route=%s at=%.2f", seed, n + 1, shape, route, at)
        return obstacles

    pub = rospy.Publisher("/uc8/items", CollisionObject, queue_size=10)
    rospy.sleep(1.0)  # let subscribers connect
    n = 0
    if on_carry:
        from std_msgs.msg import Bool
        released, last = [0], -1  # releases seen, and how many there were at the last appearance
        rospy.Subscriber("/ur10e/gripper_status", Bool,
                         lambda m: released.__setitem__(0, released[0] + (not m.data)))
    while True:
        if on_carry:
            from std_msgs.msg import String
            rospy.loginfo("[OBSTACLE] waiting for the arm to carry to %s", route_param)
            while True:
                colour = rospy.wait_for_message("/uc8/carry_start", String).data.lower()
                wanted = colour in ROUTES if any_carry else colour == routes[0]
                if wanted and released[0] > last:  # a retry of the same cube is left alone
                    break
            last = released[0]
            rospy.sleep(delay)
            rospy.loginfo("[OBSTACLE] appearing")
        obstacles, n = roll(n), n + 1
        if on_carry and route_param == "follow":
            obstacles = [o for o in obstacles if o[0] == colour]
        rospy.loginfo("[OBSTACLE] on route(s): %s", ", ".join(o[0] for o in obstacles))
        rate, start = rospy.Rate(10), rospy.Time.now()
        while not rospy.is_shutdown():
            t = (rospy.Time.now() - start).to_sec()
            if position(routes[0], t, speed, hold, start_d) is None:  # all share the same timing
                break
            for route, at, height, msg in obstacles:
                centre = Pose()
                centre.position.x, centre.position.y = position(route, t, speed, hold, start_d, at=at)
                centre.position.z = TOP_Z - height / 2
                centre.orientation.w = 1.0
                msg.header.stamp = rospy.Time.now()
                msg.operation = CollisionObject.ADD
                msg.primitive_poses = [centre]
                pub.publish(msg)
            rate.sleep()
        for _, _, _, msg in obstacles:  # a new message: msg keeps its shape for next time
            pub.publish(CollisionObject(header=msg.header, id=msg.id, operation=CollisionObject.REMOVE))
        rospy.loginfo("[OBSTACLE] gone")
        rospy.sleep(0.5)  # let the REMOVE go out before exit
        if not (on_carry and repeat) or rospy.is_shutdown():
            break


if __name__ == "__main__":
    main()

"""MoveIt side of the scene cube: performs the actions returned by scene_cube.SceneCube."""
import rospy
from moveit_commander import PlanningSceneInterface

from gripper_box import GRIPPER_BOX_ID, ensure_allowed
from scene_cube import ADD_OR_MOVE, ATTACH, DETACH, REMOVE, WARN

CUBE_ID = "scene_cube"   # reserved: the M3 scene sync must never add, move or remove it
CUBE_SIZE = (0.06, 0.06, 0.06)


class SceneCubeAdapter:
    def __init__(self, ee_link="tool0", touch_links=("tool0", "flange", "wrist_3_link")):
        self.ee_link = ee_link
        self.touch_links = list(touch_links)   # parameter: M3 adds a gripper box on tool0
        self.scene = PlanningSceneInterface(synchronous=True)

    def apply(self, actions):
        for kind, payload in actions:
            if kind == ADD_OR_MOVE:            # payload: PoseStamped; same ID replaces the box
                self.scene.add_box(CUBE_ID, payload, CUBE_SIZE)
                ensure_allowed(GRIPPER_BOX_ID, CUBE_ID)  # the fingers straddle the cube
            elif kind == ATTACH:
                self.scene.attach_box(self.ee_link, CUBE_ID, touch_links=self.touch_links)
            elif kind == DETACH:
                self.scene.remove_attached_object(self.ee_link, CUBE_ID)
            elif kind == REMOVE:
                self.scene.remove_world_object(CUBE_ID)
            elif kind == WARN:
                rospy.logwarn("scene_cube: %s", payload)

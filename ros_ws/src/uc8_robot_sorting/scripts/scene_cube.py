"""Scene-cube state logic. ROS-free: no rospy or moveit imports.

The caller feeds in events; each method returns a list of (action, payload)
tuples that a thin MoveIt adapter performs (Step 2).
"""
from enum import Enum


class State(Enum):
    ABSENT = "ABSENT"
    IN_SCENE = "IN_SCENE"
    ATTACHED = "ATTACHED"


ADD_OR_MOVE = "add_or_move"   # payload: pose
ATTACH = "attach"
DETACH = "detach"
REMOVE = "remove"
WARN = "warn"                 # payload: message


class SceneCube:
    def __init__(self, pose_silence_s=5.0, grasp_timeout_s=1.0):
        # grasp_timeout_s is a placeholder until Step 3 measures the
        # command -> gripper_status delay.
        self.state = State.ABSENT
        self.holding = False              # last gripper_status; False at startup
        self._pose_silence_s = pose_silence_s
        self._grasp_timeout_s = grasp_timeout_s
        self._last_pose_t = None
        self._last_pose = None
        self._grasp_sent_t = None         # set while waiting for status True
        self._release_sent = False

    def on_pose(self, t, pose):
        if self.state == State.ATTACHED:
            return []                     # the next cube's pose must not move the carried one
        same = self.state == State.IN_SCENE and pose == self._last_pose
        self.state = State.IN_SCENE
        self._last_pose_t, self._last_pose = t, pose
        return [] if same else [(ADD_OR_MOVE, pose)]

    def on_grasp_command(self, t):
        if self.holding:
            return [(WARN, "already holding, grasp command is not a new grasp")]
        if self.state != State.IN_SCENE:
            return [(WARN, "grasp command but no scene cube")]
        self._grasp_sent_t = t
        return []

    def on_release_command(self, t):
        if self.state == State.ATTACHED:
            self._release_sent = True
        return []

    def on_status(self, t, holding):
        was, self.holding = self.holding, holding
        if holding == was:
            return []
        if holding:
            if self._grasp_sent_t is not None and self.state == State.IN_SCENE:
                self._grasp_sent_t = None
                self.state = State.ATTACHED
                return [(ATTACH, None)]
            return [(WARN, "gripper_status true without a pending grasp command")]
        # holding went False
        if self.state == State.ATTACHED:
            if self._release_sent:
                self._release_sent = False
                self.state = State.ABSENT
                return [(DETACH, None), (REMOVE, None)]
            return [(WARN, "gripper_status false without a release command")]
        return []

    def tick(self, t):
        out = []
        if self._grasp_sent_t is not None and t - self._grasp_sent_t > self._grasp_timeout_s:
            self._grasp_sent_t = None
            out.append((WARN, "missed grasp: no gripper_status true in time"))
        if self.state == State.IN_SCENE and t - self._last_pose_t > self._pose_silence_s:
            self.state = State.ABSENT
            self._grasp_sent_t = None
            out.append((REMOVE, None))
        return out

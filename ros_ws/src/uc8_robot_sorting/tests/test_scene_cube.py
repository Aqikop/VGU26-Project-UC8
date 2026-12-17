import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from scene_cube import (SceneCube, State, ADD_OR_MOVE, ATTACH, DETACH,  # noqa: E402
                        REMOVE, WARN)

P1, P2 = "pose1", "pose2"


def names(actions):
    return [a[0] for a in actions]


def attached_cube():
    c = SceneCube()
    c.on_pose(0.0, P1)
    c.on_grasp_command(1.0)
    c.on_status(1.1, True)
    return c


class TestSceneCube(unittest.TestCase):
    def test_normal_cycle(self):
        c = SceneCube()
        self.assertEqual(c.on_pose(0.0, P1), [(ADD_OR_MOVE, P1)])
        self.assertEqual(c.on_pose(0.2, P2), [(ADD_OR_MOVE, P2)])   # moves the same cube
        self.assertEqual(c.on_grasp_command(1.0), [])
        self.assertEqual(c.on_status(1.1, True), [(ATTACH, None)])
        self.assertEqual(c.state, State.ATTACHED)
        self.assertEqual(c.on_release_command(5.0), [])
        self.assertEqual(c.on_status(5.1, False), [(DETACH, None), (REMOVE, None)])
        self.assertEqual(c.state, State.ABSENT)

    def test_missed_grasp_warns_and_keeps_cube(self):
        c = SceneCube(grasp_timeout_s=1.0)
        c.on_pose(0.0, P1)
        c.on_grasp_command(1.0)
        self.assertEqual(c.tick(1.5), [])
        self.assertEqual(names(c.tick(2.1)), [WARN])
        self.assertEqual(c.state, State.IN_SCENE)
        self.assertEqual(c.on_pose(3.0, P2), [(ADD_OR_MOVE, P2)])    # re-detected next cycle

    def test_pose_ignored_while_attached(self):
        c = attached_cube()
        self.assertEqual(c.on_pose(3.0, P2), [])
        self.assertEqual(c.state, State.ATTACHED)

    def test_pose_silence_removes_cube(self):
        c = SceneCube(pose_silence_s=5.0)
        c.on_pose(0.0, P1)
        self.assertEqual(c.tick(4.9), [])
        self.assertEqual(c.tick(5.1), [(REMOVE, None)])
        self.assertEqual(c.state, State.ABSENT)

    def test_attached_cube_never_times_out(self):
        self.assertEqual(attached_cube().tick(100.0), [])

    def test_duplicate_release_is_harmless(self):
        c = attached_cube()
        c.on_release_command(5.0)
        c.on_status(5.1, False)
        self.assertEqual(c.on_status(5.2, False), [])
        self.assertEqual(c.state, State.ABSENT)

    def test_status_already_true_at_grasp_command(self):
        c = attached_cube()
        self.assertEqual(names(c.on_grasp_command(6.0)), [WARN])
        self.assertEqual(c.state, State.ATTACHED)
        # same case from IN_SCENE: stray True, then a grasp command
        c = SceneCube()
        c.on_pose(0.0, P1)
        self.assertEqual(names(c.on_status(0.5, True)), [WARN])
        self.assertEqual(names(c.on_grasp_command(1.0)), [WARN])
        self.assertEqual(c.tick(2.5), [])                            # no pending grasp to time out

    def test_interrupted_cycle_survives_boundary(self):
        c = attached_cube()
        self.assertEqual(c.on_pose(10.0, P2), [])                    # next detection ignored
        self.assertEqual(c.state, State.ATTACHED)
        self.assertEqual(names(c.on_grasp_command(11.0)), [WARN])    # Unity also ignores it
        c.on_release_command(15.0)
        self.assertEqual(c.on_status(15.1, False), [(DETACH, None), (REMOVE, None)])
        self.assertEqual(c.on_pose(16.0, P2), [(ADD_OR_MOVE, P2)])   # stream re-adds the cube

    def test_same_pose_is_not_resent_but_refreshes_silence(self):
        c = SceneCube()
        c.on_pose(0.0, P1)
        self.assertEqual(c.on_pose(0.2, P1), [])
        self.assertEqual(c.tick(5.1), [])                            # silence clock restarted at 0.2
        self.assertEqual(c.tick(5.3), [(REMOVE, None)])

    def test_grasp_command_without_cube_warns(self):
        self.assertEqual(names(SceneCube().on_grasp_command(0.0)), [WARN])


if __name__ == "__main__":
    unittest.main()

# Week 11 docs: cube-in-scene (Step 6)

Commit these separately from the code, as `docs: cube-in-scene glossary, ADR and limitations`.
Each section says which file it goes into. I have not seen the current `docs/decisions.md`, the state machine docstring or the M2 limitations list, so check the format there before pasting.

Numbering: the cube-in-scene plan called its decisions Q1 to Q7, which collides with `docs/decisions.md` (where Q3 and Q4 already mean other things). They are written as **C1 to C7** below.

---

## 1. `GLOSSARY.md` (new file at repo root)

```markdown
# Glossary

**Target cube** — the one cube at the pick zone whose pose arrives on `/detected_object_pose` and that the arm picks this cycle. Other cubes on the belt are not modelled in MoveIt.

**Scene cube** — the MoveIt `CollisionObject` (fixed ID `scene_cube`, 0.06 m box) that represents the target cube in the PlanningScene. It exists from detection until the release is confirmed. The ID is reserved: the M3 Obstacle Stream scene sync must never add, move or remove it.

**Grasp feedback** — Unity's `/ur10e/gripper_status` (`Bool isHolding`, published on change only, not latched). It is the source of truth for whether the cube is held. `/ur10e/gripper_command` is only an intent.

**Attached** — the scene cube is an `AttachedCollisionObject` on the arm's tool link (`touch_links`: `tool0`, `flange`, `wrist_3_link`). It starts when grasp feedback turns true after a grasp command and ends when it turns false after a release. It is separate from Unity's own parenting of the cube to `tool0`. In RViz an attached cube is drawn in the scene robot's colour (purple).

**Planning scene** — MoveIt's model of the world. **Unity scene** — the simulated world. They are two models; this feature keeps the target cube consistent between them. MoveIt's robot model ends at `tool0`; the gripper fingers exist only in Unity.

**Pose silence** — no `/detected_object_pose` for more than 5 s. The scene cube is then removed (this also covers the spawner's 90 s cube lifetime).
```

---

## 2. `docs/adr/0001-moveit-follows-unity-grasp-feedback.md` (new file)

```markdown
# MoveIt follows Unity grasp feedback

Status: accepted (2026-12-16)

The target cube is modelled in the MoveIt planning scene. It is attached when Unity's `/ur10e/gripper_status` becomes true after a grasp command, and detached when it becomes false after a release command. The grasp command is only an intent.

Why: Unity decides whether the grasp physically happened. Attaching on the command would let MoveIt disagree with Unity after a missed grasp, an interrupted cycle or an unexpected drop.

Consequences:

- A missed grasp leaves the cube in the scene and it is re-detected next cycle (stop-and-pick only). On a running belt the cube leaves, and pose silence removes the scene cube.
- The status topic is change-only, so the scene logic keeps the last value and assumes `False` at startup.
- A status change with no matching command (true with no pending grasp, false while attached with no release) is only logged as a warning and changes no state. Following Unity blindly was the alternative; it was not chosen.
- The grasp-confirmation timeout is 1.0 s, a placeholder. The command-to-status delay was 68 to 164 ms over 13 cycles.
- `grasp_success` is still command-based. This ADR does not change that.
```

---

## 3. `docs/decisions.md` (append; match the file's existing format)

```markdown
### Cube in the MoveIt scene (Week 11, lecturer's M2 feedback)

| # | Decision |
|---|---|
| C1 | Only the target cube goes into the MoveIt scene. |
| C2 | It appears at detection. Gripper-cube contact is allowed during descent and grasp. It is attached on grasp. |
| C3 | Built before the M3 work; the M3 abort spikes run alongside it, read-only. |
| C4 | Attach and detach follow Unity's `gripper_status`; the grasp command is only an intent. See `docs/adr/0001-moveit-follows-unity-grasp-feedback.md`. |
| C5 | Missed grasp: warn, do not attach, continue the cycle as before. |
| C6 | Evidence: one RViz recording per colour and a regression of at least 3 cycles per colour. |
| C7 | One fixed-ID scene cube. Pose updates are ignored while attached. It is removed on confirmed release or after pose silence (5 s). |

Added during the build:

- The contact-exceptions check (descent with exceptions off, then on) was deferred to live cycles. Exceptions are added only if descent fallbacks become frequent. In 36 regression cycles, `Blended descent failed` appeared 0 times.
- A repeated identical pose refreshes the silence clock but does not re-send the box.
```

---

## 4. `task_state_machine.py` docstring (surgical fix)

Find the sentence claiming the node syncs with the PlanningScene:

```bash
grep -n -i "planningscene\|planning scene" ros_ws/src/uc8_robot_sorting/scripts/task_state_machine.py | head
```

Replace it with wording that matches what the code does now:

```text
Static workcell boxes are added to the PlanningScene at startup. The target cube is
added by SceneCube (scene_cube.py) when a pose arrives, attached when
/ur10e/gripper_status turns true after a grasp command, and removed after release or
5 s of pose silence. Other belt cubes are not modelled.
```

Edit the docstring only. Do not touch the code around it.

---

## 5. M2 limitations list (add these; keep the existing items)

Find where M2 limitations are listed (`uc8-m2-report.md` section 6 is the report copy; the repo may also have them in `docs/`).

```markdown
- **P1. A failed plan can count as success.** In `move_cartesian_line`, the last fallback calls `group.plan()` then `group.execute()` without checking that planning succeeded. A failed plan is an empty trajectory, and executing it appears to return success. Seen in the log of an earlier trial (descent fallback printed `Fail: ABORTED: No motion plan found` twice, yet the cycle completed). Found by reading the code and the log; not reproduced in a test. Not fixed.
- **P2. An interrupted cycle leaves the cube held.** If a cycle is cut off while holding, Unity keeps the cube attached to the tool, the system returns to IDLE, and the next grasp command does nothing (already holding). With the scene cube, MoveIt stays ATTACHED too, so both models agree, but the next release drops the old cube. Not fixed.
- The scene cube covers the target cube only. The gripper fingers are not in the MoveIt model, so the planner cannot see finger collisions.
- No contact exceptions between the scene cube and the arm links were needed in the regression (0 descent fallbacks in 36 cycles). The risk that an attached cube resting on the belt is seen as touching `conveyor_body` did not occur.
- The missed-grasp path (C5) was not exercised live: every one of the 36 regression cycles had a status True.
- `grasp_success` is command-based, not verified object state.
```

# UC8 Weekly Report: Week 12

Project: UC8, robotic arm conveyor pick-and-place with obstacle avoidance (UR10e, ROS 1 Noetic, MoveIt 1, Unity 2022.3)
Period: Week 12 (2026-12-22 to 2026-12-28), including preparation on 12-21. Written 2026-12-26.
Repo: `lnkduyy/VGU26-Project-UC8`. PR #7 (`feat/week12`) and PR #8 (`fixes`) are merged into `main` (`de7b723`).
Milestone context: the M3 report and the Final are both on 2027-01-19.

> Draft for the team lead to compile. Per-member hours are `TODO`. Live results come from runs on the lab machine; they were not re-run for this report. The unit tests were re-run on merged `main`: 51 OK.

## 1. Summary

1. **Picking on a running belt works at 0.1 m/s.** The Week 12 checkpoint asked for 5 consecutive picks; the run gave 7 of 7.
2. **Lecturer's Week 11 feedback addressed.** The leftover camera object is gone, the MoveIt scene was brought closer to Unity, the path to each bin now repeats, and the obstacle avoidance is drawn in RViz and Unity.
3. **Spikes for the obstacle work recorded.**
4. **Not done:** Unity obstacle items and the Obstacle Stream publisher (plan Step 6).

## 2. Running-belt picking (R9)

### 2.1 What was built

- A Unity switch, `stopBeltAtPickZone`. Stop-and-pick stays the default.
- Stamped target pose, target type and belt speed topics.
- A belt speed estimator and arrival predictor, with unit tests.
- A running-belt mode in the state machine (`_running_belt:=true`): the arm waits at a fixed intercept plane and times its descent.

### 2.2 Checkpoint (2026-12-22)

0.1 m/s, spawn gap 22 s, one session, obstacle items off.

| Measure | Result |
|---|---|
| Consecutive cycles | 7 (3 Red, 3 Blue, 1 Yellow) |
| `gripper_status` true | 7 of 7 |
| Grasp offset along the belt | at most 0.006 m (proposed limit 0.03 m) |
| Vertical grasp offset | 0 |
| HOLD, ABORTED, INTERRUPTED, too close to catch | 0 |
| Estimated belt speed | 0.098 to 0.101 m/s (true: 0.100) |
| Cycle time | 16.09 to 23.50 s |

Evidence: `experiments/week12/checkpoint/`.

### 2.3 Limits

- One speed, one session, 7 picks. The speed ramp has not been run.
- The grasp is a 9 cm sphere check in Unity. With the 6.5 cm vertical offset, the timing tolerance is about ±0.62 s at 0.1 m/s. The Week 12 plan says ±0.9 s, which is wrong.
- A wide spawn gap is needed because the arm cannot keep up with normal spacing. It was 18 s in the plan, 22 s at the checkpoint, and 24 s is now recommended after the path drawing made Blue cycles longer.
- Grasp success is still based on the gripper signal; we do not check that the cube lands in the bin.

### 2.4 Spikes

| Spike | Result |
|---|---|
| S1 validity check latency (5 swept boxes, 500 calls) | median 0.16 ms, p95 0.92 ms, max 10.67 ms |
| S2 cancel to stop, ROS side (5 trials) | 85 to 98 ms, at 100 ms sampling |
| S3 grasp radius | 0.09 m |
| S4 gripper | open width 11.2 cm, fingertip 7.2 cm from gripper root |
| S5 contact | no contact callbacks; gripper part colliders are destroyed; arm link colliders not checked |
| Unity to ROS clock offset | stepped by about 4.4 s during the run, cause not determined |

What this means for Week 13:

- A contact logger based on colliders would miss finger hits.
- The planned gripper box (9.2 cm plus 1 to 2 cm) is too small or barely enough for an 11.2 cm open width.
- A fixed clock offset cannot be used to convert Unity stamps.
- The delay of the Unity arm behind ROS is not measured.

## 3. Lecturer's Week 11 feedback (received 2026-12-23)

| # | Feedback | What we did | Status |
|---|---|---|---|
| 1 | Remove the leftover vision object; Unity and RViz scenes must be identical | Removed the camera publisher and vision launch. MoveIt scene now matches Unity's belt height, rails and open bins | Partly: see 3.3 |
| 2 | Show clearly how the arm avoids obstacles | Red obstacle-blind path, green executed path, markers where the red path would hit | Done, not yet reviewed by the lecturer |
| 3 | Take the most optimal path; consistent with static obstacles | The first full path per bin is saved and replayed; the return reverses it | Consistent: yes. Optimal: no |

### 3.1 Consistent paths

The return to standby now plays the outbound path backwards. The first full path to each bin is saved and replayed on later cycles. Saved paths are cleared when the node restarts.

| Live check | Result |
|---|---|
| Default mode | 22 cycles, 19 path replays and 22 returns succeeded, no HOLD or ABORTED |
| Running belt, gap 22 s | 12 cycles, no HOLD or ABORTED, grasp offset -0.010 to +0.002 m |
| Blue cycle time | 22.02 s first, 20.66 to 20.90 s replayed |
| Yellow cycle time | 16.62 s first, 16.14 to 16.30 s replayed |

The saved path is the first one that planned fully, not the best of several. Choosing among candidates is deferred.

### 3.2 Path picture

- **Red:** a direct joint-space path that ignores obstacles. It is never executed.
- **Green:** the path the arm executes.
- **Hit markers:** every obstacle the red path would hit. For Blue these are the left shield and the control box. The hitting part is usually the carried cube.

Lines and dots appear in both RViz and Unity; text labels and the ghost arm are in RViz only. The last Unity version was checked in default mode. The running belt has not been run with the all-obstacle markers or the Unity lines.

### 3.3 Remaining scene differences

The gripper, spare belt cubes and waypoint spheres exist only in Unity. Some MoveIt shapes are simplified (the conveyor is a solid block, the control box is 0.42 m tall against 0.38 m). Whether the lecturer accepts this as identical is unknown.

The Week 8 benchmark and the M2 results used the old geometry (belt 5 cm lower, solid bins). State this if those numbers are reused.

## 4. Open problems and risks

- Replayed and reversed paths are not collision-checked. This is acceptable only while obstacles are static; M3 needs a check before execution.
- Speed scaling of 1.8 to 2.4 on top of velocity scaling 1.0 may exceed real UR10e joint limits. Not checked.
- The obstacle side of M3 (items, scene sync, watchdog, reaction rules, contact logger) has not been started, with about three weeks to 2027-01-19.
- Questions for the lecturer are unanswered: what continuous picking requires, how M3 and the Final are graded on the same day, and whether the stated limitations are acceptable.
- Owners and availability for Weeks 13 to 15 are not agreed.

## 5. Plan for Week 13 (2026-12-29 to 2027-01-04)

Proposed, not yet agreed by the team.

1. Unity obstacle items and Obstacle Stream publisher (carried over).
2. Scene sync node, gripper box, swept boxes.
3. Collision watchdog, reaction rules, contact logger.
4. Collision check before any saved path is replayed.
5. Set pass thresholds from the spikes.

## 6. Team log

| Member | Work this week | Hours |
|---|---|---|
| Lê Ngọc Khang Duy | TODO | TODO |
| Lê Trí Dũng | TODO | TODO |
| Nguyễn Mạnh Khôi | TODO | TODO |
| Phạm Khắc Uy | TODO | TODO |

Commits:

- Running belt (PR #7): `14bd431`, `0b2134b`, `ca568ad`, `696a669`, `cc69654`, `e4d80a7`, `51b1eb0`, `eebb5fc`
- Feedback fixes (PR #8): `5254af6`, `6cadab0`, `5d01502`, `afad1f8`, `f337dae`, `cb34a5b`, `686d120`

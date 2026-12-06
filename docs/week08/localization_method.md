# R7 localization method (DRAFT, not yet validated)

Goal: pixel centroid of a cube in the camera image to (X, Y, Z) in `base_link`. R7 done when 10 measured points are within 20 mm of ground truth.

Status: draft. Code in `localization.py`, edits in `vision_node_edits.md`, test in `r7_test.py`. Derived from Unity Inspector readings (2026-12-05) with a pinhole model. Nothing below is measured against ground truth yet. The 10-point test (section 5) decides.

## 1. Facts from the scene

| Item | Value | Source |
|---|---|---|
| Camera position (Unity) | (0, 0.75, -1.1) | `OverheadCamera_CV` Transform |
| Camera rotation | (50, 0, 0), pitch 50 deg down, looking toward +z | Transform |
| Field of view | 48 deg, **vertical**, Physical Camera off | Camera component |
| Image | 640 x 480 | Overhead Camera Publisher |
| Belt | position (0, 0.1, -0.6), scale (3.6, 0.1, 0.35), top surface Y = 0.15 | `Conveyor` Transform |
| Cube | scale 0.06, centre Y = 0.18 (bottom on the belt top) | `Cube_*` Transform |
| Robot base | `ur10e` root at (0,0,0), rotation 0 | Transform |
| Pick station | Unity (0, 0.18, -0.6) = ROS (-0.6, 0, 0.18) | `PickZoneSensor` stop X = 0 |
| Belt speed | 0.3 m/s along Unity +x (= ROS -Y) | `ConveyorController` |

Frames: Unity world origin equals `base_link` (ur10e root at 0). ROS X = Unity z, ROS Y = -Unity x, ROS Z = Unity y.

Unchecked: that the `Camera` render uses exactly the `OverheadCamera_CV` Transform at runtime (the publisher also has a "Mount" copy with the same numbers); lens distortion is assumed zero.

## 2. Method: ray to ground plane

Intrinsics: `fx = fy = (480/2) / tan(24 deg) = 539.0 px`, principal point `(320, 240)`.

For pixel `(u, v)`: `a = (u-320)/fx`, `b = (v-240)/fy`. Ray in Unity world: `d = (a, -sin(p) - cos(p)*b, cos(p) - sin(p)*b)` with `p = 50 deg`. Intersect the horizontal plane `y = h` from the camera position, then convert to ROS.

Plane height `h`: use **0.18** (cube centre) for the centroid of the cube blob. The centroid of the visible faces is not exactly the 3D centre, so expect a few mm of bias; the 10-point test measures it.

`Z` published = `h` (0.18). This replaces the fixed `pick_surface_z = 0.05`.

## 3. What the current `vision_detector_node.py` does wrong

It uses `ros_x = -0.60 - (v-240)*0.001985` and `ros_y = -(u-320)*0.001985`. Three problems (model numbers, `loc.py` check):

1. It assumes the image centre is the pick station. The station is at row about 228, so X is about +23 mm off. Measured vision-only picks: X = -0.575, model predicts -0.577.
2. One scale for both axes. Across the belt the true scale is about 1.41 mm/px, not 1.985, so Y is overstated by about 40%. A cube at true Y = 0.10 reads 0.141. Along the belt axis (X) the scale changes with the row.
3. Z is a constant (0.05) while the cube centre is at 0.18.

## 4. When to publish (decided: A, plane at 0.18)

Publish only when the cube is at rest: the blob centroid stays within 2 px for 5 frames (about 0.33 s at 15 Hz). This fixes the mid-slide poses (Y = 0.147 to 0.163 in 4 of 27 vision picks). Plane height is `belt_top 0.15 + cube 0.06 / 2 = 0.18`, set from parameters in `localization.py`.

This is Stop-and-Pick (M2, Q3 in `docs/decisions.md`). It does not work with a moving belt: the stability check never fires. Continuous Picking is mandatory at Final (W15), see section 7.

## 5. Test protocol (10 points)

1. Belt stopped. Place a cube at 10 known ground-truth positions (Unity transform), spread over the pick window, not only the centre.
2. Record vision pose and Unity truth for each.
3. Report per-point error in mm (X, Y, Z), mean and max. Pass = every point <= 20 mm. Report misses.
4. Use a separate set from any tuning of HSV thresholds.

## 6. Open items

- Confirm vision is the only pose source during the test (set `PickZoneSensor` Localization Reporter to None after Play starts, or add a bool).
- Confirm whether blob centroid bias needs an offset.
- Colour and blob area gating (area dropped from 2552 px to 1476 px in one log pair, cause unknown).

## 7. Later (M3, W11 to W14): continuous picking

Not built now. Three things to keep cheap:

- `pix_to_base` stays a pure function (pixel in, base_link out). The moving-belt version reuses it.
- Use the image message header stamp, not `time.time()`, for the pose time. Needed for `p_pick = p_last + v * dt`.
- Time budget: 0.3 m/s means 20 mm in 67 ms. The image-to-pose delay must be measured to well under that.

When the belt keeps moving, `PickZoneSensor` must stop braking it, and the stable-centroid gate is replaced by the velocity-based prediction.

## 8. R7 result (2026-12-06)

Setup: vision only (Unity reporter set to None), belt stopped, sensor script off, one cube at a time, rotation 0, no arm, plane at 0.18, publish when the cube is at rest. Truth = the cube's Unity Position from the Inspector, converted to `base_link`. Data: `r7_test_10pts.csv` (points 1 to 7, 9, 10 from run 1; point 8 re-run separately because the cube had expired, same setup).

| Points | Max 3D error | Mean 3D error | Limit |
|---|---|---|---|
| 10 | 2.6 mm | 1.8 mm | 20 mm |

Per point 3D error (mm): 1.6, 1.8, 0.8, 2.6, 1.8, 2.4, 2.4, 2.0, 1.5, 0.8. Before the fix the station read X = -0.575 (25 mm off).

Limits of this result:
- Z is the constant plane height, not measured, so the 3D error equals the XY error.
- Static cube, rotation 0, no arm. Rows with a smaller blob area (X = -0.622, -0.529, -0.527) appeared during picks with the arm near the cube; this test does not cover them.
- Ideal simulated camera: no noise, no lens distortion. The camera model uses the same Inspector numbers as the scene.
- The pass rule (3D error of every point <= 20 mm) is our reading of R7; check `docs/backlog.md`.

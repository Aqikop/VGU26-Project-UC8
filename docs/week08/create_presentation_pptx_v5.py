#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Week 08 review deck, compact version (8 slides, about 10 minutes).
Audience: lecturer as technical + business customer. Order: what we did,
results, then how we did it. Plain wording, few numbers per slide.

Reuses the helpers (palette, cards, tables, charts) of create_presentation_pptx.py,
so keep both files in the same folder. Each test has its own 'how' slide placed before its results. Screenshots are cropped copies in ./images. Does not touch the earlier versions.
Run:  python3 create_presentation_pptx_v5.py
"""

import os

import create_presentation_pptx as base
from create_presentation_pptx import (
    COLOR_ACCENT, COLOR_DANGER, COLOR_DARK_BG, COLOR_GRAY, COLOR_PRIMARY, COLOR_SLATE_CARD,
    COLOR_SLATE_LINE, COLOR_SUCCESS, COLOR_TEXT_LIGHT, COLOR_TEXT_MUTED, COLOR_WARNING,
    COLOR_BORDER, COLOR_CARD_BG, L, MSO_ANCHOR, MSO_SHAPE, Inches, Pt,
    add_banner, add_bar_chart, add_bullet, add_header, add_notes, add_table, add_text,
    create_card, draw_scene, set_shape_flat,
)
from pptx import Presentation
from pptx.enum.text import PP_ALIGN

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
base.TOTAL = 8  # page badge shows 02/08 etc.


def add_image(slide, name, left, top, width=None, height=None):
    """Place a cropped screenshot from ./images with a thin border."""
    pic = slide.shapes.add_picture(os.path.join(IMG_DIR, name), left, top, width=width, height=height)
    pic.line.color.rgb = COLOR_BORDER
    pic.line.width = Pt(1)
    return pic


def build(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ---------------------------------------------------------------- 01 cover
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    set_shape_flat(bg, COLOR_DARK_BG)
    st = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.12))
    set_shape_flat(st, COLOR_ACCENT)
    add_text(s, Inches(1.0), Inches(1.3), Inches(11.3), Inches(0.4),
             "VIETNAMESE-GERMAN UNIVERSITY — ROBOTIC PROJECT COURSE 2026",
             size=13, bold=True, color=COLOR_ACCENT)
    add_text(s, Inches(1.0), Inches(1.85), Inches(11.3), Inches(0.8),
             "Robotic Arm Conveyor Pick-and-Place", size=38, bold=True, color=COLOR_TEXT_LIGHT)
    add_text(s, Inches(1.0), Inches(2.75), Inches(11.3), Inches(0.9),
             "Week 08 Review: Planning Around Walls and Locating Objects with Vision",
             size=22, bold=True, color=COLOR_ACCENT)
    add_text(s, Inches(1.0), Inches(3.55), Inches(11.3), Inches(0.4),
             "10-minute progress review — requirements R7 (object position) and R8 (obstacle avoidance)",
             size=14, color=COLOR_GRAY)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.5),
                              Inches(11.333), Inches(1.9))
    card.adjustments[0] = 0.06
    set_shape_flat(card, COLOR_SLATE_CARD, COLOR_SLATE_LINE)
    rows = [("Done:", "a test of 5 path-planning methods around walls, and a new vision position method."),
            ("Found:", "the robot was mostly picking with Unity's exact position, not the camera's."),
            ("Open:", "why some planned paths are rejected by the safety check; planner not yet in the robot's task logic.")]
    for i, (k, v) in enumerate(rows):
        y = Inches(4.75 + i * 0.52)
        add_text(s, Inches(1.4), y, Inches(1.2), Inches(0.4), k, size=15, bold=True, color=COLOR_ACCENT)
        add_text(s, Inches(2.6), y, Inches(9.5), Inches(0.45), v, size=15, color=COLOR_TEXT_LIGHT)
    add_notes(s, "0:30. One sentence per line: what we did, what we found, what is still open.")

    # ---------------------------------------------------------------- 02 at a glance
    s = prs.slides.add_slide(blank)
    add_header(s, "What We Did", "Week 08 at a Glance", 2)
    add_text(s, Inches(0.8), Inches(1.55), Inches(11.7), Inches(0.5),
             "Lecturer feedback in Week 07: focus on the robot arm and stress-test it. We did that in two parts.",
             size=14, color=COLOR_TEXT_MUTED)
    tiles = [
        ("8,712", "test runs, no Unity needed",
         "Path planning around walls, 5 methods, 4 scenes. Detouring planners succeed 92 to 99.8% where straight-line motion reaches 0%.",
         COLOR_ACCENT),
        ("2.6 mm", "worst vision position error",
         "10 test points against a 20 mm limit. The camera now gives the object's position in the robot's frame.",
         COLOR_SUCCESS),
        ("17 of 19", "picks used Unity's exact position",
         "Found this week: vision was not driving the pick. Fixed for the vision-only path.",
         COLOR_WARNING),
    ]
    for i, (big, label, text, col) in enumerate(tiles):
        x = Inches(0.8 + i * 3.97)
        tile = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.2), Inches(3.77), Inches(3.5))
        tile.adjustments[0] = 0.04
        set_shape_flat(tile, COLOR_CARD_BG, COLOR_BORDER)
        add_text(s, x + Inches(0.25), Inches(2.4), Inches(3.3), Inches(0.8), big, size=38, bold=True, color=col)
        add_text(s, x + Inches(0.25), Inches(3.2), Inches(3.3), Inches(0.6), label, size=14, bold=True,
                 color=COLOR_PRIMARY)
        add_text(s, x + Inches(0.25), Inches(3.9), Inches(3.3), Inches(1.7), text, size=15,
                 color=base.COLOR_TEXT_MAIN)
    add_banner(s, "Scope: our own test scenes, not a standard benchmark (the lecturer did not name one). Limits are shown next to each result.",
               top=5.95, height=0.95)
    add_notes(s, "1:00. Three numbers: 8,712 runs, 2.6 mm, 17 of 19. Say clearly the scenes are custom.")

    # ---------------------------------------------------------------- planner test: how
    s = prs.slides.add_slide(blank)
    add_header(s, "How We Did It: Planner Test", "Four Test Scenes, 18 Routes, 5 Methods", 3)
    scenes = [("scene_S1.png", "Current layout", "low side shields, 0.44 m opening"),
              ("scene_S2.png", "Wall, wide gap", "gap 0.44 m"),
              ("scene_S3.png", "Wall, narrow gap", "gap 0.35 m (minimum 0.327 m)"),
              ("scene_S4.png", "Closed wall", "failure test only")]
    for k, (img, title, cap) in enumerate(scenes):
        x = Inches(0.8 + k * 2.98)
        add_image(s, img, x, Inches(1.6), width=Inches(2.78))
        add_text(s, x, Inches(3.72), Inches(2.78), Inches(0.25), title, size=12, bold=True,
                 color=COLOR_PRIMARY, align=PP_ALIGN.CENTER)
        add_text(s, x, Inches(3.98), Inches(2.78), Inches(0.25), cap, size=10,
                 color=COLOR_TEXT_MUTED, align=PP_ALIGN.CENTER)
    c = create_card(s, Inches(0.8), Inches(4.5), Inches(3.8), Inches(2.4), "Routes")
    add_bullet(c, "", "18 start and goal pairs between the pick position and the three bins, both directions.", size=13)
    add_bullet(c, "", "Each pair checked as valid before the run.", size=13)
    c = create_card(s, Inches(4.75), Inches(4.5), Inches(3.8), Inches(2.4), "Methods and repeats")
    add_bullet(c, "", "4 path planners plus a straight-line baseline.", size=13)
    add_bullet(c, "", "50 runs per route (10 for the two slow planners), 5 s limit each.", size=13)
    c = create_card(s, Inches(8.7), Inches(4.5), Inches(3.83), Inches(2.4), "Setup")
    add_bullet(c, "", "MoveIt only, simulated motion, no Unity.", size=13)
    add_bullet(c, "", "Measured: success rate and path length. The closed wall tests how failures are reported.", size=13)
    add_notes(s, "1:00. Screenshots are the MoveIt (RViz) planning scenes. The wall replaces the low shields in the wall scenes so the gap is the only way through. The narrow gap is our choice, about 20% below the wide gap; the measured minimum is 0.327 m. From this angle the two gaps look alike, so read the captions.")

    # ---------------------------------------------------------------- 03 result planning
    s = prs.slides.add_slide(blank)
    add_header(s, "Result 1: Planning Around Walls", "Straight-Line Motion Fails at a Wall; Path Planners Succeed", 4)
    add_bar_chart(
        s, Inches(0.8), Inches(1.6), Inches(7.3), Inches(5.3),
        ["Straight-line", "RRTConnect", "BiTRRT", "PRM*"],
        [("Current layout", (61.1, 100.0, 100.0, 100.0)),
         ("Wall, gap 0.44 m", (0.0, 99.8, 98.1, 98.3)),
         ("Wall, gap 0.35 m", (0.0, 97.1, 92.2, 97.8))],
        [COLOR_GRAY, COLOR_ACCENT, COLOR_PRIMARY],
        "Share of runs that reach the goal (%)", number_format="0.0", max_val=115)
    c = create_card(s, Inches(8.3), Inches(1.6), Inches(4.23), Inches(5.3), "What it means")
    add_bullet(c, "Walls need detours:", "straight-line motion reaches the goal in none of the 18 routes behind a wall.", size=13)
    add_bullet(c, "Three planners work:", "RRTConnect, BiTRRT and PRM* reach the goal in 92 to 99.8% of runs.", size=13)
    add_bullet(c, "Shorter paths:", "RRTConnect paths are about twice as long as BiTRRT and PRM* paths.", size=13)
    add_bullet(c, "Not usable:", "a fifth method, RRT*, reached the goal in only 17% on walls.", size=13, color=COLOR_WARNING)
    add_bullet(c, "Caution:", "differences of a few percent are not a ranking.", size=13, color=COLOR_WARNING)
    add_notes(s, "1:30. Straight-line motion is what the robot mostly uses today. Path length: median 8.6 vs 3.8 vs 3.5 rad on the wide-gap wall. PRM* and RRT* ran 10 times per route, the others 50.")

    # ---------------------------------------------------------------- 04 result reliability
    s = prs.slides.add_slide(blank)
    add_header(s, "Result 2: Reliability", "Where It Still Fails: Mostly on the Way Back to Standby", 5)
    add_text(s, Inches(0.8), Inches(1.55), Inches(6.0), Inches(0.35),
             "Wall with 0.35 m gap: share of runs that succeed", size=13, bold=True, color=COLOR_PRIMARY)
    add_table(s, Inches(0.8), Inches(1.95), Inches(6.0),
              ["Planner", "Standby → bin", "Bin → standby"],
              [["RRTConnect", "100%", "94.2%"],
               ["BiTRRT", "99.8%", "84.7%"],
               ["PRM*", "100%", "95.6%"]],
              [2.2, 1.9, 1.9], row_h=0.55)
    add_text(s, Inches(0.8), Inches(4.25), Inches(6.0), Inches(0.9),
             "119 of the 122 rejected paths on the walls are on the return routes. The wide-gap wall shows the same pattern, milder.",
             size=13, color=COLOR_TEXT_MUTED, italic=True)
    c = create_card(s, Inches(7.1), Inches(1.6), Inches(5.43), Inches(3.45), "Open issue",
                    "Cause not found", sub_color=COLOR_WARNING)
    add_bullet(c, "What happens:", "a planner returns a path, then MoveIt's own safety check rejects it.", size=13)
    add_bullet(c, "Likely suspects:", "check resolution too coarse, scene mismatch, or post-processing. None tested yet.", size=13)
    add_bullet(c, "Effect:", "read the failure rates as depending on MoveIt's default settings.", size=13, color=COLOR_WARNING)
    c = create_card(s, Inches(0.8), Inches(5.25), Inches(11.73), Inches(1.65), "Closed wall: how do planners say \"impossible\"?")
    add_bullet(c, "Finding:", "for the same impossible goal, RRTConnect says \"timed out\", BiTRRT and PRM* say \"goal invalid\", and RRT* spends the full 5 s. The robot's task logic needs its own validity check and a no-path hold.", size=13, space_after=0)
    add_notes(s, "1:30. Be direct: we found the pattern, not the cause. We chose to write up results first and skip the experiment that would separate the causes.")

    # ---------------------------------------------------------------- vision test: how
    s = prs.slides.add_slide(blank)
    add_header(s, "How We Did It: Vision Position Test", "From Camera Pixel to Robot Position", 6)
    steps = [("1. Camera sees the cube", "The tilted camera in the Unity scene finds the cube's colour and pixel position."),
             ("2. Ray meets the belt plane", "A line from the camera through that pixel meets the plane at cube-centre height (0.18 m)."),
             ("3. Position in robot frame", "The point is converted to the robot's base frame and published once the cube is still.")]
    for k, (title, text) in enumerate(steps):
        x = Inches(0.8 + k * 4.07)
        c = create_card(s, x, Inches(1.6), Inches(3.6), Inches(1.8), title)
        add_bullet(c, "", text, size=13, space_after=0)
        if k < 2:
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(3.68), Inches(2.35), Inches(0.31), Inches(0.4))
            set_shape_flat(arr, COLOR_ACCENT)
    add_image(s, "camera_view.png", Inches(0.8), Inches(3.65), height=Inches(2.7))
    add_text(s, Inches(0.8), Inches(6.42), Inches(3.6), Inches(0.4),
             "What the camera sees (Unity, front-tilted view)", size=10.5, color=COLOR_TEXT_MUTED, align=PP_ALIGN.CENTER)
    c = create_card(s, Inches(4.75), Inches(3.65), Inches(7.78), Inches(2.7), "The test")
    add_bullet(c, "", "Belt stopped, vision only, one cube moved to 10 spots.", size=13)
    add_bullet(c, "", "Vision position compared with the cube's true position in Unity.", size=13)
    add_bullet(c, "", "Pass: error of at most 20 mm at every point.", size=13)
    add_notes(s, "0:45. Three steps, then the test. The test needs no arm. Camera position, tilt and field of view were read from the Unity scene.")

    # ---------------------------------------------------------------- 05 result vision
    s = prs.slides.add_slide(blank)
    add_header(s, "Result 3: Vision Position (R7)", "We Found a Gap in Vision, Then Fixed It", 7)
    c = create_card(s, Inches(0.8), Inches(1.6), Inches(4.2), Inches(3.55), "Found",
                    "Live run with the full system", sub_color=COLOR_WARNING)
    add_bullet(c, "Two sources:", "vision and Unity both send the object's position.", size=12)
    add_bullet(c, "Result:", "17 of 19 picks used Unity's exact position, 2 used vision.", size=12, color=COLOR_WARNING)
    add_bullet(c, "Why vision was off:", "wrong centre, one scale for both axes, wrong height (about 25 mm off).", size=12)
    add_bullet(c, "Fix:", "camera ray to the belt plane; publish only when the cube is still.", size=12, color=COLOR_SUCCESS)
    add_image(s, "r7_result.png", Inches(5.15), Inches(1.6), height=Inches(3.55))
    tile = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.3), Inches(1.6), Inches(3.23), Inches(3.55))
    tile.adjustments[0] = 0.04
    set_shape_flat(tile, COLOR_CARD_BG, COLOR_BORDER)
    add_text(s, Inches(9.55), Inches(1.85), Inches(2.8), Inches(0.8), "2.6 mm", size=40, bold=True, color=COLOR_SUCCESS)
    add_text(s, Inches(9.55), Inches(2.75), Inches(2.8), Inches(0.6), "worst error of 10 test points", size=14, bold=True, color=COLOR_PRIMARY)
    add_text(s, Inches(9.55), Inches(3.5), Inches(2.8), Inches(0.5), "Mean 1.8 mm", size=15, color=base.COLOR_TEXT_MAIN)
    add_text(s, Inches(9.55), Inches(4.0), Inches(2.8), Inches(0.5), "Limit 20 mm", size=15, color=base.COLOR_TEXT_MAIN)
    c = create_card(s, Inches(0.8), Inches(5.3), Inches(11.73), Inches(1.6), "Limits of this test")
    add_bullet(c, "Honest scope:", "one still cube, vision only, simulated camera, no arm. With the arm, 6 vision-only picks gave 0 wrong picks (small sample). Continuous picking on a moving belt is not covered yet.",
               size=13, space_after=0)
    add_notes(s, "1:30. The Week 07 slide called R6 and R7 verified; this finding corrects that. The Week 07 97.1% success figure may also reflect ground-truth positions; we are confirming with the teammate who ran it. Plot: dashed circles are the 20 mm limit, crosses are vision, numbers are the 3D error in mm.")

    # ---------------------------------------------------------------- 07 status + next
    s = prs.slides.add_slide(blank)
    add_header(s, "Status and Next Steps", "Where We Stand for Milestone 2 (Week 10)", 8)
    add_table(s, Inches(0.8), Inches(1.6), Inches(7.2),
              ["Item", "Status"],
              [["R7 object position", "Measured, still cube only"],
               ["R8 obstacle avoidance", "Partial: planner not yet in the task logic"],
               ["R6 colour detection", "Not measured yet"],
               ["Week 07 numbers", "Need confirmation (may use Unity position)"]],
              [3.0, 4.2], row_h=0.55)
    c = create_card(s, Inches(8.2), Inches(1.6), Inches(4.33), Inches(2.75), "Next week (proposed)")
    add_bullet(c, "1.", "Put the chosen planner into the robot's task logic, with a no-path hold.", size=13)
    add_bullet(c, "2.", "Measure colour detection (R6) on a labelled image set.", size=13)
    add_bullet(c, "3.", "Clean up the success metrics; record a backup demo video.", size=13)
    c = create_card(s, Inches(0.8), Inches(4.55), Inches(11.73), Inches(2.35), "Questions for you",
                    "Where we would like feedback")
    add_bullet(c, "Planner priority:", "BiTRRT and PRM* give short paths, RRTConnect fails least. Which matters more for the cell?", size=13)
    add_bullet(c, "Milestone 2 perception:", "pick with vision, or use Unity's position and state perception as a limitation?", size=13)
    add_bullet(c, "Benchmark:", "are our own test scenes enough, or should we follow a named benchmark?", size=13, space_after=0)
    add_notes(s, "1:30 plus discussion. Then questions and live demo if time allows.")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    prs.save(output_path)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    build(os.path.join(here, "UC8_Week08_Presentation_v5.pptx"))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UC8 Week 12 review deck v3 (11 slides, full Week 12 content, shown after the demo clip).
Same palette and font as the Week 11 deck. Needs only python-pptx.
Run:  python3 create_week12_presentation_v3.py
"""

import os

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

TOTAL = 11


def rgb(h):
    return RGBColor.from_string(h)


C_PRIMARY = rgb("0F2B48")
C_ACCENT = rgb("0284C7")
C_TEXT = rgb("1E293B")
C_MUTED = rgb("64748B")
C_GRAY = rgb("94A3B8")
C_BORDER = rgb("E2E8F0")
C_ROW = rgb("F1F5F9")
C_WARN = rgb("D97706")
C_OK = rgb("059669")
C_DARK = rgb("0F172A")
C_SLATE = rgb("1E293B")
C_SLATE_LINE = rgb("334155")
C_WHITE = rgb("FFFFFF")


# ------------------------------------------------------------------ helpers
def flat(shape, fill, line=None, line_w=1.0):
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False


def text(slide, x, y, w, h, s, size=14, bold=False, color=C_TEXT, italic=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = s
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def header(slide, label, title, n):
    text(slide, Inches(0.8), Inches(0.38), Inches(10), Inches(0.32), label.upper(), size=11, bold=True,
         color=C_ACCENT)
    text(slide, Inches(0.8), Inches(0.7), Inches(10.8), Inches(0.65), title, size=22, bold=True, color=C_PRIMARY)
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.38), Inches(11.73), Inches(0.025))
    flat(rule, C_BORDER)
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.7), Inches(0.48), Inches(0.83),
                                   Inches(0.35))
    flat(badge, C_WHITE, C_BORDER)
    tf = badge.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"{n:02d}/{TOTAL}"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = C_MUTED


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def card(slide, x, y, w, h, title, sub=None, sub_color=C_MUTED):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shp.adjustments[0] = 0.04
    flat(shp, C_WHITE, C_BORDER)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.2)
    tf.margin_bottom = Inches(0.15)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.space_after = Pt(3)
    r = p.add_run()
    r.text = title
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = C_PRIMARY
    if sub:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.LEFT
        p2.space_after = Pt(6)
        r2 = p2.add_run()
        r2.text = sub
        r2.font.size = Pt(11)
        r2.font.italic = True
        r2.font.color.rgb = sub_color
    return tf


def bullet(tf, lead, body, size=13, color=C_TEXT, after=8):
    size = size + 1.5
    p = tf.add_paragraph()
    p.alignment = PP_ALIGN.LEFT
    p.space_after = Pt(after)
    if lead:
        r = p.add_run()
        r.text = lead + " "
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = C_PRIMARY
    r = p.add_run()
    r.text = body
    r.font.size = Pt(size)
    r.font.color.rgb = color


def banner(slide, s, top, height):
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(top), Inches(11.73),
                               Inches(height))
    b.adjustments[0] = 0.08
    flat(b, C_PRIMARY)
    text(slide, Inches(1.1), Inches(top), Inches(11.1), Inches(height), s, size=13, bold=True, color=C_WHITE,
         anchor=MSO_ANCHOR.MIDDLE)


def table(slide, x, y, w, heads, rows, col_w, row_h=0.5, size=13, bold_first=True, bold_last=False, left_cols=(0,)):
    shape = slide.shapes.add_table(len(rows) + 1, len(heads), x, y, w, Inches(row_h * (len(rows) + 1)))
    t = shape.table
    for i, cw in enumerate(col_w):
        t.columns[i].width = Inches(cw)
    for r in range(len(rows) + 1):
        t.rows[r].height = Inches(row_h)
    for c, h in enumerate(heads):
        cell = t.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_PRIMARY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = h
        run.font.size = Pt(size)
        run.font.bold = True
        run.font.color.rgb = C_WHITE
    for r, row in enumerate(rows, start=1):
        last = bold_last and r == len(rows)
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_ROW if r % 2 == 1 else C_WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.1)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c in left_cols else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = val
            run.font.size = Pt(size)
            run.font.bold = (c == 0 and bold_first) or last
            run.font.color.rgb = C_PRIMARY if (c == 0 or last) else C_TEXT
    return shape


def arrow(slide, x, y):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, y, Inches(0.31), Inches(0.4))
    flat(a, C_ACCENT)


def tile(slide, x, y, w, h, big, label, body, col):
    t = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    t.adjustments[0] = 0.04
    flat(t, C_WHITE, C_BORDER)
    text(slide, x + Inches(0.25), y + Inches(0.2), w - Inches(0.5), Inches(0.8), big, size=38, bold=True, color=col)
    text(slide, x + Inches(0.25), y + Inches(1.0), w - Inches(0.5), Inches(0.6), label, size=14, bold=True,
         color=C_PRIMARY)
    text(slide, x + Inches(0.25), y + Inches(1.7), w - Inches(0.5), h - Inches(1.8), body, size=14, color=C_TEXT)


# ------------------------------------------------------------------ deck
def build(out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    W = Inches

    def new(label=None, title=None, n=0, note=""):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        if label:
            header(s, label, title, n)
        notes(s, note)
        return s

    def cards(s, items, top, height):
        for i, (title, lines) in enumerate(items):
            tf = card(s, W(0.8 + i * 3.98), W(top), W(3.77), W(height), title)
            for line in lines:
                bullet(tf, "", line, size=13)

    # 01 cover
    s = new(note="0:30. What we built, what it showed, what is still open.")
    flat(s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W(13.333), W(7.5)), C_DARK)
    flat(s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W(13.333), W(0.12)), C_ACCENT)
    text(s, W(1), W(1.3), W(11.3), W(0.4), "VIETNAMESE-GERMAN UNIVERSITY — ROBOTIC PROJECT COURSE 2026",
         size=13, bold=True, color=C_ACCENT)
    text(s, W(1), W(1.85), W(11.3), W(0.8), "Robotic Arm Conveyor Pick-and-Place", size=38, bold=True, color=C_WHITE)
    text(s, W(1), W(2.75), W(11.3), W(0.6), "Week 12 Review: Picking on a Moving Belt", size=22, bold=True,
         color=C_ACCENT)
    text(s, W(1), W(3.55), W(11.3), W(0.4), "Session 12 — running-belt picking and lecturer feedback", size=14,
         color=C_GRAY)

    # 02 what we did
    s = new("What we did", "Week 12 at a Glance", 2, "1:00. Three items. Then results, then how.")
    for i, (big, label, body, col) in enumerate([
            ("Moving belt", "The belt no longer has to stop", "The arm predicts when the item arrives and picks it on the move.", C_ACCENT),
            ("Same path", "Repeatable motion", "The first full path to each bin is saved and replayed. The return reverses it.", C_OK),
            ("Visible", "Obstacle avoidance on screen", "Red shows the direct path that would hit. Green shows the path the arm takes.", C_WARN)]):
        t = W(0.8 + i * 3.98)
        flat(s.shapes.add_shape(MSO_SHAPE.RECTANGLE, t, W(1.9), W(3.77), W(0.08)), col)
        text(s, t, W(2.3), W(3.77), W(0.7), big, size=30, bold=True, color=col)
        text(s, t, W(3.2), W(3.6), W(0.5), label, size=15, bold=True, color=C_PRIMARY)
        text(s, t, W(3.85), W(3.5), W(1.5), body, size=15)
    banner(s, "For the customer: higher line continuity, predictable arm motion, and a safety path you can see.", 5.8, 0.8)

    # 03 results
    s = new("Results", "7 of 7 Picks on the Running Belt", 3,
            "1:15. Target was 5 in a row. One session, one speed. Cycle times are from a separate path-replay run.")
    table(s, W(0.8), W(1.75), W(11.73), ["Checkpoint (0.1 m/s, 22 s item spacing)", "Result"], [
        ["Consecutive picks (target: 5)", "7 of 7"],
        ["Grasp error along the belt (proposed limit 30 mm)", "at most 6 mm"],
        ["Estimated belt speed (true: 0.100 m/s)", "0.098 to 0.101 m/s"],
        ["Holds or aborted moves", "0"]], [7.8, 3.93], row_h=0.55, size=15)
    table(s, W(0.8), W(4.75), W(11.73), ["Also measured", "Result"], [
        ["Colours picked", "3 Red, 3 Blue, 1 Yellow"], ["Vertical grasp error", "0"],
        ["Cycle time", "16.09 to 23.50 s"]], [7.8, 3.93], row_h=0.42, size=13)
    text(s, W(0.8), W(6.55), W(11.7), W(0.4), "Success is judged by the gripper signal; landing in the bin is not checked.",
         size=13, color=C_MUTED, italic=True)

    s = new('Results', 'Consistent Paths and Live Checks', 4)
    table(s, W(0.8), W(1.75), W(11.73), ['Check', 'Result'], [['Path replay, default mode', '22 cycles: 19 replays and 22 returns succeeded, no holds or aborts'], ['Path replay, running belt, 22 s spacing', '12 cycles, no holds or aborts, grasp error -10 to +2 mm'], ['Blue cycle time', '22.02 s first, 20.66 to 20.90 s replayed'], ['Yellow cycle time', '16.62 s first, 16.14 to 16.30 s replayed']], [4.3, 7.43], row_h=0.6, size=14, left_cols=tuple(range(2)))
    text(s, W(0.8), W(6.5), W(11.7), W(0.6), 'The running belt has not been run with the all-obstacle markers or the Unity lines.', size=14, color=C_MUTED)
    s = new('Results', 'Checks Along the Way', 5)
    table(s, W(0.8), W(1.75), W(11.73), ['Step', 'Evidence', 'Verdict'], [['Item spacing control', 'Set to 18 s: items appeared 18.1 to 18.3 s apart', 'Pass'], ['Grasp error logging', 'Stop-and-pick: 65 mm vertical, 0 along the belt', 'Pass'], ['Belt switch and new topics', 'Speed from time stamps 0.299 and 0.301 m/s (belt 0.3)', 'Pass'], ['Old mode still works', '24 new trial rows, no holds or aborts', 'Pass'], ['Speed estimator', '11 new unit tests passed', 'Pass'], ['Running-belt mode', '8 cycles in a row at 0.1 m/s', 'Pass'], ['Default mode afterwards', '5 cycles completed, no holds or aborts', 'Pass']], [3.3, 7.0, 1.43], row_h=0.55, size=14, left_cols=tuple(range(3)))
    # 04 how: moving belt
    s = new("How we did it", "Predict, Wait, Then Descend", 6,
            "1:15. Only the arrival time is predicted; the pick point is fixed. The grasp in Unity is a 9 cm sphere check.")
    cards(s, [("1. Track", ["Unity sends time-stamped item positions.", "We estimate belt speed from them."]),
              ("2. Predict", ["The arm waits over a fixed pick line.", "We compute when the item will reach it."]),
              ("3. Pick", ["The descent is timed to meet the item.", "Stop-and-pick is still the default mode."])], 1.8, 2.8)
    arrow(s, W(4.52), W(3.0))
    arrow(s, W(8.5), W(3.0))
    banner(s, "Limit: the arm needs widely spaced items (24 s now recommended). Faster belt speeds are not tested yet.", 5.3, 0.85)

    s = new('How we did it', 'What We Built and Tuned', 7)
    table(s, W(0.8), W(1.75), W(11.73), ['Change', 'Detail'], [['Unity belt switch', 'Stop-and-pick stays default; running mode is opt-in'], ['New topics', 'Time-stamped target position, target type, belt speed'], ['Estimator', 'Line fit over recent positions; resets when the next item takes over'], ['Timed descent', 'First runs were 54 to 60 mm late; now starts 0.6 s earlier'], ['Trigger gate', 'Skip an item less than 1.5 s from the pick line'], ['Item spacing', '18 s was too short; 22 s at checkpoint; 24 s recommended now'], ['Timing tolerance', "About ±0.62 s at 0.1 m/s (our plan's ±0.9 s was wrong)"]], [3.0, 8.73], row_h=0.58, size=14, left_cols=tuple(range(2)))
    # 05 feedback
    s = new("Lecturer feedback", "Three Points from Week 11", 8,
            "1:15. Be direct: point 1 is partly done, and the saved path is consistent but not optimal.")
    table(s, W(0.8), W(1.8), W(11.73), ["Feedback", "What we did", "Status"], [
        ["Unity and RViz scenes must match", "Removed leftover camera; belt height, rails and bins aligned", "Partly"],
        ["Show how obstacles are avoided", "Red and green paths with hit markers", "Done"],
        ["Consistent, optimal path", "Save and replay the path per bin", "Consistent, not optimal"]],
        [3.5, 5.73, 2.5], row_h=0.8, size=14, left_cols=(0, 1))
    text(s, W(0.8), W(5.4), W(11.7), W(0.9),
         "Still different: gripper, spare cubes and waypoint spheres are in Unity only; some RViz shapes are simplified.",
         size=15, color=C_MUTED)

    s = new('How we did it', 'Scene and Path Changes', 9)
    table(s, W(0.8), W(1.75), W(11.73), ['Change', 'Detail'], [['Camera removed', 'Leftover camera object and vision launch taken out'], ['Scene matched to Unity', 'Belt top 0.149 m (was 0.10), rails, sensor post, motor, open bins'], ['Why paths varied', '69 logged paths: 61 full, 1 at 93%, 7 fell back to a random planner'], ['Return path', 'Plays the outbound path backwards'], ['Path to each bin', 'First full path is saved and replayed; cleared on restart'], ['Red and green paths', 'Red is never executed; markers show every obstacle it would hit']], [3.3, 8.43], row_h=0.58, size=14, left_cols=tuple(range(2)))
    text(s, W(0.8), W(6.5), W(11.7), W(0.6), 'Week 8 benchmark and M2 results used the old geometry (belt 5 cm lower, solid bins).', size=14, color=C_MUTED)
    s = new('Preparing Week 13', 'Measurements for the Obstacle Work', 10)
    table(s, W(0.8), W(1.75), W(11.73), ['Measured', 'Result', 'What it means'], [['Collision check time', 'median 0.16 ms, max 10.67 ms', '5 swept boxes, 500 calls'], ['Cancel to stop (ROS)', '85 to 98 ms', 'Unity arm delay not measured'], ['Grasp radius', '9 cm sphere', 'Grasp check is generous'], ['Gripper size', '11.2 cm open width', 'Planned box is too small or barely enough'], ['Contact detection', 'No contact callbacks', 'Colliders would miss finger hits'], ['Unity vs ROS clock', 'Jumped about 4.4 s', 'No fixed offset; cause unknown']], [3.3, 3.9, 4.53], row_h=0.6, size=14, left_cols=tuple(range(3)))
    # 12 next
    s = new("What is next", "Limits, Open Items and Week 13", 11)
    cards(s, [("Current limits", ["One belt speed and one session for the checkpoint.", "Landing in the bin is not checked.",
                                  "Path is consistent, not proven optimal.", "Replayed paths are not collision-checked."]),
              ("Not done yet", ["Moving obstacle items and their data stream.", "Obstacle handling on the ROS side.",
                                "Speed limits against the real UR10e.", "Owners for Weeks 13 to 15."]),
              ("Week 13 (proposed)", ["Obstacle items and scene sync.", "Gripper box and swept boxes.",
                                      "Watchdog, reactions, contact logger.", "Check saved paths before replay.",
                                      "Set pass thresholds."])], 1.8, 4.6)
    prs.save(out)
    print("saved", out)


if __name__ == "__main__":
    build(os.path.join(os.path.dirname(os.path.abspath(__file__)), "UC8_Week12_Presentation_v3.pptx"))

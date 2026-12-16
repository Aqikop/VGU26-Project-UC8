#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UC8 Milestone 2 review deck (9 slides, about 10 minutes).
Order follows the lecturer's request: customer view first, then the technical part.
Same look as UC8_Week08_Presentation_v5.pptx (palette and layout read from that file).
Self-contained: needs only python-pptx.
Run:  python3 create_m2_presentation.py
"""

import os

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

TOTAL = 9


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
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ---------------------------------------------------------- 01 cover
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    flat(bg, C_DARK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.12))
    flat(bar, C_ACCENT)
    text(s, Inches(1.0), Inches(1.3), Inches(11.3), Inches(0.4),
         "VIETNAMESE-GERMAN UNIVERSITY — ROBOTIC PROJECT COURSE 2026", size=13, bold=True, color=C_ACCENT)
    text(s, Inches(1.0), Inches(1.85), Inches(11.3), Inches(0.8), "Robotic Arm Conveyor Pick-and-Place",
         size=38, bold=True, color=C_WHITE)
    text(s, Inches(1.0), Inches(2.75), Inches(11.3), Inches(0.9),
         "Milestone 2 Review: Sorting Around Blocked Paths", size=22, bold=True, color=C_ACCENT)
    text(s, Inches(1.0), Inches(3.55), Inches(11.3), Inches(0.4),
         "Session 10 — requirement R8: static obstacle avoidance with a no-path report", size=14, color=C_GRAY)
    cd = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.5), Inches(11.333), Inches(1.9))
    cd.adjustments[0] = 0.06
    flat(cd, C_SLATE, C_SLATE_LINE)
    rows = [("Built:", "a planner chain (RRTConnect, then BiTRRT) and a reported hold, inside the robot's task logic."),
            ("Shown:", "68 sorting cycles, 7 of them rescued by the chain, and a hold forced with a test block."),
            ("Open:", "success is command-based; BiTRRT never ran live; object position comes from Unity.")]
    for i, (k, v) in enumerate(rows):
        y = Inches(4.75 + i * 0.52)
        text(s, Inches(1.4), y, Inches(1.2), Inches(0.4), k, size=15, bold=True, color=C_ACCENT)
        text(s, Inches(2.6), y, Inches(9.5), Inches(0.45), v, size=15, color=C_WHITE)
    notes(s, "0:30. Built, shown, open. Say the open items now, not later.")

    # ---------------------------------------------------------- 02 customer view
    s = prs.slides.add_slide(blank)
    header(s, "The customer view", "A Sorter That Does Not Crash When a Path Is Blocked", 2)
    c = card(s, Inches(0.8), Inches(1.6), Inches(5.7), Inches(2.3), "The problem today")
    bullet(c, "Labour:", "sorting by hand is slow and error-prone.")
    bullet(c, "Blocked paths:", "when something gets in the robot's way, lines usually fall back to an emergency stop and everything waits.")
    c = card(s, Inches(6.83), Inches(1.6), Inches(5.7), Inches(2.3), "Our answer: Smart Robotic Sorter (SRS-10e)")
    bullet(c, "Sorts:", "a UR10e arm picks Red, Yellow and Blue items and drops them in the right bins.")
    bullet(c, "Adapts:", "if the direct path is blocked, it plans another route by itself.")
    bullet(c, "Stays safe:", "if no route exists, it stops, says why, and waits for the operator.", after=0)
    text(s, Inches(0.8), Inches(4.15), Inches(11.7), Inches(0.35), "What the operator sees", size=13, bold=True,
         color=C_PRIMARY)
    steps = [("1. Normal", "The arm sorts item after item."),
             ("2. Path blocked", "The direct path fails. The planner tries another route."),
             ("3. No route", "The arm stops in place and reports the reason."),
             ("4. Operator resets", "One reset command. The arm retries the same step and carries on.")]
    cw, gap = 2.67, 0.35
    for k, (t_, b_) in enumerate(steps):
        x = Inches(0.8 + k * (cw + gap))
        c = card(s, x, Inches(4.55), Inches(cw), Inches(2.0), t_)
        bullet(c, "", b_, after=0)
        if k < 3:
            arrow(s, x + Inches(cw + 0.02), Inches(5.35))
    text(s, Inches(0.8), Inches(6.7), Inches(11.7), Inches(0.35),
         "M2 covers static obstacles. Moving people or vehicles are Milestone 3.", size=12, italic=True, color=C_MUTED)
    notes(s, "1:00. Customer first, as asked. Keep it to the story: blocked path, other route, safe stop, reset. "
             "Do not claim the line keeps sorting during a stop: the conveyor keeps running and items pile up (see limits).")

    # ---------------------------------------------------------- 03 at a glance
    s = prs.slides.add_slide(blank)
    header(s, "What we delivered", "Milestone 2 at a Glance", 3)
    text(s, Inches(0.8), Inches(1.55), Inches(11.7), Inches(0.5),
         "Lecturer feedback after Week 9: drop vision, keep the planner work, combine algorithms by stage.",
         size=14, color=C_MUTED)
    tw = 3.77
    tile(s, Inches(0.8), Inches(2.2), Inches(tw), Inches(3.5), "68", "sorting cycles, test block off",
         "22 Red, 23 Yellow, 23 Blue. Every cycle set its success flag. No holds.", C_ACCENT)
    tile(s, Inches(4.78), Inches(2.2), Inches(tw), Inches(3.5), "7 of 68", "cycles rescued by the chain",
         "The straight path failed on one leg, the chain found a route, and the cycle finished.", C_OK)
    tile(s, Inches(8.76), Inches(2.2), Inches(tw), Inches(3.5), "1 hold", "shown with a test block",
         "A box on the Red bin goal. The arm stopped, reported it, and resumed after reset.", C_WARN)
    banner(s, "Read with care: success means the gripper command was sent, not that the cube was checked in the bin. "
              "Object position and colour come from Unity.", top=5.95, height=0.95)
    notes(s, "1:00. Three numbers. Be explicit that success is command-based and that perception is from Unity.")

    # ---------------------------------------------------------- 04 how it works
    s = prs.slides.add_slide(blank)
    header(s, "How we did it", "Straight Path First, Planner Chain Second, Hold Last", 4)
    steps = [("1. Straight path", "Cartesian path for short moves and transits. Accepted if it reaches at least 85% of the way."),
             ("2. Planner chain", "If it falls short: RRTConnect, then BiTRRT. 5 s each, one attempt, no replanning."),
             ("3. Hold", "If the chain fails: stop, log the reason, wait for /uc8/reset_hold, retry the same step.")]
    for k, (t_, b_) in enumerate(steps):
        x = Inches(0.8 + k * 4.07)
        c = card(s, x, Inches(1.6), Inches(3.6), Inches(2.1), t_)
        bullet(c, "", b_, after=0)
        if k < 2:
            arrow(s, x + Inches(3.68), Inches(2.35))
    text(s, Inches(0.8), Inches(3.9), Inches(11.7), Inches(0.35),
         "How the chain reads each result (checked with MoveIt's validity service, not the raw error code)",
         size=13, bold=True, color=C_PRIMARY)
    table(s, Inches(0.8), Inches(4.3), Inches(11.73), ["Outcome", "Meaning", "Chain does"],
          [["success", "Path is valid", "Execute it"],
           ["start_invalid / goal_invalid", "Start or goal is in collision", "Stop at once, hold (no planner can fix it)"],
           ["invalid_motion_plan", "Path failed MoveIt's own check", "Try the next planner"],
           ["no_path_timeout", "No path within 5 s", "Try the next planner, then hold"]],
          [3.3, 3.8, 4.63], row_h=0.5, size=13, left_cols=(0, 1, 2))
    notes(s, "1:30. We kept the working Cartesian transit and call the chain only when it fails. "
             "Raw error codes differ per planner (Week 8: RRTConnect says timed out on an invalid goal, BiTRRT says goal invalid), "
             "so the label comes from the validity service.")

    # ---------------------------------------------------------- 05 planner test
    s = prs.slides.add_slide(blank)
    header(s, "Why these planners", "Straight Paths Fail at Walls; Planners Succeed", 5)
    cd_ = CategoryChartData()
    cd_.categories = ["Straight-line", "RRTConnect", "BiTRRT", "PRM*", "RRT*"]
    cd_.add_series("Current layout", (61.1, 100.0, 100.0, 100.0, 80.0))
    cd_.add_series("Wall, gap 0.44 m", (0.0, 99.8, 98.1, 98.3, 16.7))
    cd_.add_series("Wall, gap 0.35 m", (0.0, 97.1, 92.2, 97.8, 17.2))
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.6), Inches(7.3), Inches(5.3), cd_)
    ch = gf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = "Share of runs that reach the goal (%)"
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.color.rgb = C_PRIMARY
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(10)
    ch.value_axis.maximum_scale = 115
    ch.value_axis.minimum_scale = 0
    ch.value_axis.tick_labels.font.size = Pt(10)
    ch.value_axis.major_gridlines.format.line.color.rgb = C_BORDER
    ch.value_axis.format.line.fill.background()
    ch.category_axis.tick_labels.font.size = Pt(11)
    plot = ch.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = "0.0"
    dl.number_format_is_linked = False
    dl.font.size = Pt(9)
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    for ser, col in zip(plot.series, (C_GRAY, C_ACCENT, C_PRIMARY)):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
    c = card(s, Inches(8.3), Inches(1.6), Inches(4.23), Inches(5.3), "What it means")
    bullet(c, "Why a chain:", "the straight path reaches the goal in 61% of runs in today's layout and in none behind a wall.", size=13)
    bullet(c, "Three planners work:", "RRTConnect, BiTRRT and PRM* reach the goal in 92 to 99.8% of runs.", size=13)
    bullet(c, "RRT* does not:", "80% in today's layout, about 17% behind walls (10 runs per query).", size=13)
    bullet(c, "Shorter paths:", "RRTConnect paths are about twice as long as BiTRRT and PRM* paths.", size=13)
    bullet(c, "Scene note:", "custom stress scenes, not a standard benchmark and not the live demo layout.", size=13, color=C_WARN)
    bullet(c, "Caution:", "differences of a few percent are not a ranking.", size=13, color=C_WARN, after=0)
    notes(s, "1:00. All five methods are shown. Next slide explains the chain and why RRT* and PRM* are not in it. This is the Week 8 benchmark, 8,712 runs, 18 seeded queries, planning only. Path length median 8.6 vs 3.8 vs 3.5 rad on the wide-gap wall. "
             "The live demo keeps the real shield wings, which the arm can fly over; the walls are stress tests.")

    # ---------------------------------------------------------- 06 why this chain
    s = prs.slides.add_slide(blank)
    header(s, "Why this chain", "Chain Order, and Why RRT* and PRM* Are Not in It", 6)
    c = card(s, Inches(0.8), Inches(1.6), Inches(5.7), Inches(3.4), "Chain order: RRTConnect, then BiTRRT",
             "Offline check on the Week 8 data (assumes the planners fail independently)")
    bullet(c, "Same reliability:", "chain success is identical in both orders (S1 100%, S2 100%, S3 99.5%).", size=13)
    bullet(c, "BiTRRT first would be better:", "shorter expected time (0.036 s against 0.050 s in S2) and about 30% shorter paths (6.32 against 9.34 rad).", size=13)
    bullet(c, "Why we kept RRTConnect first:", "it is the order we verified live. BiTRRT first is a candidate for later.", size=13, after=0)
    c = card(s, Inches(6.83), Inches(1.6), Inches(5.7), Inches(3.4), "Lecturer question: why not RRT*?",
             "Fails at a 5 s budget on the walls; cause not determined", sub_color=C_WARN)
    bullet(c, "Fails:", "16.7% (gap 0.44 m) and 17.2% (gap 0.35 m) success.", size=13)
    bullet(c, "Not comparable:", "its wall successes come from the six Blue queries only.", size=13)
    bullet(c, "Anytime planner:", "it used the full 5 s on every success, so its time says nothing about speed.", size=13)
    bullet(c, "Fewer runs:", "10 per query against 50 for RRTConnect and BiTRRT.", size=13, after=0)
    c = card(s, Inches(0.8), Inches(5.25), Inches(11.73), Inches(1.5), "PRM* left out of the live chain")
    bullet(c, "Reason:", "it used about 5 s on every success, which would add 5 s to every cycle. It stays in the comparison table only. The 30 s test for RRT* was not run.", size=13, after=0)
    notes(s, "1:00. Answers feedback F2 directly. Say 'cause not determined' plainly. Do not rank planners on small percentage differences: the 18 queries are the unit of replication.")

    # ---------------------------------------------------------- 07 live evidence
    s = prs.slides.add_slide(blank)
    header(s, "Live evidence", "What We Measured and What We Showed", 7)
    text(s, Inches(0.8), Inches(1.55), Inches(6.2), Inches(0.35), "Sorting trials, test block off", size=13, bold=True,
         color=C_PRIMARY)
    table(s, Inches(0.8), Inches(1.95), Inches(6.2), ["Colour", "Cycles", "Success flag set", "Chain used", "Hold"],
          [["Blue", "23", "23", "2", "0"], ["Red", "22", "22", "2", "0"], ["Yellow", "23", "23", "3", "0"],
           ["Total", "68", "68", "7", "0"]],
          [1.4, 1.0, 1.7, 1.2, 0.9], row_h=0.5, size=13, bold_last=True)
    text(s, Inches(0.8), Inches(4.6), Inches(6.2), Inches(1.2),
         "Success flag = set right after the gripper command; the cube landing was not checked. "
         "Chain used = the straight path fell below 85% on a leg in that cycle.",
         size=12, italic=True, color=C_MUTED)
    c = card(s, Inches(7.3), Inches(1.6), Inches(5.23), Inches(4.2), "Hold demonstration",
             "Test block over the Red bin goal")
    bullet(c, "Blocked:", "goal_invalid after one attempt, no BiTRRT fallback, HOLD.", size=13)
    bullet(c, "Reset, block still on:", "held again (twice).", size=13)
    bullet(c, "Block removed, reset:", "same leg retried, chain success, cycle completed.", size=13)
    bullet(c, "Reset while idle:", "answers \"not holding\".", size=13, after=0)
    c = card(s, Inches(0.8), Inches(5.95), Inches(11.73), Inches(1.0), "Chain rate")
    bullet(c, "", "Used in 7 of 68 cycles, each time with success. Earlier runs failed on about 25% of legs; cause unknown, so we claim no rate.", size=12, after=0)
    notes(s, "1:30. Live demo or backup video goes here: one cycle per colour, then the blocked run with RViz visible, because the block exists only in MoveIt, not in Unity.")

    # ---------------------------------------------------------- 08 limitations
    s = prs.slides.add_slide(blank)
    header(s, "Honest scope", "What These Results Do Not Show", 8)
    c = card(s, Inches(0.8), Inches(1.6), Inches(3.8), Inches(4.7), "About the numbers")
    bullet(c, "Command-based:", "success is a flag set after the gripper command.", size=12.5)
    bullet(c, "Release height:", "after a chain leg the cube is released about 0.10 m above the usual drop height.", size=12.5)
    bullet(c, "Week 7 figure:", "97.1% (635 of 654) is also command-based and may reflect Unity positions.", size=12.5)
    bullet(c, "Chain rate:", "unexplained gap between earlier runs and the counted run.", size=12.5, after=0)
    c = card(s, Inches(4.75), Inches(1.6), Inches(3.8), Inches(4.7), "About the demo")
    bullet(c, "One hold case:", "shown only on the Red bin. The detour mode was not built.", size=12.5)
    bullet(c, "MoveIt only:", "the test block is not in Unity, so RViz must be visible.", size=12.5)
    bullet(c, "BiTRRT never ran live.", "The invalid_motion_plan and no_path_timeout outcomes are covered by unit tests only.", size=12.5)
    bullet(c, "During a hold:", "the conveyor keeps running and items pile up.", size=12.5, after=0)
    c = card(s, Inches(8.7), Inches(1.6), Inches(3.83), Inches(4.7), "About scope")
    bullet(c, "Perception:", "position and colour come from Unity (feedback F1). Your acceptance for M2 is unconfirmed.", size=12.5)
    bullet(c, "Benchmark:", "custom, artificial walls; the real shield wings can be flown over.", size=12.5)
    bullet(c, "Open cause:", "why some planned paths fail MoveIt's own check (INVALID_MOTION_PLAN) is not determined.", size=12.5, color=C_WARN, after=0)
    notes(s, "1:00. Read these as a list of things we know we have not shown. Do not skip this slide.")

    # ---------------------------------------------------------- 09 status and next
    s = prs.slides.add_slide(blank)
    header(s, "Status and next steps", "Where We Stand After M2, and Where We Go for M3", 9)
    table(s, Inches(0.8), Inches(1.6), Inches(7.2), ["Item", "Status"],
          [["R8 static avoidance", "Chain and hold live; hold shown with a test block"],
           ["R5 sorting, 3 colours", "68 cycles; success is command-based"],
           ["R6 / R7 perception", "From Unity; stated limitation, not measured"],
           ["M3 moving obstacle", "Not started"]],
          [2.6, 4.6], row_h=0.8, size=14, left_cols=(0, 1))
    c = card(s, Inches(8.2), Inches(1.6), Inches(4.33), Inches(4.0), "Next (Milestone 3)")
    bullet(c, "1.", "Moving obstacle and a collision watchdog with stop-and-replan.", size=13)
    bullet(c, "2.", "Check that the cube lands in the bin.", size=13)
    bullet(c, "3.", "Decide what the belt does during a hold.", size=13, after=0)
    banner(s, "First M3 decision still open: where and how fast the moving obstacle moves.", top=5.85, height=0.95)
    notes(s, "1:00. The M3 obstacle motion (Q9) is still undecided; mention it as the first M3 decision.")

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)
    print("Saved:", out)


if __name__ == "__main__":
    build(os.path.join(os.path.dirname(os.path.abspath(__file__)), "UC8_M2_Presentation_v3.pptx"))

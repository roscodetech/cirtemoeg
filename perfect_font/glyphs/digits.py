"""Digits 0-9 (lining figures: full cap height)."""

from __future__ import annotations

import math

from perfect_font.glyphs.base import ROUND, GlyphDef
from perfect_font.glyphs.joins import slant_width, tangent_angle, zed
from perfect_font.glyphs.parts import arc, arc_pt, carc, hbar, ring, vstem
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_polygon, draw_stadium_ring


def zero(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = cap * 0.30
    straight = (cap - 2 * r) / 2
    draw_stadium_ring(pen, r, cap / 2, r, straight, m.stroke)


def one(pen, m: Metrics) -> None:
    cap, hs, s = m.cap_height, m.half_stroke, m.stroke
    xc = cap * 0.34
    vstem(pen, m, xc, 0, cap)                                   # main stem, flat top at cap
    # flag: a parallelogram attached along the stem's LEFT EDGE (so the stem's flat top
    # stays clean -- no top-left corner poking above the flag) and slanting down to the tip.
    tipx = xc - hs - cap * 0.20
    draw_polygon(pen, [
        (xc - hs, cap),          # stem top-left corner (flag springs from here)
        (tipx, cap - s * 0.7),   # flag tip (upper)
        (tipx, cap - s * 1.7),   # flag tip (lower)
        (xc - hs, cap - s),      # back on the stem's left face
    ])
    hbar(pen, m, xc - cap * 0.20, xc + cap * 0.20, hs)          # base serif foot


def two(pen, m: Metrics) -> None:
    cap, s = m.cap_height, m.stroke
    w = cap * 0.60                       # same width as 0
    r_out = w / 2
    r_in = r_out - s
    cx, cy = r_out, cap - r_out
    # The spine leaves the bowl on a true tangent (no shoulder kink) and its inner edge
    # runs to the bottom-left corner of the base bar.
    a_end = tangent_angle((cx, cy), r_in, (0, 0))
    inner, outer = arc_pt(cx, cy, r_in, a_end), arc_pt(cx, cy, r_out, a_end)
    h = slant_width(s, *inner)
    arc(pen, m, cx, cy, r_out, 180, a_end)
    draw_polygon(pen, [inner, outer, (h, 0), (0, 0)])
    draw_polygon(pen, [(0, 0), (w, 0), (w, s), (inner[0] * s / inner[1], s)])


def three(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    r = (cap - m.stroke) / 4  # centreline radius so OUTER edges sit on [0, cap] (no overshoot)
    cx = r + hs
    carc(pen, m, cx, cap - hs - r, r, 150, -90)  # upper bowl -> waist
    carc(pen, m, cx, hs + r, r, 90, -150)        # waist -> lower bowl
    hbar(pen, m, cx - hs, cx, cap / 2)           # square-cut waist


def four(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    s = m.stroke
    w = cap * 0.62
    xv = w - cap * 0.20            # vertical-stem centre
    bar_y = cap * 0.30            # crossbar centre
    bar_top = bar_y + hs
    # Diagonal as ONE polygon with horizontal top/bottom edges. Its top-right corner sits on
    # the stem's top-RIGHT corner, so the diagonal OVERLAPS the whole stem top -> a solid,
    # gap-free peak (no white slit running up to the cap line). The foot lands on the crossbar
    # top, and the crossbar starts flush under the diagonal's outer foot -> a clean, spike-free
    # lower-left corner. Horizontal width keeps perpendicular thickness == stroke.
    TRx = xv + hs                 # diagonal top-right == stem top-right
    foot_rx = cap * 0.18          # diagonal foot (inner/right edge) on the crossbar
    dx, dy = foot_rx - TRx, bar_top - cap
    L = math.hypot(dx, dy)
    hw = s * L / abs(dy)
    bl_x = foot_rx - hw           # diagonal outer foot == crossbar left edge
    draw_polygon(pen, [
        (TRx, cap),               # right edge, top (on the stem's right edge)
        (foot_rx, bar_top),       # right edge, bottom (on the crossbar top)
        (bl_x, bar_top),          # left edge, bottom
        (TRx - hw, cap),          # left edge, top
    ])
    vstem(pen, m, xv, 0, cap)                          # full vertical stem (orthogonal)
    hbar(pen, m, bl_x, w, bar_y)                       # crossbar, flush under the diagonal foot


def five(pen, m: Metrics) -> None:
    cap, hs, s = m.cap_height, m.half_stroke, m.stroke
    r = cap * 0.32                       # same bowl as 6 and 9
    a0 = 135
    # The bowl's inner edge starts exactly at the stem's bottom-right corner.
    dx, dy = arc_pt(0, 0, r - s, a0)
    cx = s - dx
    vstem(pen, m, hs, r + dy, cap)
    hbar(pen, m, 0, cap * 0.55, cap - hs)
    arc(pen, m, cx, r, r, a0, -145)


def six(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = cap * 0.32                       # bowl and top hook are the same circle
    ring(pen, m, r, r, r)
    vstem(pen, m, m.half_stroke, r, cap - r)
    arc(pen, m, r, cap - r, r, 180, 35)


def seven(pen, m: Metrics) -> None:
    cap = m.cap_height
    zed(pen, m, cap * 0.60, cap, foot_x=cap * 0.10, base=False)


def eight(pen, m: Metrics) -> None:
    cap = m.cap_height
    r_top, r_bot = cap * 0.235, cap * 0.30
    cx = r_bot
    # rings sit on the metric lines (top edge at cap, bottom edge at baseline) and overlap
    # at the waist (top ring bottom = cap-2*r_top, below bottom ring top = 2*r_bot).
    ring(pen, m, cx, cap - r_top, r_top)   # upper ring: top edge on the cap line
    ring(pen, m, cx, r_bot, r_bot)         # lower ring: bottom edge on the baseline


def nine(pen, m: Metrics) -> None:
    # exact 180-degree rotation of six
    cap = m.cap_height
    r = cap * 0.32
    ring(pen, m, r, cap - r, r)
    vstem(pen, m, 2 * r - m.half_stroke, r, cap - r)
    arc(pen, m, r, r, r, 0, -145)


DIGITS: list[GlyphDef] = [
    GlyphDef("zero", 0x30, zero, ROUND),
    GlyphDef("one", 0x31, one, ROUND),
    GlyphDef("two", 0x32, two, ROUND),
    GlyphDef("three", 0x33, three, ROUND),
    GlyphDef("four", 0x34, four, ROUND),
    GlyphDef("five", 0x35, five, ROUND),
    GlyphDef("six", 0x36, six, ROUND),
    GlyphDef("seven", 0x37, seven, ROUND),
    GlyphDef("eight", 0x38, eight, ROUND),
    GlyphDef("nine", 0x39, nine, ROUND),
]

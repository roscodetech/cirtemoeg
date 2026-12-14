"""Digits 0-9 (lining figures: full cap height)."""

from __future__ import annotations

import math

from perfect_font.glyphs.base import GlyphDef
from perfect_font.glyphs.joins import corner_diag, slant_width, tangent_angle, zed
from perfect_font.glyphs.parts import HOOK, arc, arc_pt, hbar, open_bowl_flat, ring, tip, vstem
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_polygon, draw_stadium_ring

# Every figure is drawn in, and spaced by, one box this many units wide.
WIDTH = 6


def _box(m: Metrics) -> tuple[float, float]:
    return 0, WIDTH * m.unit


def zero(pen, m: Metrics) -> None:
    cap, r = m.cap_height, WIDTH * m.unit / 2
    draw_stadium_ring(pen, r, cap / 2, r, cap / 2 - r, m.stroke)


def one(pen, m: Metrics) -> None:
    cap, hs, s, u = m.cap_height, m.half_stroke, m.stroke, m.unit
    xc = WIDTH * u / 2
    vstem(pen, m, xc, 0, cap)
    hbar(pen, m, u, 5 * u, hs)
    # flag: springs from the stem's top-left corner and slants down to the base's left edge
    left = xc - hs
    draw_polygon(pen, [(left, cap), (u, cap - 0.6 * u), (u, cap - 0.6 * u - s), (left, cap - s)])


def two(pen, m: Metrics) -> None:
    cap, s = m.cap_height, m.stroke
    w = WIDTH * m.unit                       # same width as 0
    r_out = w / 2
    r_in = r_out - s
    cx, cy = r_out, cap - r_out
    # The spine leaves the bowl on a true tangent (no shoulder kink) and its inner edge
    # runs to the bottom-left corner of the base bar.
    a_end = tangent_angle((cx, cy), r_in, (0, 0))
    inner, outer = arc_pt(cx, cy, r_in, a_end), arc_pt(cx, cy, r_out, a_end)
    h = slant_width(s, *inner)
    tip(pen, m, cx, cy, r_out, up=False, left=True)
    arc(pen, m, cx, cy, r_out, 90, a_end)
    draw_polygon(pen, [inner, outer, (h, 0), (0, 0)])
    draw_polygon(pen, [(0, 0), (w, 0), (w, s), (inner[0] * s / inner[1], s)])


def three(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = (cap + m.stroke) / 4                     # same bowls as B
    cx = WIDTH * m.unit - r
    turn = cx - open_bowl_flat(m, r)
    for y in (cap - m.half_stroke, m.half_stroke):
        if turn < cx:
            hbar(pen, m, turn, cx, y)
    tip(pen, m, turn, cap - r, r, up=False, left=True)
    arc(pen, m, cx, cap - r, r, 90, -90)
    arc(pen, m, cx, r, r, 90, -90)
    tip(pen, m, turn, r, r, up=True, left=True)
    hbar(pen, m, cx - m.half_stroke, cx, cap / 2)  # square-cut waist


def four(pen, m: Metrics) -> None:
    cap, hs, u = m.cap_height, m.half_stroke, m.unit
    w = WIDTH * u
    xv, bar_y = w - 1.5 * u, 2.5 * u
    corner_diag(pen, m, (xv + hs, cap), (0, bar_y + hs))  # stem's top corner to bar's end
    vstem(pen, m, xv, 0, cap)
    hbar(pen, m, 0, w, bar_y)


def five(pen, m: Metrics) -> None:
    cap, hs, s = m.cap_height, m.half_stroke, m.stroke
    w = WIDTH * m.unit
    # The slanted tip ends directly below the stem's left edge, so the figure is exactly
    # WIDTH wide; the bowl's inner edge starts at the stem's bottom-right corner.
    r = w / (1 + math.cos(math.radians(HOOK)))
    start = math.acos((w - r - s) / (r - s))
    vstem(pen, m, hs, r + (r - s) * math.sin(start), cap)
    hbar(pen, m, 0, w - m.unit / 2, cap - hs)
    arc(pen, m, w - r, r, r, 180 - math.degrees(start), -90)
    tip(pen, m, w - r, r, r, up=True, left=True)


def six(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = WIDTH * m.unit / 2                       # bowl and top hook are the same circle
    ring(pen, m, r, r, r)
    vstem(pen, m, m.half_stroke, r, cap - r)
    arc(pen, m, r, cap - r, r, 180, 90)
    tip(pen, m, r, cap - r, r, up=False)


def seven(pen, m: Metrics) -> None:
    zed(pen, m, WIDTH * m.unit, m.cap_height, foot_x=m.unit, base=False)


def eight(pen, m: Metrics) -> None:
    cap = m.cap_height
    r_bot = WIDTH * m.unit / 2
    r_top = (cap + m.stroke) / 2 - r_bot         # the rings share exactly one stroke
    ring(pen, m, r_bot, cap - r_top, r_top)
    ring(pen, m, r_bot, r_bot, r_bot)


def nine(pen, m: Metrics) -> None:
    # exact 180-degree rotation of six
    cap = m.cap_height
    r = WIDTH * m.unit / 2
    ring(pen, m, r, cap - r, r)
    vstem(pen, m, 2 * r - m.half_stroke, r, cap - r)
    arc(pen, m, r, r, r, 0, -90)
    tip(pen, m, r, r, r, up=True, left=True)


DIGITS: list[GlyphDef] = [
    GlyphDef("zero", 0x30, zero, box=_box),
    GlyphDef("one", 0x31, one, box=_box),
    GlyphDef("two", 0x32, two, box=_box),
    GlyphDef("three", 0x33, three, box=_box),
    GlyphDef("four", 0x34, four, box=_box),
    GlyphDef("five", 0x35, five, box=_box),
    GlyphDef("six", 0x36, six, box=_box),
    GlyphDef("seven", 0x37, seven, box=_box),
    GlyphDef("eight", 0x38, eight, box=_box),
    GlyphDef("nine", 0x39, nine, box=_box),
]

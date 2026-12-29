"""Reusable geometric sub-shapes shared across many glyphs.

Arc endpoints are computed with ``arc_pt`` so they land exactly on the stroke they meet.
A ``joint`` disc is only safe where it stays hidden inside both strokes (an arc running
tangentially into a stem); at any corner it shows as a nub. Use ``joins.py`` there.
"""

from __future__ import annotations

import math

from perfect_font.metrics import Metrics
from perfect_font.pens import draw_diag, draw_disc, draw_ring, draw_ring_arc, draw_stroke


# Every open curve is cut at one angle, from the 3-4-5 triangle (sin = 3/5).
HOOK = math.degrees(math.asin(0.6))

# The upright cut crosses a stroke this far out along the radius of its inner edge.
UPRIGHT_REACH = 2 / 3


def diag(pen, m: Metrics, p0, p1) -> None:
    """A diagonal of constant *visual* (perpendicular) weight, ends cut flush on the
    horizontal lines through p0/p1 so terminals never spike past a metric line.

    Horizontal thickness = stroke / sin(theta) so the perpendicular thickness stays == stroke.
    """
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    sin_t = abs(dy) / length  # angle from horizontal
    h_weight = m.stroke / sin_t
    draw_diag(pen, p0, p1, h_weight)


def vstem(pen, m: Metrics, x_center: float, y0: float, y1: float) -> None:
    draw_stroke(pen, (x_center, y0), (x_center, y1), m.stroke)


def hbar(pen, m: Metrics, x0: float, x1: float, y: float) -> None:
    draw_stroke(pen, (x0, y), (x1, y), m.stroke)


def ring(pen, m: Metrics, cx: float, cy: float, r: float) -> None:
    draw_ring(pen, cx, cy, r, m.stroke)


def joint(pen, m: Metrics, x: float, y: float) -> None:
    """A round join filler: a disc of radius half-stroke at a centerline meeting point."""
    draw_disc(pen, x, y, m.half_stroke)


def arc_pt(cx: float, cy: float, r: float, a_deg: float) -> tuple[float, float]:
    """Point on a circle of radius ``r`` at angle ``a_deg`` (degrees)."""
    a = math.radians(a_deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def carc(
    pen,
    m: Metrics,
    cx: float,
    cy: float,
    radius: float,
    a0: float,
    a1: float,
    *,
    cap0: bool = False,
    cap1: bool = False,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Stroke a *centerline* arc of given radius and the metric stroke width.

    ``radius`` is the centerline radius (not the outer edge). Optionally drop join
    discs at the start (cap0) / end (cap1). Returns the two centerline endpoints so
    callers can chain connecting strokes exactly.
    """
    outer = radius + m.half_stroke
    draw_ring_arc(pen, cx, cy, outer, m.stroke, a0, a1)
    p0 = arc_pt(cx, cy, radius, a0)
    p1 = arc_pt(cx, cy, radius, a1)
    if cap0:
        joint(pen, m, *p0)
    if cap1:
        joint(pen, m, *p1)
    return p0, p1


def tip_angles(m: Metrics, r: float) -> tuple[float, float]:
    """Where the font's cut meets the outer and the inner edge of a circle (degrees from
    horizontal)."""
    if m.ending == "upright":
        x = (r - m.stroke) * UPRIGHT_REACH
        return math.degrees(math.acos(x / r)), math.degrees(math.acos(UPRIGHT_REACH))
    return HOOK, HOOK


def e_bar_y(m: Metrics, r: float) -> float:
    """Centre of e's bar when its lower curve ends on a circle of radius ``r``: halfway between
    the inner corner of the cut and the top of the inside, so both openings are equally high."""
    corner = r - (r - m.stroke) * math.sin(math.radians(tip_angles(m, r)[1]))
    return (corner + m.x_height - m.stroke) / 2


def tip(pen, m: Metrics, cx: float, cy: float, r: float, *, up: bool, left: bool = False) -> None:
    """The last stretch of every open curve in the font, from a circle's lowest point (``up``)
    or highest point round towards one side, ending in the font's cut."""
    outer, inner = tip_angles(m, r)

    def place(angle: float) -> float:
        angle = 180 - angle if left else angle
        return 360 - angle if up else angle

    draw_ring_arc(pen, cx, cy, r, m.stroke, 270 if up else 90, place(outer), place(inner))


def finish(pen, m: Metrics, cx: float, radius: float, edge: float, height: float, *,
           up: bool, left: bool = False) -> None:
    """The one ending every open curve shares.

    Takes over where a circle of ``radius`` around ``cx`` touches ``edge`` (its lowest point,
    or its highest when ``up`` is False) and simply stays on that circle, so c is an o with a
    piece missing. With the flat ending it runs straight, then curls on the small circle of
    an s of ``height``, inside the same box.
    """
    r, side = ess_radius(m, height) if m.ending == "flat" else radius, -1 if left else 1
    turn, inward = cx + side * (radius - r), 1 if up else -1
    if turn != cx:
        hbar(pen, m, min(cx, turn), max(cx, turn), edge + inward * m.half_stroke)
    tip(pen, m, turn, edge + inward * r, r, up=up, left=left)


def stem_with_tail(pen, m: Metrics, stem_x: float, radius: float, top: float) -> None:
    """A descender stem whose foot is the bottom of e mirrored. Shared by g and j, so their
    tails are identical; the curl rests on the descender line.
    """
    ctr_y = m.descender + radius + m.half_stroke
    vstem(pen, m, stem_x, ctr_y, top)
    carc(pen, m, stem_x - radius, ctr_y, radius, 0, -90, cap0=True)
    finish(pen, m, stem_x - radius, radius + m.half_stroke, m.descender, m.x_height,
           up=True, left=True)


def half_right(pen, m: Metrics, cx: float, cy: float, r: float) -> None:
    """Right-bulging semicircle (vertical flat side at x=cx): bowls of B, D, P, R."""
    draw_ring_arc(pen, cx, cy, r, m.stroke, 90, -90)


def half_bottom(pen, m: Metrics, cx: float, cy: float, r: float) -> None:
    """Bottom-bulging semicircle: foot arch of u, U."""
    draw_ring_arc(pen, cx, cy, r, m.stroke, 180, 360)


def half_top(pen, m: Metrics, cx: float, cy: float, r: float) -> None:
    """Top-bulging semicircle: shoulder arch of n, h, m."""
    draw_ring_arc(pen, cx, cy, r, m.stroke, 0, 180)


def arc(pen, m: Metrics, cx: float, cy: float, r: float, a0: float, a1: float) -> None:
    draw_ring_arc(pen, cx, cy, r, m.stroke, a0, a1)


def band_radius(m: Metrics, top: float, bottom: float) -> tuple[float, float]:
    """Outer radius and centre-y for a circle filling the band [bottom, top]."""
    t = m.round_top(top)
    b = m.round_bottom(bottom)
    return (t - b) / 2, (t + b) / 2


def ess_radius(m: Metrics, height: float) -> float:
    """Outer radius of an S's bowls: two of them share exactly one stroke at the waist."""
    return (height + m.stroke) / 4


def stacked_width(m: Metrics, height: float) -> float:
    """Width of every letter made of two stacked circles (s S B P R): one circle, plus half
    a unit of flat because such small circles look too narrow beside a full-height one."""
    return 2 * ess_radius(m, height) + m.unit / 2


def open_bowl_flat(m: Metrics, r: float) -> float:
    """Straight run at the turn of 3 and ? that brings them from 4.95 to exactly 5 units wide."""
    return max(0.0, 5 * m.unit - r * (1 + math.cos(math.radians(HOOK))))


def ess(pen, m: Metrics, width: float, height: float) -> None:
    """S of two equal bowls; straight runs between the quarter-circles take up any width
    beyond the natural one. Exactly symmetric under a 180-degree turn."""
    hs = m.half_stroke
    r = ess_radius(m, height)
    left, right = r, width - r
    top, bottom = height - r, r
    tip(pen, m, right, top, r, up=False)
    arc(pen, m, left, top, r, 90, 270)
    arc(pen, m, right, bottom, r, -90, 90)
    tip(pen, m, left, bottom, r, up=True, left=True)
    if right > left:
        for y in (height - hs, height / 2, hs):
            hbar(pen, m, left, right, y)


def waist_bowl(pen, m: Metrics, width: float, *, top: bool) -> float:
    """Upper or lower bowl of B/P/R on a stem at x=0. Returns where its curve begins."""
    cap, hs = m.cap_height, m.half_stroke
    r = (cap + m.stroke) / 4  # two of these share exactly one stroke at the waist
    x = width - r
    half_right(pen, m, x, cap - r if top else r, r)
    hbar(pen, m, 0, x, cap / 2)
    hbar(pen, m, 0, x, cap - hs if top else hs)
    return x

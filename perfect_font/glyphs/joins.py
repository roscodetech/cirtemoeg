"""Exact joins between diagonals, stems, bars and arcs.

Every helper lands stroke edges on shared corner points or true tangents, so the merged
outline has one crisp corner (or none) where strokes meet: no filler discs, no nubs.
"""

from __future__ import annotations

import math

from perfect_font.geometry import Point, x_on_line
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_polygon


def slant_width(stroke: float, dx: float, dy: float) -> float:
    """Horizontal width of a slanted edge pair whose perpendicular width is ``stroke``."""
    return stroke * math.hypot(dx, dy) / abs(dy)


def corner_slant_width(stroke: float, width: float, dy: float) -> float:
    """Horizontal width ``h`` of a diagonal that touches opposite corners of a box.

    The edge runs ``width - h`` across, so h = stroke * hypot(width - h, dy) / dy;
    this is the positive root of that quadratic.
    """
    a = dy * dy - stroke * stroke
    b = 2 * stroke * stroke * width
    c = -stroke * stroke * (width * width + dy * dy)
    return (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)


def corner_diag(pen, m: Metrics, start: Point, end: Point) -> float:
    """Diagonal whose OUTER corners sit exactly on ``start`` and ``end``; ends cut flat.

    Returns its horizontal width.
    """
    (x0, y0), (x1, y1) = start, end
    h = corner_slant_width(m.stroke, abs(x1 - x0), abs(y1 - y0))
    step = math.copysign(h, x1 - x0)
    draw_polygon(pen, [start, (x0 + step, y0), end, (x1 - step, y1)])
    return h


def zed(pen, m: Metrics, width: float, height: float, *, foot_x: float = 0.0,
        base: bool = True) -> None:
    """Top bar + corner-to-corner diagonal (+ base bar): z, Z and, without a base, 7.

    The bars are cut along the diagonal's outer edges, so the corners stay single points.
    """
    s = m.stroke
    h = corner_diag(pen, m, (width, height), (foot_x, 0.0))
    under = x_on_line((width, height), (foot_x + h, 0.0), height - s)
    draw_polygon(pen, [(0, height), (width, height), (under, height - s), (0, height - s)])
    if base:
        over = x_on_line((foot_x, 0.0), (width - h, height), s)
        draw_polygon(pen, [(foot_x, 0), (width, 0), (width, s), (over, s)])


def arm(pen, m: Metrics, crotch: Point, tip: Point, anchor_x: float) -> None:
    """Arm of K/k: outer edge runs crotch -> tip, tip cut flat, root buried at anchor_x.

    Two arms sharing a ``crotch`` meet in one exact point.
    """
    (cx, cy), (tx, ty) = crotch, tip
    h = slant_width(m.stroke, tx - cx, ty - cy)
    root_y = cy + (anchor_x - (cx - h)) * (ty - cy) / (tx - cx)
    draw_polygon(pen, [crotch, tip, (tx - h, ty), (anchor_x, root_y), (anchor_x, cy)])


def tangent_angle(center: Point, r: float, p: Point) -> float:
    """Angle (degrees) where a clockwise path leaves the circle in a straight line to ``p``."""
    dx, dy = p[0] - center[0], p[1] - center[1]
    dist = math.hypot(dx, dy)
    if dist <= r:
        raise ValueError("tangent_angle: point lies inside the circle")
    return math.degrees(math.atan2(dy, dx) + math.acos(r / dist))


def crossed_belt_angle(c_top: Point, r_top: float, c_bot: Point, r_bot: float) -> tuple[float, float]:
    """(axis angle, half-wrap) in degrees for a figure-eight belt around two circles.

    The belt touches the top circle at axis +/- wrap and the bottom one at
    axis + 180 +/- wrap, so straights and arcs join tangentially.
    """
    dx, dy = c_top[0] - c_bot[0], c_top[1] - c_bot[1]
    dist = math.hypot(dx, dy)
    if dist <= r_top + r_bot:
        raise ValueError("crossed_belt_angle: circles overlap")
    return math.degrees(math.atan2(dy, dx)), math.degrees(math.acos(-(r_top + r_bot) / dist))

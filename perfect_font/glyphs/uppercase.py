"""Uppercase A-Z, from circles, arcs and constant-width strokes (baseline 0 to cap)."""

from __future__ import annotations

import math

from perfect_font import geometry as g
from perfect_font.glyphs.base import MONO_WIDTH, GlyphDef
from perfect_font.glyphs.joins import arm, corner_diag, slant_width, zed
from perfect_font.glyphs.parts import (
    arc,
    arc_pt,
    band_radius,
    ess,
    finish,
    half_bottom,
    half_right,
    hbar,
    ring,
    stacked_width,
    vstem,
    waist_bowl,
)
from perfect_font.glyphs.strokes import double_vee, draw_chevron
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_polygon, draw_stadium_ring, draw_stroke


def A(pen, m: Metrics) -> None:
    cap = m.cap_height
    w = 7 * m.unit
    apex = (w / 2, m.pointed_top(cap))
    draw_chevron(pen, m, (0.0, 0.0), (w, 0.0), apex)
    # crossbar spans only the inner gap between the legs; ends tucked inside the leg
    # outer edges so no bar corner pokes past the diagonal silhouette.
    bar_y = 2.5 * m.unit
    lx_in = g.x_on_line((0.0, 0.0), apex, bar_y + m.half_stroke)
    rx_in = g.x_on_line((w, 0.0), apex, bar_y + m.half_stroke)
    hbar(pen, m, lx_in, rx_in, bar_y)


def B(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.cap_height)
    width = stacked_width(m, m.cap_height)
    waist_bowl(pen, m, width, top=True)
    waist_bowl(pen, m, width, top=False)


def C(pen, m: Metrics) -> None:
    cap, r = m.cap_height, m.cap_height / 2
    arc(pen, m, r, r, r, 90, 270)
    finish(pen, m, r, r, cap, cap, up=False)
    finish(pen, m, r, r, 0, cap, up=True)


def D(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    x = 2 * m.unit                                     # O's right half, set 2 units in
    vstem(pen, m, hs, 0, cap)
    hbar(pen, m, 0, x, cap - hs)
    hbar(pen, m, 0, x, hs)
    half_right(pen, m, x, cap / 2, cap / 2)


def E(pen, m: Metrics) -> None:
    F(pen, m)
    hbar(pen, m, 0, 6 * m.unit, m.half_stroke)


def F(pen, m: Metrics) -> None:
    cap, hs, u = m.cap_height, m.half_stroke, m.unit
    vstem(pen, m, hs, 0, cap)
    hbar(pen, m, 0, 6 * u, cap - hs)
    hbar(pen, m, 0, 5 * u, cap / 2)


def G(pen, m: Metrics) -> None:
    r = m.cap_height / 2
    # C's circle carried round to 3 o'clock, where its flat end is the bar's top edge.
    arc(pen, m, r, r, r, 90, 360)
    finish(pen, m, r, r, m.cap_height, m.cap_height, up=False)
    hbar(pen, m, r, 2 * r - m.half_stroke, r - m.half_stroke)


def H(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    w = 7 * m.unit
    vstem(pen, m, hs, 0, cap)
    vstem(pen, m, w - hs, 0, cap)
    hbar(pen, m, hs, w - hs, cap / 2)


def I(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.cap_height)


def J(pen, m: Metrics) -> None:
    # the same hook as g and j, standing on the baseline
    r, hs = m.x_height / 2, m.half_stroke
    vstem(pen, m, 2 * r - hs, r, m.cap_height)
    arc(pen, m, r, r, r, 270, 360)
    finish(pen, m, r, r, 0, m.x_height, up=True, left=True)


def K(pen, m: Metrics) -> None:
    cap, w = m.cap_height, 7 * m.unit
    vstem(pen, m, m.half_stroke, 0, cap)
    crotch = (m.stroke * 1.45, cap / 2)
    arm(pen, m, crotch, (w, cap), m.half_stroke)
    arm(pen, m, crotch, (w, 0), m.half_stroke)


def L(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    vstem(pen, m, hs, 0, cap)
    hbar(pen, m, 0, 6 * m.unit, hs)


def M(pen, m: Metrics, units: float = 9) -> None:
    cap, hs = m.cap_height, m.half_stroke
    w = units * m.unit
    vstem(pen, m, hs, 0, cap)
    vstem(pen, m, w - hs, 0, cap)
    # inner vee as a sharp chevron from the two stem tops down to a baseline-near vertex
    draw_chevron(pen, m, (hs, cap), (w - hs, cap), (w / 2, cap / 4))


def N(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    w = 7 * m.unit
    vstem(pen, m, hs, 0, cap)
    vstem(pen, m, w - hs, 0, cap)
    corner_diag(pen, m, (0, cap), (w, 0))


def O(pen, m: Metrics) -> None:
    r, cy = band_radius(m, m.cap_height, 0)
    ring(pen, m, r, cy, r)


def P(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.cap_height)
    waist_bowl(pen, m, stacked_width(m, m.cap_height), top=True)


def _tail(pen, m: Metrics, r: float) -> None:
    """Q's 45-degree spoke, square-cut, whose lowest corner sits on the baseline."""
    r_out = r * math.sqrt(2) - m.half_stroke
    draw_stroke(pen, arc_pt(r, r, r * 0.46, -45), arc_pt(r, r, r_out, -45), m.stroke)


def Q(pen, m: Metrics) -> None:
    r = m.cap_height / 2
    ring(pen, m, r, r, r)
    _tail(pen, m, r)


def R(pen, m: Metrics) -> None:
    P(pen, m)
    # leg springs from inside the waist bar, where its flat top never shows
    w, mid = stacked_width(m, m.cap_height), m.cap_height / 2
    start = w - (m.cap_height + m.stroke) / 4
    h = slant_width(m.stroke, w - start, mid)
    draw_polygon(pen, [(start - h, mid), (start, mid), (w, 0), (w - h, 0)])


def S(pen, m: Metrics) -> None:
    ess(pen, m, stacked_width(m, m.cap_height), m.cap_height)


def T(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    w = 7 * m.unit
    hbar(pen, m, 0, w, cap - hs)
    vstem(pen, m, w / 2, 0, cap - hs)


def U(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    w = 7 * m.unit
    r = w / 2
    vstem(pen, m, hs, r, cap)
    vstem(pen, m, w - hs, r, cap)
    half_bottom(pen, m, w / 2, r, r)


def V(pen, m: Metrics) -> None:
    cap = m.cap_height
    w = 7 * m.unit
    draw_chevron(pen, m, (0.0, cap), (w, cap), (w / 2, m.pointed_bottom(0)))


def W(pen, m: Metrics) -> None:
    double_vee(pen, m, 12 * m.unit, m.cap_height)


def X(pen, m: Metrics) -> None:
    cap, w = m.cap_height, 7 * m.unit
    corner_diag(pen, m, (0, 0), (w, cap))
    corner_diag(pen, m, (0, cap), (w, 0))


def Y(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    w = 7 * m.unit
    xc, mid = w / 2, cap * 0.5
    vstem(pen, m, xc, 0, mid)
    # each arm's outer edge lands on the stem's top corner; inner edges meet on the axis
    h = slant_width(m.stroke, xc - hs, cap - mid)
    notch = mid + (h - hs) * (cap - mid) / (xc - hs)
    for side in (-1, 1):
        draw_polygon(pen, [
            (xc + side * xc, cap), (xc + side * hs, mid), (xc, mid),
            (xc, notch), (xc + side * (xc - h), cap),
        ])


def Z(pen, m: Metrics) -> None:
    zed(pen, m, 7 * m.unit, m.cap_height)


def _mono_I(pen, m: Metrics) -> None:
    cap, w = m.cap_height, 6 * m.unit
    vstem(pen, m, w / 2, 0, cap)
    for y in (m.half_stroke, cap - m.half_stroke):
        hbar(pen, m, 0, w, y)


def mono_O(pen, m: Metrics) -> None:
    r = MONO_WIDTH * m.unit / 2
    draw_stadium_ring(pen, r, m.cap_height / 2, r, m.cap_height / 2 - r, m.stroke)


def _mono_C_top(pen, m: Metrics) -> None:
    r, cap = MONO_WIDTH * m.unit / 2, m.cap_height
    finish(pen, m, r, r, cap, cap, up=False)
    arc(pen, m, r, cap - r, r, 90, 180)
    vstem(pen, m, m.half_stroke, r, cap - r)


def _mono_C(pen, m: Metrics) -> None:
    r = MONO_WIDTH * m.unit / 2
    _mono_C_top(pen, m)
    arc(pen, m, r, r, r, 180, 270)
    finish(pen, m, r, r, 0, m.cap_height, up=True)


def _mono_G(pen, m: Metrics) -> None:
    r, hs, mid = MONO_WIDTH * m.unit / 2, m.half_stroke, m.cap_height / 2
    _mono_C_top(pen, m)
    arc(pen, m, r, r, r, 180, 360)
    vstem(pen, m, 2 * r - hs, r, mid)
    hbar(pen, m, r, 2 * r, mid - hs)


def _mono_Q(pen, m: Metrics) -> None:
    mono_O(pen, m)
    _tail(pen, m, MONO_WIDTH * m.unit / 2)


def _mono_W(pen, m: Metrics) -> None:
    double_vee(pen, m, MONO_WIDTH * m.unit, m.cap_height)


UPPERCASE: list[GlyphDef] = [
    GlyphDef("A", 0x41, A),
    GlyphDef("B", 0x42, B),
    GlyphDef("C", 0x43, C, mono_recipe=_mono_C),
    GlyphDef("D", 0x44, D),
    GlyphDef("E", 0x45, E),
    GlyphDef("F", 0x46, F),
    GlyphDef("G", 0x47, G, mono_recipe=_mono_G),
    GlyphDef("H", 0x48, H),
    GlyphDef("I", 0x49, I, mono_recipe=_mono_I),
    GlyphDef("J", 0x4A, J),
    GlyphDef("K", 0x4B, K),
    GlyphDef("L", 0x4C, L),
    GlyphDef("M", 0x4D, M, mono_recipe=lambda p, m: M(p, m, MONO_WIDTH)),
    GlyphDef("N", 0x4E, N),
    GlyphDef("O", 0x4F, O, mono_recipe=mono_O),
    GlyphDef("P", 0x50, P),
    GlyphDef("Q", 0x51, Q, mono_recipe=_mono_Q),
    GlyphDef("R", 0x52, R),
    GlyphDef("S", 0x53, S),
    GlyphDef("T", 0x54, T),
    GlyphDef("U", 0x55, U),
    GlyphDef("V", 0x56, V),
    GlyphDef("W", 0x57, W, mono_recipe=_mono_W),
    GlyphDef("X", 0x58, X),
    GlyphDef("Y", 0x59, Y),
    GlyphDef("Z", 0x5A, Z),
]

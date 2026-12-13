"""Lowercase a-z. Single-story geometric a and g (Futura-style) for purity."""

from __future__ import annotations

import math

from perfect_font.glyphs.base import DIAGONAL, FLAT, MONO_WIDTH, NARROW, ROUND, GlyphDef
from perfect_font.glyphs.joins import arm, corner_diag, zed
from perfect_font.glyphs.parts import (
    OPEN,
    arc,
    band_radius,
    ess,
    half_bottom,
    half_top,
    hbar,
    ring,
    stem_with_tail,
    vstem,
)

from perfect_font.glyphs.strokes import double_vee, draw_chevron
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_disc, draw_polygon

def _crossbar(pen, m: Metrics) -> None:
    """Shared by f and t: 3 units wide, centred on a stem that starts at 1 unit."""
    xc = m.unit + m.half_stroke
    hbar(pen, m, xc - 1.5 * m.unit, xc + 1.5 * m.unit, m.x_height - m.half_stroke)


def _tittle(pen, m: Metrics, cx: float) -> None:
    """Dot of i and j: rises to the same height as t."""
    draw_disc(pen, cx, m.x_height + 2 * m.unit - m.half_stroke, m.half_stroke)


def _bowl(pen, m: Metrics):
    r, cy = band_radius(m, m.x_height, 0)
    ring(pen, m, r, cy, r)
    return r, cy


def a(pen, m: Metrics) -> None:
    r, cy = _bowl(pen, m)
    vstem(pen, m, 2 * r - m.half_stroke, 0, m.x_height)


def b(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.ascender)
    _bowl(pen, m)


def c(pen, m: Metrics) -> None:
    r = m.x_height / 2
    arc(pen, m, r, r, r, OPEN, 360 - OPEN)


def d(pen, m: Metrics) -> None:
    r, cy = _bowl(pen, m)
    vstem(pen, m, 2 * r - m.half_stroke, 0, m.ascender)


def e(pen, m: Metrics) -> None:
    r, hs = m.x_height / 2, m.half_stroke
    # The bowl starts where the crossbar's lower edge meets the circle, so bar and bowl
    # share that corner; it opens at the lower right exactly like c.
    a_start = -math.degrees(math.asin(hs / r))
    arc(pen, m, r, r, r, a_start, 360 - OPEN)
    hbar(pen, m, hs, r + math.sqrt(r * r - hs * hs), r)


def f(pen, m: Metrics) -> None:
    u, r = m.unit, m.x_height / 2
    vstem(pen, m, u + m.half_stroke, 0, m.ascender - r)
    arc(pen, m, u + r, m.ascender - r, r, 180, OPEN)      # same shoulder as r
    _crossbar(pen, m)


def g(pen, m: Metrics) -> None:
    _bowl(pen, m)
    stem_with_tail(pen, m, m.x_height - m.half_stroke, m.x_height / 2 - m.half_stroke, m.x_height)


def _arch_glyph(pen, m: Metrics, left_top: float) -> None:
    """Top half of o on two stems (n, h). The left stem runs the full height, so it shows
    the same small step beside the curve as a, b, d, g, p and q."""
    x, hs = m.x_height, m.half_stroke
    vstem(pen, m, hs, 0, left_top)
    half_top(pen, m, x / 2, x / 2, x / 2)
    vstem(pen, m, x - hs, 0, x / 2)


def h(pen, m: Metrics) -> None:
    _arch_glyph(pen, m, m.ascender)


def i(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.x_height)
    _tittle(pen, m, m.half_stroke)


def j(pen, m: Metrics) -> None:
    stem_x = m.x_height - m.half_stroke
    stem_with_tail(pen, m, stem_x, m.x_height / 2 - m.half_stroke, m.x_height)  # = g's tail
    _tittle(pen, m, stem_x)


def k(pen, m: Metrics) -> None:
    x = m.x_height
    vstem(pen, m, m.half_stroke, 0, m.ascender)
    crotch = (m.stroke * 1.45, x / 2)  # same construction as K
    arm(pen, m, crotch, (x, x), m.half_stroke)
    arm(pen, m, crotch, (x, 0), m.half_stroke)


def _m(pen, mm: Metrics, width: float) -> None:
    """Two arches sharing the middle stem; the left stem runs full height like n's."""
    x, hs = mm.x_height, mm.half_stroke
    step = (width - mm.stroke) / 2
    r = (step + mm.stroke) / 2
    vstem(pen, mm, hs, 0, x)
    for side in (0, 1):
        half_top(pen, mm, r + side * step, x - r, r)
        vstem(pen, mm, hs + (side + 1) * step, 0, x - r)


def m(pen, mm: Metrics) -> None:
    _m(pen, mm, 2 * mm.x_height - mm.stroke)


def n(pen, m: Metrics) -> None:
    _arch_glyph(pen, m, m.x_height)


def o(pen, m: Metrics) -> None:
    _bowl(pen, m)


def p(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, m.descender, m.x_height)
    _bowl(pen, m)


def q(pen, m: Metrics) -> None:
    r, cy = _bowl(pen, m)
    vstem(pen, m, 2 * r - m.half_stroke, m.descender, m.x_height)


def r(pen, m: Metrics) -> None:
    r = m.x_height / 2
    vstem(pen, m, m.half_stroke, 0, m.x_height)
    arc(pen, m, r, r, r, 180, OPEN)  # n's arch, cut short: exactly 4 units wide


def s(pen, m: Metrics) -> None:
    ess(pen, m, 4 * m.unit, m.x_height)


def t(pen, m: Metrics) -> None:
    # f upside down, on a stem 2 units taller than x-height
    u, r = m.unit, m.x_height / 2
    vstem(pen, m, u + m.half_stroke, r, m.x_height + 2 * u)
    arc(pen, m, u + r, r, r, 180, 360 - OPEN)
    _crossbar(pen, m)


def u(pen, m: Metrics) -> None:
    # n turned upside down, so the full-height stem is on the right
    x, hs = m.x_height, m.half_stroke
    vstem(pen, m, hs, x / 2, x)
    half_bottom(pen, m, x / 2, x / 2, x / 2)
    vstem(pen, m, x - hs, 0, x)


def v(pen, m: Metrics) -> None:
    x = m.x_height
    draw_chevron(pen, m, (0.0, x), (x, x), (x / 2, m.pointed_bottom(0)))


def w(pen, m: Metrics) -> None:
    double_vee(pen, m, 9 * m.unit, m.x_height)


def x(pen, m: Metrics) -> None:
    xh = m.x_height
    corner_diag(pen, m, (0, 0), (xh, xh))
    corner_diag(pen, m, (0, xh), (xh, 0))


def y(pen, m: Metrics) -> None:
    x, low = m.x_height, m.descender
    h = corner_diag(pen, m, (x, x), (0, low))          # one straight stroke, top to tail
    slope = (x - h) / (x - low)
    foot = x * slope                                   # mirrored arm, buried at the baseline
    draw_polygon(pen, [(0, x), (h, x), (h + foot, 0), (foot, 0)])


def z(pen, m: Metrics) -> None:
    zed(pen, m, m.x_height, m.x_height)


def _l(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.ascender)


LOWERCASE: list[GlyphDef] = [
    GlyphDef("a", 0x61, a, ROUND),
    GlyphDef("b", 0x62, b, ROUND),
    GlyphDef("c", 0x63, c, ROUND, box=lambda m: (0, m.x_height)),
    GlyphDef("d", 0x64, d, ROUND),
    GlyphDef("e", 0x65, e, ROUND),
    GlyphDef("f", 0x66, f, NARROW, box=lambda m: (0, 4 * m.unit)),
    GlyphDef("g", 0x67, g, ROUND),
    GlyphDef("h", 0x68, h, FLAT),
    GlyphDef("i", 0x69, i, FLAT),
    GlyphDef("j", 0x6A, j, FLAT, box=lambda m: (m.x_height - m.stroke - m.unit, m.x_height)),
    GlyphDef("k", 0x6B, k, FLAT),
    GlyphDef("l", 0x6C, _l, FLAT),
    GlyphDef("m", 0x6D, m, FLAT, mono_recipe=lambda p, m: _m(p, m, MONO_WIDTH * m.unit)),
    GlyphDef("n", 0x6E, n, FLAT),
    GlyphDef("o", 0x6F, o, ROUND),
    GlyphDef("p", 0x70, p, ROUND),
    GlyphDef("q", 0x71, q, ROUND),
    GlyphDef("r", 0x72, r, NARROW),
    GlyphDef("s", 0x73, s, ROUND),
    GlyphDef("t", 0x74, t, NARROW),
    GlyphDef("u", 0x75, u, FLAT),
    GlyphDef("v", 0x76, v, DIAGONAL),
    GlyphDef("w", 0x77, w, DIAGONAL,
             mono_recipe=lambda p, m: double_vee(p, m, MONO_WIDTH * m.unit, m.x_height)),
    GlyphDef("x", 0x78, x, DIAGONAL),
    GlyphDef("y", 0x79, y, DIAGONAL),
    GlyphDef("z", 0x7A, z, FLAT),
]

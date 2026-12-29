"""Lowercase a-z. Single-story geometric a and g (Futura-style) for purity."""

from __future__ import annotations

import math

from perfect_font.glyphs.base import MONO_WIDTH, GlyphDef
from perfect_font.glyphs.joins import arm, corner_diag, zed
from perfect_font.glyphs.parts import (
    arc,
    band_radius,
    e_bar_y,
    ess,
    ess_radius,
    finish,
    half_bottom,
    half_top,
    hbar,
    ring,
    stacked_width,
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


def stem_end(m: Metrics, corner: float) -> float:
    """Where a stem beside a curve stops: at its square ``corner``, or (Stemless) halfway up
    the x-height, where it already runs into the curve."""
    return corner if m.stem_corners else m.x_height / 2


def a(pen, m: Metrics) -> None:
    # the foot stays in every version: without it a would be an o
    r, cy = _bowl(pen, m)
    vstem(pen, m, 2 * r - m.half_stroke, 0, stem_end(m, m.x_height))


def b(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, stem_end(m, 0), m.ascender)
    _bowl(pen, m)


def c(pen, m: Metrics) -> None:
    r = m.x_height / 2
    arc(pen, m, r, r, r, 90, 270)
    finish(pen, m, r, r, m.x_height, m.x_height, up=False)
    finish(pen, m, r, r, 0, m.x_height, up=True)


def d(pen, m: Metrics) -> None:
    r, cy = _bowl(pen, m)
    vstem(pen, m, 2 * r - m.half_stroke, stem_end(m, 0), m.ascender)


def e(pen, m: Metrics) -> None:
    """c, closed above a bar of the same stroke as everything else."""
    r, hs = m.x_height / 2, m.half_stroke
    y = e_bar_y(m, ess_radius(m, m.x_height) if m.ending == "flat" else r)
    low = y - hs - r  # the bar's lower edge, from the circle's centre
    arc(pen, m, r, r, r, math.degrees(math.asin(low / r)), 270)
    # the lower corner lies on the circle; the upper one stays hidden inside the stroke
    right = r + math.sqrt(r * r - low * low)
    draw_polygon(pen, [(hs, y - hs), (right, y - hs), (right - hs, y + hs), (hs, y + hs)])
    finish(pen, m, r, r, 0, m.x_height, up=True)


def f(pen, m: Metrics) -> None:
    u, r = m.unit, m.x_height / 2
    vstem(pen, m, u + m.half_stroke, 0, m.ascender - r)
    arc(pen, m, u + r, m.ascender - r, r, 90, 180)        # same shoulder as r
    finish(pen, m, u + r, r, m.ascender, m.x_height, up=False)
    _crossbar(pen, m)


def g(pen, m: Metrics) -> None:
    _bowl(pen, m)
    stem_with_tail(pen, m, m.x_height - m.half_stroke, m.x_height / 2 - m.half_stroke,
                   stem_end(m, m.x_height))  # = j


def _arch_glyph(pen, m: Metrics, left_top: float) -> None:
    """Top half of o on two stems (n, h). The left stem runs the full height, so it shows
    the same small step beside the curve as a, b, d, g, p and q."""
    x, hs = m.x_height, m.half_stroke
    vstem(pen, m, hs, 0, left_top)
    half_top(pen, m, x / 2, x / 2, x / 2)
    vstem(pen, m, x - hs, 0, x / 2)


def h(pen, m: Metrics) -> None:
    _arch_glyph(pen, m, m.ascender)


def dotless_i(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.x_height)


def i(pen, m: Metrics) -> None:
    dotless_i(pen, m)
    _tittle(pen, m, m.half_stroke)


def dotless_j(pen, m: Metrics) -> None:
    stem_with_tail(pen, m, m.x_height - m.half_stroke, m.x_height / 2 - m.half_stroke,
                   m.x_height)  # = g


def j(pen, m: Metrics) -> None:
    dotless_j(pen, m)
    _tittle(pen, m, m.x_height - m.half_stroke)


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
    vstem(pen, mm, hs, 0, x if mm.stem_corners else x - r)
    for side in (0, 1):
        half_top(pen, mm, r + side * step, x - r, r)
        vstem(pen, mm, hs + (side + 1) * step, 0, x - r)


def m(pen, mm: Metrics) -> None:
    _m(pen, mm, 2 * mm.x_height - mm.stroke)


def n(pen, m: Metrics) -> None:
    _arch_glyph(pen, m, stem_end(m, m.x_height))


def o(pen, m: Metrics) -> None:
    _bowl(pen, m)


def p(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, m.descender, stem_end(m, m.x_height))
    _bowl(pen, m)


def q(pen, m: Metrics) -> None:
    r, cy = _bowl(pen, m)
    vstem(pen, m, 2 * r - m.half_stroke, m.descender, stem_end(m, m.x_height))


def r(pen, m: Metrics) -> None:
    # the foot of t turned over, on a stem like n's
    r = m.x_height / 2
    vstem(pen, m, m.half_stroke, 0, stem_end(m, m.x_height))
    arc(pen, m, r, r, r, 90, 180)
    finish(pen, m, r, r, m.x_height, m.x_height, up=False)


def s(pen, m: Metrics) -> None:
    ess(pen, m, stacked_width(m, m.x_height), m.x_height)


def t(pen, m: Metrics) -> None:
    # the bottom of e, on a stem 2 units taller than x-height; f is the same turned over
    u, r = m.unit, m.x_height / 2
    vstem(pen, m, u + m.half_stroke, r, m.x_height + 2 * u)
    arc(pen, m, u + r, r, r, 180, 270)
    finish(pen, m, u + r, r, 0, m.x_height, up=True)
    _crossbar(pen, m)


def u(pen, m: Metrics) -> None:
    # n turned upside down, so the full-height stem is on the right
    x, hs = m.x_height, m.half_stroke
    vstem(pen, m, hs, x / 2, x)
    half_bottom(pen, m, x / 2, x / 2, x / 2)
    vstem(pen, m, x - hs, stem_end(m, 0), x)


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


def l(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, 0, m.ascender)


def _mono_stem(pen, m: Metrics, top: float) -> None:
    """i and l in Mono: a 5-unit base and a bar to the left at the top fill the cell."""
    x, hs, u = 2.5 * m.unit, m.half_stroke, m.unit
    vstem(pen, m, x, 0, top)
    hbar(pen, m, 0, x, top - hs)
    hbar(pen, m, 0, 5 * u, hs)


def mono_dotless_i(pen, m: Metrics) -> None:
    _mono_stem(pen, m, m.x_height)


def _mono_i(pen, m: Metrics) -> None:
    mono_dotless_i(pen, m)
    _tittle(pen, m, 2.5 * m.unit)


def mono_l(pen, m: Metrics) -> None:
    _mono_stem(pen, m, m.ascender)


def mono_dotless_j(pen, m: Metrics) -> None:
    dotless_j(pen, m)
    stem_x = m.x_height - m.half_stroke
    hbar(pen, m, stem_x - 2.5 * m.unit, stem_x, m.x_height - m.half_stroke)


def _mono_j(pen, m: Metrics) -> None:
    mono_dotless_j(pen, m)
    _tittle(pen, m, m.x_height - m.half_stroke)


LOWERCASE: list[GlyphDef] = [
    GlyphDef("a", 0x61, a),
    GlyphDef("b", 0x62, b),
    GlyphDef("c", 0x63, c),
    GlyphDef("d", 0x64, d),
    GlyphDef("e", 0x65, e),
    GlyphDef("f", 0x66, f, box=lambda m: (0, 4 * m.unit)),
    GlyphDef("g", 0x67, g),
    GlyphDef("h", 0x68, h),
    GlyphDef("i", 0x69, i, mono_recipe=_mono_i),
    GlyphDef("j", 0x6A, j, box=lambda m: (m.x_height - m.stroke, m.x_height),
             mono_recipe=_mono_j),
    GlyphDef("k", 0x6B, k),
    GlyphDef("l", 0x6C, l, mono_recipe=mono_l),
    GlyphDef("m", 0x6D, m, mono_recipe=lambda p, m: _m(p, m, MONO_WIDTH * m.unit)),
    GlyphDef("n", 0x6E, n),
    GlyphDef("o", 0x6F, o),
    GlyphDef("p", 0x70, p),
    GlyphDef("q", 0x71, q),
    GlyphDef("r", 0x72, r),
    GlyphDef("s", 0x73, s),
    GlyphDef("t", 0x74, t),
    GlyphDef("u", 0x75, u),
    GlyphDef("v", 0x76, v),
    GlyphDef("w", 0x77, w,
             mono_recipe=lambda p, m: double_vee(p, m, MONO_WIDTH * m.unit, m.x_height)),
    GlyphDef("x", 0x78, x),
    GlyphDef("y", 0x79, y),
    GlyphDef("z", 0x7A, z),
]

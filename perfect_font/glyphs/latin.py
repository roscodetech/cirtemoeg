"""Letters that are not a plain letter plus an accent: AE, OE, slashed O, eth, thorn, sharp s."""

from __future__ import annotations

import math

from fontTools.pens.transformPen import TransformPen

from perfect_font.glyphs import lowercase as lc
from perfect_font.glyphs import uppercase as uc
from perfect_font.glyphs.base import MONO_WIDTH, GlyphDef, Recipe
from perfect_font.glyphs.joins import corner_diag, slant_width
from perfect_font.glyphs.parts import (
    arc,
    e_bar_y,
    half_right,
    half_top,
    hbar,
    ring,
    stacked_width,
    tip,
    vstem,
)
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_polygon, draw_stadium_ring


def _e_bars(pen, m: Metrics, x: float, width: float) -> None:
    """E with its stem at x: the middle bar is one unit shorter, as in E."""
    cap, hs = m.cap_height, m.half_stroke
    vstem(pen, m, x + hs, 0, cap)
    for y, w in ((hs, width), (cap / 2, width - m.unit), (cap - hs, width)):
        hbar(pen, m, x, x + w, y)


def AE(pen, m: Metrics, stem: float = 4, width: float = 10) -> None:
    cap, x = m.cap_height, stem * m.unit
    _e_bars(pen, m, x, (width - stem) * m.unit)
    h = slant_width(m.stroke, x, cap)                # A's left leg, into E's top corner
    draw_polygon(pen, [(0, 0), (h, 0), (x + h, cap), (x, cap)])
    bar_y = 2.5 * m.unit                             # A's crossbar
    hbar(pen, m, (bar_y + m.half_stroke) * x / cap, x + m.half_stroke, bar_y)


def OE(pen, m: Metrics) -> None:
    """The left half of O against E."""
    r = m.cap_height / 2
    arc(pen, m, r, r, r, 90, 270)
    _e_bars(pen, m, r, 6 * m.unit)


def _mono_OE(pen, m: Metrics) -> None:
    r, cap = 3 * m.unit, m.cap_height
    arc(pen, m, r, cap - r, r, 90, 180)
    arc(pen, m, r, r, r, 180, 270)
    vstem(pen, m, m.half_stroke, r, cap - r)
    _e_bars(pen, m, r, 4 * m.unit)


def oe(pen, m: Metrics) -> None:
    """o and e sharing one stroke."""
    r = m.x_height / 2
    ring(pen, m, r, r, r)
    lc.e(TransformPen(pen, (1, 0, 0, 1, m.x_height - m.stroke, 0)), m)


def _mono_half(m: Metrics) -> float:
    """Width of each of two letters that share one stroke and fill a Mono cell."""
    return (MONO_WIDTH * m.unit + m.stroke) / 2


def _mono_oe(pen, m: Metrics) -> None:
    """o and e on narrower stadiums, 7 units wide together."""
    x, hs, width = m.x_height, m.half_stroke, _mono_half(m)
    r = width / 2
    left, cx = width - m.stroke, width - m.stroke + r
    draw_stadium_ring(pen, r, x / 2, r, x / 2 - r, m.stroke)
    half_top(pen, m, cx, x - r, r)
    vstem(pen, m, left + hs, r, x - r)
    bar = e_bar_y(m, r)
    vstem(pen, m, left + width - hs, bar - hs, x - r)
    hbar(pen, m, left, left + width, bar)
    arc(pen, m, cx, r, r, 180, 270)
    tip(pen, m, cx, r, r, up=True)


def ae(pen, m: Metrics) -> None:
    """oe with a's stem standing where the two circles meet."""
    oe(pen, m)
    vstem(pen, m, m.x_height - m.half_stroke, 0, lc.stem_end(m, m.x_height))


def _mono_ae(pen, m: Metrics) -> None:
    _mono_oe(pen, m)
    vstem(pen, m, _mono_half(m) - m.half_stroke, 0, lc.stem_end(m, m.x_height))


def _slashed(body: Recipe, width: float, height: float) -> Recipe:
    """O or o with a stroke from corner to corner of its box (sizes in units)."""
    def draw(pen, m: Metrics) -> None:
        body(pen, m)
        corner_diag(pen, m, (0, 0), (width * m.unit, height * m.unit))
    return draw


def _barred(body: Recipe, x0: float, x1: float, y: float) -> Recipe:
    """A letter with a short bar through it (sizes in units)."""
    def draw(pen, m: Metrics) -> None:
        body(pen, m)
        hbar(pen, m, x0 * m.unit, x1 * m.unit, y * m.unit)
    return draw


def _crossed(body: Recipe, x: float) -> Recipe:
    """L or l with a slash, 3 units wide and 2 tall, across the stem at ``x`` units."""
    def draw(pen, m: Metrics) -> None:
        body(pen, m)
        u, mid = m.unit, m.cap_height / 2
        rise = max(u, 0.8 * m.stroke)
        corner_diag(pen, m, ((x - 1.5) * u, mid - rise), ((x + 1.5) * u, mid + rise))
    return draw


def Thorn(pen, m: Metrics) -> None:
    """P with its bowl moved to the middle of the stem."""
    mid, r = m.cap_height / 2, (m.cap_height + m.stroke) / 4
    x = stacked_width(m, m.cap_height) - r
    vstem(pen, m, m.half_stroke, 0, m.cap_height)
    half_right(pen, m, x, mid, r)
    for side in (-1, 1):
        hbar(pen, m, 0, x, mid + side * (r - m.half_stroke))


def thorn(pen, m: Metrics) -> None:
    r = m.x_height / 2
    vstem(pen, m, m.half_stroke, m.descender, m.ascender)
    ring(pen, m, r, r, r)


def eth(pen, m: Metrics) -> None:
    """o whose right side rises into a quarter of a big circle, with a bar across it."""
    x, r = m.x_height, m.x_height / 2
    ring(pen, m, r, r, r)
    vstem(pen, m, x - m.half_stroke, r, x)
    arc(pen, m, 0, x, x, 0, math.degrees(math.asin(0.8)))   # ends on the 3-4-5 triangle
    hbar(pen, m, 2 * m.unit, x + m.unit / 2, 7 * m.unit)


def germandbls(pen, m: Metrics) -> None:
    """A tall arch on a stem, then the two bowls of an 8 opened towards the stem."""
    cap, hs, u = m.cap_height, m.half_stroke, m.unit
    r_top = m.x_height / 2
    r_bot = (cap + m.stroke) / 2 - r_top
    cx = r_top
    vstem(pen, m, hs, 0, cap - r_top)
    half_top(pen, m, cx, cap - r_top, r_top)
    arc(pen, m, cx, cap - r_top, r_top, 0, -90)
    half_right(pen, m, cx, r_bot, r_bot)
    for y in (2 * r_bot - hs, hs):
        hbar(pen, m, cx - u / 2, cx, y)


def mu(pen, m: Metrics) -> None:
    lc.u(pen, m)
    vstem(pen, m, m.half_stroke, m.descender, m.x_height)


SPECIAL_LETTERS: list[GlyphDef] = [
    GlyphDef("AE", 0xC6, AE, mono_recipe=lambda p, m: AE(p, m, 3, MONO_WIDTH)),
    GlyphDef("OE", 0x152, OE, mono_recipe=_mono_OE),
    GlyphDef("Oslash", 0xD8, _slashed(uc.O, 10, 10),
             mono_recipe=_slashed(uc.mono_O, MONO_WIDTH, 10)),
    GlyphDef("Eth", 0xD0, _barred(uc.D, -1, 3, 5), mono_recipe=_barred(uc.D, 0, 4, 5)),
    GlyphDef("Dcroat", 0x110, _barred(uc.D, -1, 3, 5), mono_recipe=_barred(uc.D, 0, 4, 5)),
    GlyphDef("Hbar", 0x126, _barred(uc.H, -0.5, 7.5, 7.5),
             mono_recipe=_barred(uc.H, 0, 7, 7.5)),
    GlyphDef("Lslash", 0x141, _crossed(uc.L, 0.5)),
    GlyphDef("Thorn", 0xDE, Thorn),
    GlyphDef("ae", 0xE6, ae, mono_recipe=_mono_ae),
    GlyphDef("oe", 0x153, oe, mono_recipe=_mono_oe),
    GlyphDef("oslash", 0xF8, _slashed(lc.o, 5, 5)),
    GlyphDef("eth", 0xF0, eth),
    GlyphDef("dcroat", 0x111, _barred(lc.d, 3, 6, 8)),
    GlyphDef("hbar", 0x127, _barred(lc.h, -1, 2, 8)),
    GlyphDef("lslash", 0x142, _crossed(lc.l, 0.5), mono_recipe=_crossed(lc.mono_l, 2.5)),
    GlyphDef("thorn", 0xFE, thorn),
    GlyphDef("germandbls", 0xDF, germandbls),
    GlyphDef("dotlessi", 0x131, lc.dotless_i, mono_recipe=lc.mono_dotless_i),
    GlyphDef("mu", 0xB5, mu),
]

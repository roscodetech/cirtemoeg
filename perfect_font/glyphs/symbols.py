"""Brackets, dashes, curly quotes, currency and maths: everything beyond the basic marks."""

from __future__ import annotations

from dataclasses import replace

from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen

from perfect_font.glyphs import lowercase as lc
from perfect_font.glyphs import uppercase as uc
from perfect_font.glyphs.base import MONO_WIDTH, Box, GlyphDef, Recipe
from perfect_font.glyphs.joins import corner_diag
from perfect_font.glyphs.marks import circumflex, grave, ring_above, wave
from perfect_font.glyphs.parts import arc, hbar, tip, vstem
from perfect_font.glyphs.punctuation import comma, comma_tail, equal, exclam, plus, question
from perfect_font.glyphs.strokes import draw_chevron
from perfect_font.metrics import MAX_STROKE_RATIO, Metrics
from perfect_font.pens import draw_disc, draw_ring


def _moved(pen, dx: float, dy: float = 0):
    return TransformPen(pen, (1, 0, 0, 1, dx, dy))


def _mirrored(recipe: Recipe) -> Recipe:
    return lambda pen, m: recipe(ReverseContourPen(TransformPen(pen, (-1, 0, 0, 1, 0, 0))), m)


def _turned(recipe: Recipe) -> Recipe:
    """Upside down and dropped to the x-height, for Spanish question and exclamation marks."""
    return lambda pen, m: recipe(TransformPen(pen, (-1, 0, 0, -1, 0, m.x_height)), m)


def _twice(recipe: Recipe, step: float) -> Recipe:
    def draw(pen, m: Metrics) -> None:
        recipe(pen, m)
        recipe(_moved(pen, (step - 1) * m.unit + m.stroke), m)
    return draw


def _dash(units: float) -> Recipe:
    return lambda pen, m: hbar(pen, m, 0, units * m.unit, m.x_height / 2)


# ---- brackets: 10 tall like ( ) ----
def bracketleft(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    vstem(pen, m, hs, 0, cap)
    for y in (hs, cap - hs):
        hbar(pen, m, 0, 2.5 * m.unit, y)


def braceleft(pen, m: Metrics) -> None:
    """Four equal quarter circles on a straight spine, 3 units wide."""
    cap, hs, u = m.cap_height, m.half_stroke, m.unit
    r, mid, spine = hs + u, cap / 2, 1.5 * u
    left, right = spine - hs, spine + hs
    for side in (-1, 1):
        end, waist = mid + side * (mid - r), mid + side * (r - hs)
        vstem(pen, m, spine, min(end, waist), max(end, waist))
        arc(pen, m, left + r, end, r, 180, 180 - side * 90)
        hbar(pen, m, left + r, 3 * u, mid + side * (mid - hs))
        arc(pen, m, right - r, waist, r, 0, -side * 90)
    hbar(pen, m, 0, max(right - r, u / 2), mid)


def bar(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, m.descender, m.ascender)


def backslash(pen, m: Metrics) -> None:
    corner_diag(pen, m, (0, m.cap_height), (6 * m.unit, -2 * m.unit))


def underscore(pen, m: Metrics, units: float = 5) -> None:
    hbar(pen, m, 0, units * m.unit, -m.unit - m.half_stroke)


# ---- pointed marks: a v lying on its side ----
def _angle(width: float, height: float, middle: float) -> Recipe:
    """A left-pointing angle; its size and the height of its point in units."""
    def draw(pen, m: Metrics) -> None:
        u = m.unit
        low = (middle - height / 2) * u
        sideways = ReverseContourPen(TransformPen(pen, (0, 1, 1, 0, 0, low)))
        draw_chevron(sideways, m, (0, width * u), (height * u, width * u), (height * u / 2, 0))
    return draw


less = _angle(5, 5, 5)
guilsinglleft = _angle(2, 4, 2.5)


def lessequal(pen, m: Metrics) -> None:
    _angle(5, 5, 6)(pen, m)
    hbar(pen, m, 0, 5 * m.unit, 2 * m.unit)


def asciicircum(pen, m: Metrics) -> None:
    circumflex(pen, m, 2 * m.unit, m.cap_height - 2 * m.unit)


def grave_key(pen, m: Metrics) -> None:
    grave(pen, m, m.unit, m.cap_height - 2 * m.unit)


# ---- curly quotes: the comma, raised or turned over ----
def quoteright(pen, m: Metrics) -> None:
    comma_tail(pen, m, m.half_stroke, m.cap_height - m.half_stroke)


def quoteleft(pen, m: Metrics) -> None:
    comma(TransformPen(pen, (-1, 0, 0, -1, 0, m.cap_height - m.unit)), m)


# ---- dots ----
def bullet(pen, m: Metrics) -> None:
    draw_disc(pen, 1.5 * m.unit, m.cap_height / 2, 1.5 * m.unit)


def ellipsis(pen, m: Metrics) -> None:
    for k in range(3):
        draw_disc(pen, m.half_stroke + k * (m.unit + m.stroke), m.half_stroke, m.half_stroke)


def periodcentered(pen, m: Metrics) -> None:
    draw_disc(pen, m.half_stroke, m.cap_height / 2, m.half_stroke)


def degree(pen, m: Metrics) -> None:
    r = m.half_stroke + m.unit
    ring_above(pen, m, r, m.cap_height - 2 * r)


# ---- maths: centred on half the cap height, like + and = ----
def minus(pen, m: Metrics) -> None:
    hbar(pen, m, 0, 5 * m.unit, m.cap_height / 2)


def multiply(pen, m: Metrics) -> None:
    mid, u = m.cap_height / 2, m.unit
    corner_diag(pen, m, (0, mid - 2 * u), (4 * u, mid + 2 * u))
    corner_diag(pen, m, (0, mid + 2 * u), (4 * u, mid - 2 * u))


def divide(pen, m: Metrics) -> None:
    minus(pen, m)
    for side in (-1, 1):
        y = m.cap_height / 2 + side * (m.unit + m.stroke)
        draw_disc(pen, 2.5 * m.unit, y, m.half_stroke)


def plusminus(pen, m: Metrics) -> None:
    plus(_moved(pen, 0, m.unit), m)
    hbar(pen, m, 0, 5 * m.unit, 2 * m.unit)


def notequal(pen, m: Metrics) -> None:
    equal(pen, m)
    mid, u = m.cap_height / 2, m.unit
    corner_diag(pen, m, (u, mid - 3 * u), (4 * u, mid + 3 * u))


def asciitilde(pen, m: Metrics) -> None:
    wave(pen, m, 2 * m.unit, m.cap_height / 2)


# ---- currency ----
def Euro(pen, m: Metrics) -> None:
    """A C 5 units wide on two circles, with both bars sticking out one unit."""
    cap, u = m.cap_height, m.unit
    r = 5 * u / 1.8
    cx = u + r
    for y, up, quarter in ((cap - r, False, (90, 180)), (r, True, (180, 270))):
        tip(pen, m, cx, y, r, up=up)
        arc(pen, m, cx, y, r, *quarter)
    vstem(pen, m, u + m.half_stroke, r, cap - r)
    for side in (-1, 1):
        hbar(pen, m, 0, 4.5 * u, cap / 2 + side * u)


def sterling(pen, m: Metrics) -> None:
    cap, u, r = m.cap_height, m.unit, m.x_height / 2
    tip(pen, m, u + r, cap - r, r, up=False)
    arc(pen, m, u + r, cap - r, r, 90, 180)
    vstem(pen, m, u + m.half_stroke, 0, cap - r)
    hbar(pen, m, 0, 6 * u, m.half_stroke)
    hbar(pen, m, 0, 4 * u, cap / 2)


def yen(pen, m: Metrics) -> None:
    uc.Y(pen, m)
    for y in (1.5, 3.5):
        hbar(pen, m, m.unit, 6 * m.unit, y * m.unit)


def cent(pen, m: Metrics) -> None:
    lc.c(pen, m)
    vstem(pen, m, m.x_height / 2, -m.unit, m.x_height + m.unit)


# ---- letters in a circle ----
def copyright_sign(pen, m: Metrics) -> None:
    r = m.cap_height / 2
    draw_ring(pen, r, r, r, m.stroke)
    lc.c(_moved(pen, r / 2, r / 2), m)


def registered(pen, m: Metrics) -> None:
    """R at half size but with the full stroke, as far as half size allows."""
    r, half = m.cap_height / 2, m.cap_height // 2
    draw_ring(pen, r, r, r, m.stroke)
    stroke = min(m.stroke, int(half * MAX_STROKE_RATIO) // 2 * 2)
    uc.R(_moved(pen, r - 1.5 * m.unit, r / 2), replace(m, cap_height=half, stroke=stroke))


def _scaled(recipe: Recipe) -> Recipe:
    """Mono: rings inside rings cannot fit the cell at full weight, so they shrink, like @."""
    def draw(pen, m: Metrics) -> None:
        k = MONO_WIDTH * m.unit / m.cap_height
        recipe(TransformPen(pen, (k, 0, 0, k, 0, m.cap_height * (1 - k) / 2)), m)
    return draw


def _joined(units: float) -> Box:
    """Box that makes neighbouring underscores touch."""
    return lambda m: (m.side, units * m.unit - m.side)


SYMBOLS: list[GlyphDef] = [
    GlyphDef("nbspace", 0xA0, lambda *_: None, is_blank=True),
    GlyphDef("bracketleft", 0x5B, bracketleft),
    GlyphDef("bracketright", 0x5D, _mirrored(bracketleft)),
    GlyphDef("braceleft", 0x7B, braceleft),
    GlyphDef("braceright", 0x7D, _mirrored(braceleft)),
    GlyphDef("bar", 0x7C, bar),
    GlyphDef("backslash", 0x5C, backslash),
    GlyphDef("underscore", 0x5F, underscore, box=_joined(5),
             mono_recipe=lambda p, m: underscore(p, m, m.mono_advance / m.unit)),
    GlyphDef("asciicircum", 0x5E, asciicircum),
    GlyphDef("grave", 0x60, grave_key),
    GlyphDef("asciitilde", 0x7E, asciitilde),
    GlyphDef("less", 0x3C, less),
    GlyphDef("greater", 0x3E, _mirrored(less)),
    GlyphDef("endash", 0x2013, _dash(5)),
    GlyphDef("emdash", 0x2014, _dash(10), mono_recipe=_dash(MONO_WIDTH)),
    GlyphDef("quoteleft", 0x2018, quoteleft),
    GlyphDef("quoteright", 0x2019, quoteright),
    GlyphDef("quotesinglbase", 0x201A, comma),
    GlyphDef("quotedblleft", 0x201C, _twice(quoteleft, 2)),
    GlyphDef("quotedblright", 0x201D, _twice(quoteright, 2)),
    GlyphDef("quotedblbase", 0x201E, _twice(comma, 2)),
    GlyphDef("guilsinglleft", 0x2039, guilsinglleft),
    GlyphDef("guilsinglright", 0x203A, _mirrored(guilsinglleft)),
    GlyphDef("guillemotleft", 0xAB, _twice(guilsinglleft, 2.5)),
    GlyphDef("guillemotright", 0xBB, _mirrored(_twice(guilsinglleft, 2.5))),
    GlyphDef("bullet", 0x2022, bullet),
    GlyphDef("ellipsis", 0x2026, ellipsis),
    GlyphDef("periodcentered", 0xB7, periodcentered),
    GlyphDef("degree", 0xB0, degree),
    GlyphDef("exclamdown", 0xA1, _turned(exclam)),
    GlyphDef("questiondown", 0xBF, _turned(question)),
    GlyphDef("minus", 0x2212, minus),
    GlyphDef("multiply", 0xD7, multiply),
    GlyphDef("divide", 0xF7, divide),
    GlyphDef("plusminus", 0xB1, plusminus),
    GlyphDef("notequal", 0x2260, notequal),
    GlyphDef("lessequal", 0x2264, lessequal),
    GlyphDef("greaterequal", 0x2265, _mirrored(lessequal)),
    GlyphDef("Euro", 0x20AC, Euro),
    GlyphDef("sterling", 0xA3, sterling),
    GlyphDef("yen", 0xA5, yen),
    GlyphDef("cent", 0xA2, cent),
    GlyphDef("copyright", 0xA9, copyright_sign, mono_recipe=_scaled(copyright_sign)),
    GlyphDef("registered", 0xAE, registered, mono_recipe=_scaled(registered)),
]

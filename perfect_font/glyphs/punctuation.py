"""Punctuation: . , : ; ! ? - ( ) / ' " and symbols & @ # $ % + = * and space."""

from __future__ import annotations

import math

from fontTools.pens.transformPen import TransformPen

from perfect_font.glyphs.base import MONO_WIDTH, GlyphDef
from perfect_font.glyphs.joins import corner_diag, crossed_belt_angle, slant_width, tangent_angle
from perfect_font.glyphs.parts import (
    arc,
    arc_pt,
    carc,
    diag,
    ess,
    hbar,
    open_bowl_flat,
    ring,
    tip,
    vstem,
)
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_disc, draw_polygon, draw_ring, draw_ring_arc, draw_stroke


def _dot(pen, m: Metrics, cx: float, cy: float) -> None:
    draw_disc(pen, cx, cy, m.half_stroke)


def comma_tail(pen, m: Metrics, cx: float, top: float) -> None:
    """A dot whose tail leans left, cut flat: 2 units tall and 1.5 wide overall."""
    hs = m.half_stroke
    drop, reach = hs + m.unit, hs + m.unit / 2
    # the lean t for which the tail's lower left corner lands exactly ``reach`` left of cx
    a, b, c = drop**2 - hs**2, drop * reach, reach**2 - hs**2
    t = (b - math.sqrt(b * b - a * c)) / a
    n = math.hypot(1, t)
    _dot(pen, m, cx, top)
    draw_polygon(pen, [
        (cx - hs / n, top + hs * t / n), (cx + hs / n, top - hs * t / n),
        (cx - drop * t + hs * n, top - drop), (cx - reach, top - drop),
    ])


def period(pen, m: Metrics) -> None:
    _dot(pen, m, m.half_stroke, m.half_stroke)


def comma(pen, m: Metrics) -> None:
    comma_tail(pen, m, m.half_stroke, m.half_stroke)


def colon(pen, m: Metrics) -> None:
    hs = m.half_stroke
    _dot(pen, m, hs, hs)
    _dot(pen, m, hs, m.x_height - hs)


def semicolon(pen, m: Metrics) -> None:
    hs = m.half_stroke
    _dot(pen, m, hs, m.x_height - hs)
    comma_tail(pen, m, hs, hs)


def exclam(pen, m: Metrics) -> None:
    hs = m.half_stroke
    vstem(pen, m, hs, 2 * m.stroke, m.cap_height)
    _dot(pen, m, hs, hs)


def question(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    r = (cap + m.stroke) / 4             # same bowl as B, P and R
    turn = r - open_bowl_flat(m, r)
    if turn < r:
        hbar(pen, m, turn, r, cap - hs)
    tip(pen, m, turn, cap - r, r, up=False, left=True)
    arc(pen, m, r, cap - r, r, 90, -90)
    # the hook ends square on the stem, which drops straight toward the dot
    vstem(pen, m, r, 2 * m.stroke, cap - 2 * r + m.stroke)
    _dot(pen, m, r, hs)


def hyphen(pen, m: Metrics) -> None:
    hbar(pen, m, 0, 3 * m.unit, m.x_height / 2)


def _paren(pen, m: Metrics, cx: float, mid: float) -> None:
    """A flat-cut slice of a big circle. With one unit of stroke the inner edge is the
    5-12-13 triangle, so it is exactly 10 tall and 2 wide."""
    half, inner = m.cap_height / 2, 1.3 * m.cap_height
    outer = inner + m.stroke
    a_out, a_in = (math.degrees(math.asin(half / r)) for r in (outer, inner))
    toward = 1 if mid == 0 else -1
    for side in (-1, 1):
        draw_ring_arc(pen, cx, half, outer, m.stroke, mid, mid + side * toward * a_out,
                      mid + side * toward * a_in)


def parenleft(pen, m: Metrics) -> None:
    _paren(pen, m, 1.3 * m.cap_height + m.stroke, 180)


def parenright(pen, m: Metrics) -> None:
    _paren(pen, m, 0, 0)


def slash(pen, m: Metrics) -> None:
    corner_diag(pen, m, (0, -2 * m.unit), (6 * m.unit, m.cap_height))


def quotesingle(pen, m: Metrics) -> None:
    vstem(pen, m, m.half_stroke, m.cap_height - 2 * m.unit, m.cap_height)


def quotedbl(pen, m: Metrics) -> None:
    for x in (m.half_stroke, m.half_stroke + m.stroke + m.unit):
        vstem(pen, m, x, m.cap_height - 2 * m.unit, m.cap_height)


def plus(pen, m: Metrics) -> None:
    cap = m.cap_height
    midy = cap / 2
    half = 2.5 * m.unit
    hbar(pen, m, 0, 2 * half, midy)                      # horizontal
    vstem(pen, m, half, midy - half, midy + half)        # vertical


def equal(pen, m: Metrics) -> None:
    cap = m.cap_height
    w = 5 * m.unit
    hbar(pen, m, 0, w, cap / 2 + m.unit)
    hbar(pen, m, 0, w, cap / 2 - m.unit)


def asterisk(pen, m: Metrics) -> None:
    """Three crossing strokes in a 4-unit square hanging from the cap line."""
    r, cy = 2 * m.unit, m.cap_height - 2 * m.unit
    rise = r * math.tan(math.radians(30))
    half = m.half_stroke / math.cos(math.radians(30))    # arms are cut upright at the box
    vstem(pen, m, r, cy - r, cy + r)
    for side in (-1, 1):
        draw_polygon(pen, [(0, cy - side * rise - half), (2 * r, cy + side * rise - half),
                           (2 * r, cy + side * rise + half), (0, cy - side * rise + half)])


def numbersign(pen, m: Metrics) -> None:
    cap = m.cap_height
    w = 7 * m.unit
    half = 1.5 * m.unit                   # equal gaps: the middle counter is a square
    for side in (-1, 1):
        vstem(pen, m, w / 2 + side * half, 0, cap)
        hbar(pen, m, 0, w, cap / 2 + side * half)


def percent(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = cap * 0.20
    w = 10 * m.unit
    draw_ring(pen, r, cap - r, r, m.stroke)              # upper-left ring
    draw_ring(pen, w - r, r, r, m.stroke)                # lower-right ring
    diag(pen, m, (w * 0.75, cap), (w * 0.25, 0.0))       # slash between them


def dollar(pen, m: Metrics) -> None:
    cap, w = m.cap_height, 6 * m.unit
    ess(pen, m, w, cap)
    vstem(pen, m, w / 2, -m.unit, cap + m.unit)


def _ampersand(pen, m: Metrics, width: float) -> None:
    # One pen line: the leg rises from the baseline, loops over a circle 4 units wide, crosses
    # itself, rounds a circle 6 wide and ends in a stem at x-height. Every join is a tangent.
    u, s, hs = m.unit, m.stroke, m.half_stroke
    r_top, r_bot = 2 * u, 3 * u
    top, bot = (2.5 * u, m.cap_height - r_top), (r_bot, r_bot)
    axis, wrap = crossed_belt_angle(top, r_top - hs, bot, r_bot - hs)
    cross = axis - wrap
    draw_stroke(pen, arc_pt(*top, r_top - hs, cross), arc_pt(*bot, r_bot - hs, cross + 180), s)
    # the leg's right edge runs from the loop to the corner of the box, as in 2 (mirrored)
    leg = 180 - tangent_angle((-top[0], top[1]), r_top - s, (-width, 0))
    inner, outer = arc_pt(*top, r_top - s, leg), arc_pt(*top, r_top, leg)
    foot = slant_width(s, width - inner[0], inner[1])
    draw_polygon(pen, [outer, (width - foot, 0), (width, 0), inner])
    carc(pen, m, *top, r_top - hs, cross, leg)
    carc(pen, m, *bot, r_bot - hs, cross + 180, 360)
    vstem(pen, m, 2 * r_bot - hs, r_bot, m.x_height)


def ampersand(pen, m: Metrics) -> None:
    _ampersand(pen, m, 8 * m.unit)


def _mono_ampersand(pen, m: Metrics) -> None:
    _ampersand(pen, m, MONO_WIDTH * m.unit)


def at(pen, m: Metrics) -> None:
    # A single-story 'a' whose stem curls out into the shell in one unbroken stroke.
    cap, hs = m.cap_height, m.half_stroke
    c = cap / 2
    rb = cap * 0.20                      # inner bowl, outer radius
    bx = c - cap * 0.05
    stem_x = bx + rb - hs
    wall_x = cap - hs
    curl = (wall_x - stem_x) / 2
    ring(pen, m, bx, c, rb)
    # stem top meets the bowl exactly at the stem's left edge: no sliver of a notch
    vstem(pen, m, stem_x, c, c + math.sqrt(rb * rb - (rb - m.stroke) ** 2))
    carc(pen, m, stem_x + curl, c, curl, 180, 360)
    # the shell stops on the 3-4-5 angle, clear of the curl; Upright cuts it vertically
    end_out = end_in = 270 + math.degrees(math.asin(0.6))
    if m.ending == "upright":
        x = (c - m.stroke) / 2
        end_out, end_in = (270 + math.degrees(math.asin(x / r)) for r in (c, c - m.stroke))
    draw_ring_arc(pen, c, c, c, m.stroke, 0, end_out, end_in)


def _mono_percent(pen, m: Metrics) -> None:
    cap, w = m.cap_height, MONO_WIDTH * m.unit
    r = w / 4
    draw_ring(pen, r, cap - r, r, m.stroke)
    draw_ring(pen, w - r, r, r, m.stroke)
    corner_diag(pen, m, (w, cap), (0, 0))


def _mono_at(pen, m: Metrics) -> None:
    # The one scaled glyph: three nested strokes cannot fit a cell at full weight.
    k = MONO_WIDTH * m.unit / m.cap_height
    at(TransformPen(pen, (k, 0, 0, k, 0, m.cap_height * (1 - k) / 2)), m)


PUNCTUATION: list[GlyphDef] = [
    GlyphDef("space", 0x20, lambda *_: None, is_blank=True),
    GlyphDef("period", 0x2E, period),
    GlyphDef("comma", 0x2C, comma),
    GlyphDef("colon", 0x3A, colon),
    GlyphDef("semicolon", 0x3B, semicolon),
    GlyphDef("exclam", 0x21, exclam),
    GlyphDef("question", 0x3F, question),
    GlyphDef("hyphen", 0x2D, hyphen),
    GlyphDef("parenleft", 0x28, parenleft),
    GlyphDef("parenright", 0x29, parenright),
    GlyphDef("slash", 0x2F, slash),
    GlyphDef("quotesingle", 0x27, quotesingle),
    GlyphDef("quotedbl", 0x22, quotedbl),
    GlyphDef("plus", 0x2B, plus),
    GlyphDef("equal", 0x3D, equal),
    GlyphDef("asterisk", 0x2A, asterisk),
    GlyphDef("numbersign", 0x23, numbersign),
    GlyphDef("percent", 0x25, percent, mono_recipe=_mono_percent),
    GlyphDef("dollar", 0x24, dollar),
    GlyphDef("ampersand", 0x26, ampersand, mono_recipe=_mono_ampersand),
    GlyphDef("at", 0x40, at, mono_recipe=_mono_at),
]

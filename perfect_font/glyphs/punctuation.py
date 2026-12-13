"""Punctuation: . , : ; ! ? - ( ) / ' " and symbols & @ # $ % + = * and space."""

from __future__ import annotations

import math

from fontTools.pens.transformPen import TransformPen

from perfect_font.glyphs.base import FLAT, MONO_WIDTH, NARROW, ROUND, GlyphDef
from perfect_font.glyphs.joins import corner_diag, crossed_belt_angle
from perfect_font.glyphs.parts import arc, arc_pt, carc, diag, ess, hbar, ring, vstem
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_disc, draw_ring, draw_stroke


def _dot(pen, m: Metrics, cx: float, cy: float) -> None:
    draw_disc(pen, cx, cy, m.half_stroke)


def _comma_tail(pen, m: Metrics, cx: float, top: float) -> None:
    hs = m.half_stroke
    _dot(pen, m, cx, top)
    draw_stroke(pen, (cx, top), (cx - hs * 0.8, top - m.stroke * 1.7), m.stroke)


def period(pen, m: Metrics) -> None:
    _dot(pen, m, m.half_stroke, m.half_stroke)


def comma(pen, m: Metrics) -> None:
    _comma_tail(pen, m, m.half_stroke, m.half_stroke)


def colon(pen, m: Metrics) -> None:
    hs = m.half_stroke
    _dot(pen, m, hs, hs)
    _dot(pen, m, hs, m.x_height - hs)


def semicolon(pen, m: Metrics) -> None:
    hs = m.half_stroke
    _dot(pen, m, hs, m.x_height - hs)
    _comma_tail(pen, m, hs, hs)


def exclam(pen, m: Metrics) -> None:
    hs = m.half_stroke
    vstem(pen, m, hs, m.stroke * 1.7, m.cap_height)
    _dot(pen, m, hs, hs)


def question(pen, m: Metrics) -> None:
    cap, hs = m.cap_height, m.half_stroke
    r = (cap + m.stroke) / 4             # same bowl as B, P and R
    arc(pen, m, r, cap - r, r, 180, -90)
    # the hook ends square on the stem, which drops straight toward the dot
    vstem(pen, m, r, m.stroke * 1.7, cap - 2 * r + m.stroke)
    _dot(pen, m, r, hs)


def hyphen(pen, m: Metrics) -> None:
    hbar(pen, m, 0, 3 * m.unit, m.x_height / 2)


def parenleft(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = cap * 0.95            # large radius -> shallow, gentle curve
    cyy = cap * 0.42
    arc(pen, m, r, cyy, r, 155, 205)   # narrow sweep -> near-vertical, blunt ends


def parenright(pen, m: Metrics) -> None:
    cap = m.cap_height
    r = cap * 0.95
    cyy = cap * 0.42
    arc(pen, m, -r, cyy, r, -25, 25)


def slash(pen, m: Metrics) -> None:
    cap = m.cap_height
    diag(pen, m, (0.0, m.descender * 0.4), (cap * 0.5, cap))


def quotesingle(pen, m: Metrics) -> None:
    _comma_tail(pen, m, m.half_stroke, m.cap_height - m.half_stroke)


def quotedbl(pen, m: Metrics) -> None:
    s, top = m.stroke, m.cap_height - m.half_stroke
    _comma_tail(pen, m, m.half_stroke, top)
    _comma_tail(pen, m, m.half_stroke + s * 1.6, top)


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
    cap, hs = m.cap_height, m.half_stroke
    cy = cap * 0.72
    r = cap * 0.20
    for k in range(3):                                   # three crossing strokes -> 6 arms
        a = math.radians(60 * k + 90)
        dx, dy = r * math.cos(a), r * math.sin(a)
        draw_stroke(pen, (hs - dx, cy - dy), (hs + dx, cy + dy), m.stroke)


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


def ampersand(pen, m: Metrics) -> None:
    # A figure-eight belt round two circles: the crossing strokes are true tangents of
    # both loops, so nothing kinks. A square-cut tail leaves the bowl radially.
    cap, hs = m.cap_height, m.half_stroke
    rt, rb = cap * 0.14, cap * 0.21      # centreline radii
    cxb = rb + hs
    top, bot = (cxb - cap * 0.02, cap - hs - rt), (cxb, hs + rb)
    axis, wrap = crossed_belt_angle(top, rt, bot, rb)
    carc(pen, m, *top, rt, axis - wrap, axis + wrap)
    carc(pen, m, *bot, rb, axis + 180 - wrap, axis + 180 + wrap)
    for side in (-1, 1):
        a = axis + side * wrap
        draw_stroke(pen, arc_pt(*top, rt, a), arc_pt(*bot, rb, a + 180), m.stroke)
    draw_stroke(pen, arc_pt(*bot, rb, 20), arc_pt(*bot, rb + cap * 0.20, 20), m.stroke)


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
    arc(pen, m, c, c, c, 0, 295)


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
    GlyphDef("space", 0x20, lambda *_: None, NARROW, is_blank=True),
    GlyphDef("period", 0x2E, period, NARROW),
    GlyphDef("comma", 0x2C, comma, NARROW),
    GlyphDef("colon", 0x3A, colon, NARROW),
    GlyphDef("semicolon", 0x3B, semicolon, NARROW),
    GlyphDef("exclam", 0x21, exclam, NARROW),
    GlyphDef("question", 0x3F, question, NARROW),
    GlyphDef("hyphen", 0x2D, hyphen, NARROW),
    GlyphDef("parenleft", 0x28, parenleft, NARROW),
    GlyphDef("parenright", 0x29, parenright, NARROW),
    GlyphDef("slash", 0x2F, slash, NARROW),
    GlyphDef("quotesingle", 0x27, quotesingle, NARROW),
    GlyphDef("quotedbl", 0x22, quotedbl, NARROW),
    GlyphDef("plus", 0x2B, plus, FLAT),
    GlyphDef("equal", 0x3D, equal, FLAT),
    GlyphDef("asterisk", 0x2A, asterisk, NARROW),
    GlyphDef("numbersign", 0x23, numbersign, FLAT),
    GlyphDef("percent", 0x25, percent, ROUND, mono_recipe=_mono_percent),
    GlyphDef("dollar", 0x24, dollar, ROUND),
    GlyphDef("ampersand", 0x26, ampersand, ROUND),
    GlyphDef("at", 0x40, at, ROUND, mono_recipe=_mono_at),
]

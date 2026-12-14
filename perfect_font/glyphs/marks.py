"""Accents, each drawn once, and every accented letter, built from its Unicode recipe.

Unicode says which letter and which mark make up e.g. U+00E9. Here one rule places them: a
mark above starts one unit over the letter, one below hangs from its foot.
"""

from __future__ import annotations

import math
import unicodedata
from collections.abc import Callable, Iterable

from fontTools.agl import UV2AGL
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

from perfect_font.glyphs.base import GlyphDef, Recipe
from perfect_font.glyphs.joins import corner_diag
from perfect_font.glyphs.lowercase import (
    LOWERCASE,
    dotless_i,
    dotless_j,
    mono_dotless_i,
    mono_dotless_j,
)
from perfect_font.glyphs.parts import HOOK, arc, hbar, tip
from perfect_font.glyphs.punctuation import comma_tail
from perfect_font.glyphs.strokes import draw_chevron
from perfect_font.glyphs.uppercase import UPPERCASE
from perfect_font.metrics import Metrics
from perfect_font.pens import draw_disc, draw_ring

# A mark draws itself around x, upwards from y (those below the letter ignore y).
Mark = Callable[[object, Metrics, float, float], None]


def _half(m: Metrics) -> float:
    """Half the size of an acute's box: one unit, more only when the stroke is heavier."""
    return max(m.unit, m.stroke)


def acute(pen, m: Metrics, x: float, y: float) -> None:
    h = _half(m)
    corner_diag(pen, m, (x - h, y), (x + h, y + 2 * h))


def grave(pen, m: Metrics, x: float, y: float) -> None:
    h = _half(m)
    corner_diag(pen, m, (x + h, y), (x - h, y + 2 * h))


def double_acute(pen, m: Metrics, x: float, y: float) -> None:
    for side in (-1, 1):
        acute(pen, m, x + side * 1.25 * _half(m), y)


def circumflex(pen, m: Metrics, x: float, y: float) -> None:
    h = 2 * _half(m)
    draw_chevron(pen, m, (x - h, y), (x + h, y), (x, y + h))


def caron(pen, m: Metrics, x: float, y: float) -> None:
    h = 2 * _half(m)
    draw_chevron(pen, m, (x - h, y + h), (x + h, y + h), (x, y))


def wave(pen, m: Metrics, x: float, middle: float) -> None:
    """Two arcs of one circle turned over each other. With the font's 3-4-5 cut and a
    centreline radius of one unit it is exactly 4 units wide."""
    r = _half(m)
    dx, dy = r * math.cos(math.radians(HOOK)), r * math.sin(math.radians(HOOK))
    outer = r + m.half_stroke
    arc(pen, m, x - dx, middle - dy, outer, 180 - HOOK, HOOK)
    arc(pen, m, x + dx, middle + dy, outer, 180 + HOOK, 360 - HOOK)


def tilde(pen, m: Metrics, x: float, y: float) -> None:
    wave(pen, m, x, y + _half(m))


def breve(pen, m: Metrics, x: float, y: float) -> None:
    r = 2 * _half(m)
    arc(pen, m, x, y + r, r, 180, 360)


def macron(pen, m: Metrics, x: float, y: float) -> None:
    hbar(pen, m, x - 1.5 * m.unit, x + 1.5 * m.unit, y + m.half_stroke)


def dot(pen, m: Metrics, x: float, y: float) -> None:
    draw_disc(pen, x, y + m.half_stroke, m.half_stroke)


def dieresis(pen, m: Metrics, x: float, y: float) -> None:
    for side in (-1, 1):
        dot(pen, m, x + side * (m.unit + m.stroke) / 2, y)


def ring_above(pen, m: Metrics, x: float, y: float) -> None:
    r = m.half_stroke + m.unit
    draw_ring(pen, x, y + r, r, m.stroke)


def turned_comma(pen, m: Metrics, x: float, y: float) -> None:
    """The comma turned half a circle, standing on y."""
    comma_tail(TransformPen(pen, (-1, 0, 0, -1, 0, 0)), m, -x, -(y + m.unit + m.half_stroke))


def comma_below(pen, m: Metrics, x: float, _y: float) -> None:
    comma_tail(pen, m, x, -m.unit - m.half_stroke)


def comma_beside(pen, m: Metrics, x: float, y: float) -> None:
    comma_tail(pen, m, x, y - m.half_stroke)


def _hook_below(pen, m: Metrics, x: float, *, left: bool) -> None:
    """Half a small circle hanging from the letter's foot, ending in the shared tip."""
    r = m.half_stroke + m.unit
    cy = m.half_stroke - r
    arc(pen, m, x, cy, r, 90, 270 if left else -90)
    tip(pen, m, x, cy, r, up=True, left=not left)


def cedilla(pen, m: Metrics, x: float, _y: float) -> None:
    _hook_below(pen, m, x, left=False)


def ogonek(pen, m: Metrics, x: float, _y: float) -> None:
    _hook_below(pen, m, x, left=True)


ABOVE: dict[str, Mark] = {
    "̀": grave, "́": acute, "̂": circumflex, "̃": tilde, "̄": macron,
    "̆": breve, "̇": dot, "̈": dieresis, "̊": ring_above,
    "̋": double_acute, "̌": caron,
}
CARON, COMMA, CEDILLA, OGONEK = "̌", "̦", "̧", "̨"
BELOW: dict[str, Mark] = {COMMA: comma_below, CEDILLA: cedilla, OGONEK: ogonek}

# Latvian writes a comma where Unicode says cedilla; on g it sits above, turned over.
_COMMA_LETTERS = set("GgKkLlNnRr")
# Czech and Slovak write the caron on these tall letters as an apostrophe at the side.
_SIDE_CARON = set("dtlL")

_PLAIN = {chr(g.unicode): g for g in (*UPPERCASE, *LOWERCASE)}

# Positions in units, as (Sans, Mono). Where a mark centres, when not mid-letter:
_CENTRE_ABOVE = {"i": (0.5, 2.5), "j": (4.5, 4.5), "J": (4.5, 4.5), "c": (2.5, 2.5),
                 "e": (2.5, 2.5), "C": (5, 3.5), "G": (5, 3.5), "l": (0.5, 2.5),
                 "L": (0.5, 0.5)}
_CENTRE_BELOW = {"c": (2.5, 2.5), "C": (5, 3.5), "G": (5, 3.5), "e": (2.5, 2.5),
                 "t": (3.5, 3.5), "r": (0.5, 0.5), "l": (0.5, 2.5)}
# An ogonek hangs from the right foot.
_OGONEK = {"a": (5, 5), "e": (3, 3), "i": (0, 4), "u": (5, 5), "A": (6.5, 6), "E": (6, 5),
           "I": (0, 5), "U": (4, 4)}
# Right-hand edge of the stem the side caron stands beside.
_SIDE = {"d": (5, 5), "t": (2, 2), "l": (1, 3), "L": (1, 1)}


def _bounds(recipe: Recipe, m: Metrics) -> tuple[float, float, float, float]:
    pen = BoundsPen(None)
    recipe(pen, m)
    return pen.bounds


def _body(letter: str, mono: bool, *, dotless: bool) -> Recipe:
    if dotless and letter in "ij":
        return {("i", False): dotless_i, ("i", True): mono_dotless_i,
                ("j", False): dotless_j, ("j", True): mono_dotless_j}[letter, mono]
    gdef = _PLAIN[letter]
    return gdef.mono_recipe if mono and gdef.mono_recipe else gdef.recipe


def _place(letter: str, mark: str, body: Recipe, m: Metrics, mono: bool) -> tuple[Mark, float, float]:
    """Which mark to draw, and where."""
    def at(table: dict[str, tuple[float, float]], default: float = 0) -> float:
        return table[letter][mono] * m.unit if letter in table else default

    x0, _, x1, top = _bounds(body, m)
    middle, above = (x0 + x1) / 2, top + m.unit
    if mark == CARON and letter in _SIDE_CARON:
        gap = m.unit / 2 if mono and letter == "d" else m.unit
        # the comma's tail reaches half a unit plus half a stroke to the left of its dot
        x = at(_SIDE) + gap + m.half_stroke + m.unit / 2
        return comma_beside, x, m.cap_height
    if mark == CEDILLA and letter in _COMMA_LETTERS:
        if letter == "g":
            return turned_comma, middle, above
        mark = COMMA
    if mark == OGONEK:
        # on a bare stem it starts at the stem's own edge, whatever the stroke
        return ogonek, m.stroke if letter in "iI" and not mono else at(_OGONEK), 0
    if mark in BELOW:
        return BELOW[mark], at(_CENTRE_BELOW, middle), 0
    return ABOVE[mark], at(_CENTRE_ABOVE, middle), above


def _letter_span(letter: str, mark: str, mono: bool, m: Metrics) -> tuple[float, float]:
    """Space an accented letter like its plain self, unless the mark above is wider."""
    body = _body(letter, mono, dotless=True)
    plain = _PLAIN[letter]
    if plain.box is not None and not mono:
        x0, x1 = plain.box(m)
    else:
        x0, _, x1, _ = _bounds(body, m)
    if mono or mark not in ABOVE:
        return x0, x1
    shape, x, y = _place(letter, mark, body, m, mono)
    left, _, right, _ = _bounds(lambda pen, metrics: shape(pen, metrics, x, y), m)
    return min(x0, left), max(x1, right)


def _accented(code: int, letter: str, mark: str) -> GlyphDef:
    def recipe(mono: bool) -> Recipe:
        body = _body(letter, mono, dotless=mark in ABOVE)

        def draw(pen, m: Metrics) -> None:
            body(pen, m)
            shape, x, y = _place(letter, mark, body, m, mono)
            shape(pen, m, x, y)
        return draw

    beside = mark == CARON and letter in _SIDE_CARON
    return GlyphDef(
        UV2AGL.get(code, f"uni{code:04X}"), code, recipe(False), mono_recipe=recipe(True),
        box=lambda m: _letter_span(letter, mark, False, m),
        mono_box=None if beside else lambda m: _letter_span(letter, mark, True, m),
    )


def accented(codes: Iterable[int]) -> list[GlyphDef]:
    """Every letter among ``codes`` that Unicode splits into a plain letter and a known mark."""
    out = []
    for code in codes:
        parts = unicodedata.decomposition(chr(code)).split()
        if len(parts) != 2 or parts[0].startswith("<"):
            continue
        letter, mark = (chr(int(part, 16)) for part in parts)
        if letter in _PLAIN and (mark in ABOVE or mark in BELOW):
            out.append(_accented(code, letter, mark))
    return out


# Latin-1 and Latin Extended-A, Romanian comma letters, Welsh W and Y.
ACCENTED: list[GlyphDef] = accented(
    [*range(0x00C0, 0x0180), *range(0x0218, 0x021C), *range(0x1E80, 0x1E86), 0x1EF2, 0x1EF3])

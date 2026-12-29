"""Even spacing for every pair of letters, worked out from their shapes.

Equal distance between nearest ink still looks uneven: two round letters touch at one point and
leave white above and below it, two stems leave none. So each letter becomes a left and a right
edge profile (ink position per row), and every pair is moved most of the way to the same mean
white between its edges. One rule and three numbers, no exceptions per letter.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

from fontTools.pens.basePen import BasePen

from perfect_font.metrics import Metrics

ROWS_PER_UNIT = 5
# Ink counts as facing its neighbour within one unit of height, so a round letter cannot
# burrow into the mouth of a C just because their exact rows miss each other.
REACH_UNITS = 1
# Furthest a pair may close up.
MAX_TUCK_UNITS = 3
# Mean white between any two letters.
WHITE_UNITS = 3.2
# A letter's own hollow (the mouth of c, the space under the arm of T) counts up to this depth.
HOLLOW_UNITS = 2.4
# Rows above x-height count this much, unless both letters are capitals.
UPPER_WEIGHT = 1 / 3
# How far to go from equal nearest ink (0) to equal white (1).
EVENNESS = 2 / 3
# Nearest ink never comes closer than this.
MIN_GAP_UNITS = 0.75
_CURVE_STEPS = 24

Point = tuple[float, float]


@dataclass(frozen=True)
class Profile:
    """Leftmost and rightmost ink per row, in the glyph's own advance box."""

    left: Mapping[int, float]
    right: Mapping[int, float]
    width: float


class _RowPen(BasePen):
    """Records the horizontal extent of an outline on each row."""

    def __init__(self, row: float) -> None:
        super().__init__(None)
        self.row = row
        self.left: dict[int, float] = {}
        self.right: dict[int, float] = {}
        self._start: Point = (0, 0)

    def _moveTo(self, pt: Point) -> None:
        self._start = pt

    def _lineTo(self, pt: Point) -> None:
        self._edge(self._getCurrentPoint(), pt)

    def _curveToOne(self, p1: Point, p2: Point, p3: Point) -> None:
        p0 = last = self._getCurrentPoint()
        for step in range(1, _CURVE_STEPS + 1):
            t = step / _CURVE_STEPS
            k = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
            point = tuple(sum(w * p[i] for w, p in zip(k, (p0, p1, p2, p3))) for i in (0, 1))
            self._edge(last, point)
            last = point

    def _closePath(self) -> None:
        self._edge(self._getCurrentPoint(), self._start)

    def _edge(self, a: Point, b: Point) -> None:
        (x0, y0), (x1, y1) = sorted((a, b), key=lambda p: p[1])
        for row in range(math.ceil(y0 / self.row), math.floor(y1 / self.row) + 1):
            if y1 == y0:
                xs = (x0, x1)
            else:
                xs = (x0 + (x1 - x0) * (row * self.row - y0) / (y1 - y0),)
            self.left[row] = min(self.left.get(row, math.inf), *xs)
            self.right[row] = max(self.right.get(row, -math.inf), *xs)


def profile(glyph, metrics: Metrics) -> Profile:
    pen = _RowPen(metrics.unit / ROWS_PER_UNIT)
    glyph.draw(pen)
    return Profile(pen.left, pen.right, glyph.width)


def _reach(edge: Mapping[int, float]) -> dict[int, float]:
    """The furthest right-hand ink facing each row, counting rows within REACH_UNITS."""
    reach = REACH_UNITS * ROWS_PER_UNIT
    out: dict[int, float] = {}
    for row, x in edge.items():
        for other in range(row - reach, row + reach + 1):
            out[other] = max(out.get(other, x), x)
    return out


def _gap(facing: Mapping[int, float], width: float, left: Mapping[int, float]) -> float | None:
    return min((width - facing[row] + x for row, x in left.items() if row in facing),
               default=None)


def nearest_gap(a: Profile, b: Profile) -> float | None:
    """Horizontal distance from a's ink to b's where they face each other; None if never."""
    return _gap(_reach(a.right), a.width, b.left)


def _side_white(edge: Mapping[int, float], metrics: Metrics, upper: float, sign: int) -> float:
    """Mean white between the edge of the letter's outline and x = 0, from baseline to cap
    height. ``sign`` is 1 for a left edge and -1 for a right one; the hollow behind the outermost
    ink counts up to HOLLOW_UNITS.
    """
    x_rows = round(metrics.x_height / metrics.unit * ROWS_PER_UNIT)
    cap_rows = round(metrics.cap_height / metrics.unit * ROWS_PER_UNIT)
    ink = {row: sign * x for row, x in edge.items() if 0 <= row <= cap_rows}
    outermost, deepest = min(ink.values()), HOLLOW_UNITS * metrics.unit
    total = weights = 0.0
    for row in range(cap_rows + 1):
        weight = 1 if row <= x_rows else upper
        total += weight * min(ink.get(row, math.inf) - outermost, deepest)
        weights += weight
    return outermost + total / weights


def white(a: Profile, b: Profile, metrics: Metrics, *, capitals: bool = False) -> float:
    """Mean white between two unkerned letters."""
    upper = 1 if capitals else UPPER_WEIGHT
    return (a.width + _side_white(a.right, metrics, upper, -1)
            + _side_white(b.left, metrics, upper, 1))


def _shift(even: float, gap: float | None, metrics: Metrics) -> int:
    """Blend the shift for equal white with the one for equal nearest ink, within the limits."""
    limit = -MAX_TUCK_UNITS * metrics.unit
    if gap is None:
        return round(max(even, limit))
    nearest = max(metrics.gap - gap, limit)
    blend = EVENNESS * even + (1 - EVENNESS) * nearest
    return round(max(blend, MIN_GAP_UNITS * metrics.unit - gap, limit))


def pair_shift(a: Profile, b: Profile, metrics: Metrics, *, capitals: bool = False) -> int:
    """How far to move ``b`` so that the pair looks as far apart as every other pair."""
    even = WHITE_UNITS * metrics.unit - white(a, b, metrics, capitals=capitals)
    return _shift(even, nearest_gap(a, b), metrics)


Pairs = dict[tuple[str, str], int]


def kern_pairs(font, names: Mapping[str, int], metrics: Metrics) -> Pairs:
    """The shift for each pair of ``names`` (glyph name -> code point). Zeros are left out."""
    profiles = {name: profile(font[name], metrics) for name in names}
    capital = {name: chr(code).isupper() for name, code in names.items()}
    sides = {(name, upper): (p.width + _side_white(p.right, metrics, upper, -1),
                             _side_white(p.left, metrics, upper, 1))
             for name, p in profiles.items() for upper in (1, UPPER_WEIGHT)}
    pairs: Pairs = {}
    for left, a in profiles.items():
        facing = _reach(a.right)
        for right, b in profiles.items():
            upper = 1 if capital[left] and capital[right] else UPPER_WEIGHT
            even = WHITE_UNITS * metrics.unit - sides[left, upper][0] - sides[right, upper][1]
            shift = _shift(even, _gap(facing, a.width, b.left), metrics)
            if shift:
                pairs[left, right] = shift
    return pairs


def kern_classes(pairs: Pairs, names: list[str]) -> tuple[dict[str, list[str]], Pairs]:
    """The same kerning, with letters that behave alike (e and most accented e's) grouped.

    Returns (groups, pairs between groups). Nothing is approximated: letters share a group
    only when every one of their shifts is identical.
    """
    groups: dict[str, list[str]] = {}
    labels: list[dict[str, str]] = []  # per side: first letter of a group -> its label
    for side in (0, 1):
        by_shifts: dict[tuple[int, ...], list[str]] = {}
        for name in names:
            key = tuple(pairs.get((name, o) if side == 0 else (o, name), 0) for o in names)
            by_shifts.setdefault(key, []).append(name)
        first = {group[0]: f"public.kern{side + 1}.{group[0]}" for group in by_shifts.values()}
        groups.update({first[group[0]]: group for group in by_shifts.values()})
        labels.append(first)
    left, right = labels
    grouped = {(left[a], right[b]): shift for (a, b), shift in pairs.items()
               if a in left and b in right}
    return groups, grouped

"""One gap for every pair of letters, worked out from their shapes.

Sidebearings alone only equalise the widest points of two letters, so TA or LV would still
show a hole. Here each letter becomes a left and a right edge profile (ink position per row),
and every pair is moved until its nearest ink is exactly ``Metrics.gap`` apart.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from fontTools.pens.basePen import BasePen

from perfect_font.metrics import Metrics

ROWS_PER_UNIT = 5
# Ink counts as facing its neighbour within one unit of height, so a round letter cannot
# burrow into the mouth of a C just because their exact rows miss each other.
REACH_UNITS = 1
# Furthest a pair may close up.
MAX_TUCK_UNITS = 3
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


Pairs = dict[tuple[str, str], int]


def kern_pairs(font, names: Iterable[str], metrics: Metrics) -> Pairs:
    """The shift that gives each pair of ``names`` the same gap. Zero shifts are left out."""
    profiles = {name: profile(font[name], metrics) for name in names}
    limit = -MAX_TUCK_UNITS * metrics.unit
    pairs: Pairs = {}
    for left, a in profiles.items():
        facing = _reach(a.right)
        for right, b in profiles.items():
            gap = _gap(facing, a.width, b.left)
            shift = 0 if gap is None else round(max(metrics.gap - gap, limit))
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

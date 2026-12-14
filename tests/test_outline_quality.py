"""Quality gate on the MERGED outlines (what the compiled font actually contains).

Raw recipes overlap freely, so nubs, steps and spikes only show up after the union.
"""

from __future__ import annotations

import math

import pathops
import pytest
from fontTools.pens.recordingPen import RecordingPen

from perfect_font.glyphs import ALL_GLYPHS, REGISTRY
from perfect_font.metrics import Metrics

TOL = 1.0
MIN_EDGE = 12.0  # a shorter straight edge is a visible nub/step, never a design feature

INKED = [g.name for g in ALL_GLYPHS if not g.is_blank]
CAP_BAND = [*"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "zero", "one", "two", "three", "four", "five",
            "six", "seven", "eight", "nine", "question", "exclam", "ampersand", "at",
            "percent", "numbersign"]


@pytest.fixture(params=[Metrics(), Metrics(stroke=80), Metrics(stroke=118),
                        Metrics(ending="flat"), Metrics(ending="upright"),
                        Metrics(stem_corners=False)],
                ids=["regular", "light", "bold", "flat", "upright", "stemless"])
def m(request) -> Metrics:
    return request.param


def merged(name: str, m: Metrics) -> pathops.Path:
    path = pathops.Path()
    REGISTRY[name].recipe(path.getPen(), m)
    path.simplify(fix_winding=True, keep_starting_points=False)
    return path


def straight_edges(path: pathops.Path) -> list[tuple[float, tuple, tuple]]:
    rec = RecordingPen()
    path.draw(rec)
    edges, start, cur = [], None, None
    for op, args in rec.value:
        if op == "moveTo":
            start = cur = args[0]
        elif op == "lineTo":
            edges.append((math.dist(cur, args[0]), cur, args[0]))
            cur = args[0]
        elif op == "closePath":
            edges.append((math.dist(cur, start), cur, start))
        else:
            cur = args[-1]
    return edges


def bends(path: pathops.Path) -> dict[tuple, float]:
    """How many degrees the outline turns at each of its points."""
    rec, turns, legs = RecordingPen(), {}, []
    path.draw(rec)
    for op, args in rec.value:
        if op == "moveTo":
            legs, cur = [], args[0]
            continue
        chain = [cur, *(args or (legs[0][0],))]
        steps = [(a, b) for a, b in zip(chain, chain[1:]) if math.dist(a, b) > 0.01]
        if steps:
            legs.append((chain[0], steps[0], steps[-1], chain[-1]))
        cur = chain[-1]
        if op == "closePath":
            for before, after in zip([legs[-1], *legs], legs):
                a, b = (math.atan2(q[1] - p[1], q[0] - p[0]) for p, q in (before[2], after[1]))
                turns[after[0]] = abs(math.degrees((b - a + math.pi) % (2 * math.pi) - math.pi))
    return turns


@pytest.mark.parametrize("name", INKED)
def test_no_nubs_or_steps(name, m):
    """A short edge is a nub when it has a corner. One that runs smoothly into curves at both
    ends (the 0.05-unit straight of 3 and ?) is not visible."""
    path = merged(name, m)
    turn = bends(path)
    bad = [(round(d, 1), a, b) for d, a, b in straight_edges(path)
           if 0.5 < d < MIN_EDGE and max(turn[a], turn[b]) > 1]
    assert not bad, f"{name} has stray micro-edges: {bad}"


def test_nub_check_still_catches_a_real_nub():
    """A 5-unit step on a bar has corners, so it must be reported."""
    path = pathops.Path()
    pen = path.getPen()
    points = [(0, 0), (300, 0), (300, 100), (150, 100), (150, 105), (0, 105)]
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()
    short = [(a, b) for d, a, b in straight_edges(path) if 0.5 < d < MIN_EDGE]
    assert short and all(bends(path)[a] > 80 for a, _b in short)


@pytest.mark.parametrize("name", CAP_BAND)
def test_cap_band_glyphs_fill_baseline_to_cap(name, m):
    _x0, y0, _x1, y1 = merged(name, m).bounds
    assert abs(y0) < TOL, f"{name} bottom {y0:.1f} is off the baseline"
    assert abs(y1 - m.cap_height) < TOL, f"{name} top {y1:.1f} is off the cap line"


@pytest.mark.parametrize("name", ["quotesingle", "quotedbl"])
def test_quotes_hang_from_cap(name, m):
    assert abs(merged(name, m).bounds[3] - m.cap_height) < TOL


@pytest.mark.parametrize("name", ["C", "G", "O", "c", "e", "o"])
def test_round_glyphs_stay_inside_their_circle(name, m):
    """Crossbars of e and G must not poke past the circle's right-hand edge. Only the
    Flat alternative leaves the circle, and then just for endings inside the circle's box."""
    d = m.cap_height if name.isupper() else m.x_height
    r = d / 2
    rec = RecordingPen()
    merged(name, m).draw(rec)
    for op, args in rec.value:
        if args:
            px, py = args[-1]
            if m.ending == "flat" and name in "cCeG" and px > r and abs(py - r) > m.half_stroke + TOL:
                assert px <= d + TOL and -TOL <= py <= d + TOL
                continue
            assert math.hypot(px - r, py - r) <= r + TOL, f"{name} pokes out at {args[-1]}"


def test_nine_is_six_rotated(m):
    six, nine = merged("six", m), merged("nine", m)
    assert abs(six.area) == pytest.approx(abs(nine.area), rel=1e-3)
    sx0, _, sx1, _ = six.bounds
    both = pathops.Path()
    pen = both.getPen()
    six.draw(pen)
    rot = RecordingPen()
    nine.draw(rot)
    for op, args in rot.value:
        getattr(pen, op)(*[(sx0 + sx1 - x, m.cap_height - y) for x, y in args])
    both.simplify(fix_winding=True)
    assert abs(both.area) == pytest.approx(abs(six.area), rel=5e-3)


@pytest.mark.parametrize("name", ["percent", "numbersign"])
def test_symbol_counters_stay_open(name):
    """Enclosed white space must be at least a stroke wide, or it clogs at text size."""
    m = Metrics()
    holes = [c for c in merged(name, m).contours]
    sizes = [min(c.bounds[2] - c.bounds[0], c.bounds[3] - c.bounds[1]) for c in holes]
    assert min(sizes) >= m.stroke, f"{name} smallest counter/contour is {min(sizes):.0f}"

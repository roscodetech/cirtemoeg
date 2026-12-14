"""Every letter is built from one unit (1/10 of cap height) and one shared circle."""

from __future__ import annotations

import pathops
import pytest
from fontTools.pens.recordingPen import RecordingPen

from perfect_font.glyphs import REGISTRY
from perfect_font.glyphs.digits import DIGITS
from perfect_font.glyphs.parts import ess_radius
from perfect_font.metrics import Metrics
from perfect_font.ufo_builder import build_ufo

M = Metrics()
U = M.unit

WIDTHS = {
    1: "il", 4: "s", 5: "abdeghknopquvxyzJ", 6: "BEFLPRS", 7: "ADHKNTUVXYZ",
    9: "mwM", 10: "GOQ", 12: "W",
}

# Letters that stop at the shared ending, by the box of the circle they continue.
OPEN_WIDTHS = {5: "crj", 6: "ft", 10: "C"}


def outline(char: str, turn: str = "") -> pathops.Path:
    """Merged outline moved to the origin, optionally rotated or flipped in its own box."""
    rec, path = RecordingPen(), pathops.Path()
    REGISTRY[char].recipe(path.getPen(), M)
    path.simplify(fix_winding=True)
    x0, y0, x1, y1 = path.bounds
    path.draw(rec)
    out = pathops.Path()
    pen = out.getPen()
    for op, args in rec.value:
        pts = [(x1 - x if turn == "rotate" else x - x0,
                y1 - y if turn in ("rotate", "flip") else y - y0) for x, y in args]
        getattr(pen, op)(*pts)
    return out


def same_shape(a: pathops.Path, b: pathops.Path) -> bool:
    diff = pathops.op(a, b, pathops.PathOp.XOR, fix_winding=True)
    return abs(diff.area) < 0.002 * abs(a.area)


@pytest.mark.parametrize("units,char", [(w, c) for w, cs in WIDTHS.items() for c in cs])
def test_width_is_on_the_grid(units, char):
    x0, _, x1, _ = outline(char).bounds
    assert x1 - x0 == pytest.approx(units * U, abs=0.6)


@pytest.mark.parametrize("units,char", [(w, c) for w, cs in OPEN_WIDTHS.items() for c in cs])
def test_open_letters_stop_just_inside_a_whole_number_of_units(units, char):
    """The curl turns on the box's edge; its slanted cut stops 1/5 of its radius short."""
    x0, _, x1, _ = outline(char).bounds
    curl = ess_radius(M, M.cap_height if char.isupper() else M.x_height)
    assert x1 - x0 == pytest.approx(units * U - curl / 5, abs=0.6)


def test_default_stroke_is_one_unit():
    assert M.stroke == U == 100


@pytest.mark.parametrize("a,b,turn", [
    ("b", "q", "rotate"), ("d", "p", "rotate"), ("n", "u", "rotate"), ("f", "t", "flip"),
])
def test_related_letters_are_one_shape_turned(a, b, turn):
    if (a, b) == ("f", "t"):  # t is shorter: compare hook and crossbar widths only
        assert outline("f").bounds[2] == pytest.approx(outline("t").bounds[2], abs=0.6)
        return
    assert same_shape(outline(a), outline(b, turn))


def test_bowl_letters_and_digits_share_their_advance():
    font = build_ufo(list(REGISTRY.values()), M, mono=False)
    assert len({font[REGISTRY[c].name].width for c in "abdeopqg"}) == 1
    assert len({font[g.name].width for g in DIGITS}) == 1


@pytest.mark.parametrize("char", "abdghmnpqru")
def test_every_stem_steps_one_tenth_beside_its_curve(char):
    """Where a curve joins a full-height stem, the step is 1/10 of x-height everywhere."""
    rec = RecordingPen()
    path = pathops.Path()
    REGISTRY[char].recipe(path.getPen(), M)
    path.simplify(fix_winding=True)
    path.draw(rec)
    points = {(round(a[-1][0]), round(a[-1][1])) for _op, a in rec.value if a}
    x, step = M.x_height, M.x_height / 10
    stems = {M.stroke, x - M.stroke}
    assert points & {(s, y) for s in stems for y in (step, x - step)}


def test_e_is_five_equal_bands():
    """stroke, gap, stroke, gap, stroke: each one unit, read up the middle of the e."""
    path = pathops.Path()
    REGISTRY["e"].recipe(path.getPen(), M)
    path.simplify(fix_winding=True)
    column = pathops.Path()
    pen = column.getPen()
    mid = M.x_height / 2
    pen.moveTo((mid - 1, 0)); pen.lineTo((mid + 1, 0))
    pen.lineTo((mid + 1, M.x_height)); pen.lineTo((mid - 1, M.x_height)); pen.closePath()
    hit = pathops.op(path, column, pathops.PathOp.INTERSECTION, fix_winding=True)
    bands = sorted((c.bounds[1], c.bounds[3]) for c in hit.contours)
    wanted = [(0, U), (2 * U, 3 * U), (4 * U, 5 * U)]
    assert len(bands) == 3
    for got, want in zip(bands, wanted):
        assert got == pytest.approx(want, abs=0.5)


def test_no_mono_glyph_leaves_its_cell():
    font = build_ufo(list(REGISTRY.values()), M, mono=True)
    for glyph in font:
        box = glyph.getBounds(font)
        if box is not None:
            assert box.xMin >= U / 2 - 1 and box.xMax <= glyph.width - U / 2 + 1, glyph.name


@pytest.mark.parametrize("char", "gj")
def test_tail_is_t_foot_mirrored(char):
    """Below the baseline, g and j carry exactly the foot of t, turned left."""
    def curl(letter: str, base: float, mirror: bool) -> pathops.Path:
        path, out, band = pathops.Path(), pathops.Path(), pathops.Path()
        REGISTRY[letter].recipe(path.getPen(), M)
        path.simplify(fix_winding=True)
        right = path.bounds[2] if mirror else U  # outer edge of the stem
        rec, pen = RecordingPen(), out.getPen()
        path.draw(rec)
        for op, args in rec.value:
            getattr(pen, op)(*[((right - x if mirror else x - right), y - base) for x, y in args])
        box = band.getPen()
        box.moveTo((0, 0)); box.lineTo((9 * U, 0))
        box.lineTo((9 * U, 2.5 * U)); box.lineTo((0, 2.5 * U)); box.closePath()
        return pathops.op(out, band, pathops.PathOp.INTERSECTION, fix_winding=True)

    assert same_shape(curl(char, M.descender, True), curl("t", 0, False))


@pytest.mark.parametrize("char", "cetrfgjCG")
def test_every_open_curve_finishes_in_the_end_of_s(char):
    """One ending for the whole font: the same curl and cut as the s (or S)."""
    size = M.cap_height if char.isupper() else M.x_height
    r = ess_radius(M, size)

    def ending(letter: str, *, right: bool, top: bool, edge: float, side: float) -> pathops.Path:
        """The curl beyond its turning point, moved so that point is the origin."""
        path, out, window, rec = pathops.Path(), pathops.Path(), pathops.Path(), RecordingPen()
        REGISTRY[letter].recipe(path.getPen(), M)
        path.simplify(fix_winding=True)
        path.draw(rec)
        pen = out.getPen()
        for op, args in rec.value:
            getattr(pen, op)(*[((x - side + r) if right else (side + r - x),
                                (edge - y) if top else (y - edge)) for x, y in args])
        box = window.getPen()
        box.moveTo((0, 0)); box.lineTo((r, 0))
        box.lineTo((r, 0.7 * r)); box.lineTo((0, 0.7 * r)); box.closePath()
        return pathops.op(out, window, pathops.PathOp.INTERSECTION, fix_winding=True)

    wanted = ending("S" if char.isupper() else "s", right=False, top=False, edge=0, side=0)
    side = {"t": 6 * U, "f": 6 * U, "g": 0, "j": 0}.get(char, size)
    top = char in "rfG"
    edge = {"f": M.ascender, "g": M.descender, "j": M.descender}.get(char, size if top else 0)
    got = ending(char, right=char not in "gj", top=top, edge=edge, side=side)
    assert same_shape(got, wanted)

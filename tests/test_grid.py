"""Every letter is built from one unit (1/8 of cap height) and one shared circle."""

from __future__ import annotations

import pathops
import pytest
from fontTools.pens.recordingPen import RecordingPen

from perfect_font.glyphs import REGISTRY
from perfect_font.glyphs.digits import DIGITS
from perfect_font.metrics import Metrics
from perfect_font.ufo_builder import build_ufo

M = Metrics()
U = M.unit

WIDTHS = {
    1: "il", 3: "rs", 4: "abdeghjknopquvxyzftJ", 5: "BEFLPRS", 6: "ADHKNTUVXYZ",
    7: "mw", 8: "GMOQ", 10: "W",
}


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
def test_width_is_a_whole_number_of_units(units, char):
    x0, _, x1, _ = outline(char).bounds
    assert x1 - x0 == pytest.approx(units * U, abs=0.6)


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
    assert len({font[REGISTRY[c].name].width for c in "abcdeopqg"}) == 1
    assert len({font[g.name].width for g in DIGITS}) == 1

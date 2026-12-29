"""Every letter is built from one unit (1/10 of cap height) and one shared circle."""

from __future__ import annotations

import unicodedata

import pathops
import pytest
from fontTools.pens.recordingPen import RecordingPen

from perfect_font.glyphs import ALL_GLYPHS, REGISTRY
from perfect_font.glyphs.digits import DIGITS
from perfect_font.glyphs.marks import ACCENTED
from perfect_font.glyphs.parts import ess_radius
from perfect_font.metrics import ENDINGS, Metrics
from perfect_font.pens import draw_polygon
from perfect_font.ufo_builder import build_ufo

M = Metrics()
FLAT = Metrics(ending="flat")
STEMLESS = Metrics(stem_corners=False)
U = M.unit

WIDTHS = {
    1: "il", 3.5: "s", 5: "abdeghknopquvxyz", 6: "BEFLPRS", 7: "ADHKNTUVXYZ",
    9: "mwM", 10: "GOQ", 12: "W",
}

# Letters that stop at the shared ending: 1/5 of the radius short of the full circle.
OPEN_WIDTHS = {4.5: "crjJ", 5.5: "ft", 9: "C"}


def outline(char: str, turn: str = "", m: Metrics = M) -> pathops.Path:
    """Merged outline moved to the origin, optionally rotated or flipped in its own box."""
    rec, path = RecordingPen(), pathops.Path()
    REGISTRY[char].recipe(path.getPen(), m)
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
def test_open_letters_end_on_whole_or_half_units(units, char):
    x0, _, x1, _ = outline(char).bounds
    assert x1 - x0 == pytest.approx(units * U, abs=0.6)


@pytest.mark.parametrize("open_,closed", [("c", "o"), ("C", "O")])
def test_c_is_an_incomplete_o(open_, closed):
    """Nothing straightened: every bit of c lies on o's ring, and only the mouth is missing."""
    extra = pathops.op(outline(open_), outline(closed), pathops.PathOp.DIFFERENCE, fix_winding=True)
    assert abs(extra.area) < 0.002 * abs(outline(closed).area)


def test_e_is_c_with_a_bar():
    """Below the bar e and c are the same shape."""
    def below_bar(char: str) -> pathops.Path:
        band = pathops.Path()
        pen = band.getPen()
        pen.moveTo((0, 0)); pen.lineTo((5 * U, 0))
        pen.lineTo((5 * U, 1.9 * U)); pen.lineTo((0, 1.9 * U)); pen.closePath()
        return pathops.op(outline(char), band, pathops.PathOp.INTERSECTION, fix_winding=True)

    assert same_shape(below_bar("e"), below_bar("c"))


@pytest.mark.parametrize("char", "sSBPR")
def test_stacked_circles_get_half_a_unit_of_flat(char):
    """Letters made of two stacked circles are one circle plus half a unit wide, all alike."""
    height = M.x_height if char == "s" else M.cap_height
    x0, _, x1, _ = outline(char).bounds
    assert x1 - x0 == pytest.approx(2 * ess_radius(M, height) + U / 2, abs=0.6)


def _on_half_units(value: float) -> bool:
    return abs(value / 50 - round(value / 50)) < 0.004


# A tilde is two arcs of the 3-4-5 cut, which makes it 4 wide but 1.8 tall; an ogonek's tip
# stops 1.2 units right of the foot it hangs from.
OFF_GRID_MARKS = ("tilde", "ogonek")


@pytest.mark.parametrize("name", [g.name for g in ALL_GLYPHS
                                  if not g.is_blank and not g.name.endswith(OFF_GRID_MARKS)])
def test_every_character_fits_a_whole_or_half_unit_box(name):
    path = pathops.Path()
    REGISTRY[name].recipe(path.getPen(), M)
    path.simplify(fix_winding=True)
    x0, y0, x1, y1 = path.bounds
    for side, value in (("width", x1 - x0), ("bottom", y0), ("top", y1)):
        assert _on_half_units(value), f"{name} {side} is {value / U:.3f} units"


@pytest.mark.parametrize("name,units", [("three", 5), ("question", 5), ("five", 6)])
def test_open_figures_have_whole_widths(name, units):
    x0, _, x1, _ = outline(name).bounds
    assert x1 - x0 == pytest.approx(units * U, abs=0.2)


@pytest.mark.parametrize("mono,units", [(False, 8), (True, 7)])
def test_ampersand_leg_reaches_the_baseline_corner(mono, units):
    """A real &: its leg stands on the baseline past the bowl, its arm is an x-height stem."""
    glyph, path = REGISTRY["ampersand"], pathops.Path()
    (glyph.mono_recipe if mono else glyph.recipe)(path.getPen(), M)
    path.simplify(fix_winding=True)
    assert path.bounds == pytest.approx((0, 0, units * U, M.cap_height), abs=0.2)
    points = [p for _, pts in path.segments for p in pts]
    assert any(p == pytest.approx((units * U, 0), abs=0.2) for p in points)
    assert any(p == pytest.approx((6 * U, M.x_height), abs=0.2) for p in points)


@pytest.mark.parametrize("char", "IilJj")
def test_mono_narrow_letters_fill_their_cell(char):
    """No letter in Mono may be a lone 1-unit stem adrift in an 8-unit cell."""
    font = build_ufo(list(REGISTRY.values()), M, mono=True)
    box = font[char].getBounds(font)
    assert box.xMax - box.xMin >= 4.4 * U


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


@pytest.mark.parametrize("char", "abdgmnpqru")
def test_stemless_letters_only_lose_their_corners(char):
    """Nothing is added or moved: the only change is the corner, and the box stays."""
    normal, bare = outline(char), outline(char, m=STEMLESS)
    assert bare.bounds == pytest.approx(normal.bounds, abs=0.6)
    added = pathops.op(bare, normal, pathops.PathOp.DIFFERENCE, fix_winding=True)
    lost = pathops.op(normal, bare, pathops.PathOp.DIFFERENCE, fix_winding=True)
    assert abs(added.area) < 1 and abs(lost.area) > 0.1 * U * U


def test_stemless_changes_no_other_glyph():
    for name, glyph in REGISTRY.items():
        plain = unicodedata.normalize("NFD", chr(glyph.unicode))[0] if glyph.unicode else name
        # ae stands on a's stem; mu is u, dcroat is d and thorn is p with something added
        if plain not in "abdgmnpqru\u00e6\u00b5\u0111" and not glyph.is_blank:
            assert same_shape(outline(name), outline(name, m=STEMLESS)), name


@pytest.mark.parametrize("a,b", [("b", "q"), ("d", "p"), ("n", "u")])
def test_stemless_letters_are_still_one_shape_turned(a, b):
    assert same_shape(outline(a, m=STEMLESS), outline(b, "rotate", STEMLESS))


def test_stemless_a_is_not_an_o():
    assert not same_shape(outline("a", m=STEMLESS), outline("o"))


def _bands(path: pathops.Path, x: float) -> list[tuple[float, float]]:
    """Bottom and top of every piece of ink in a thin column at ``x``, from the bottom up."""
    column = pathops.Path()
    draw_polygon(column.getPen(), [(x - 0.5, -600), (x + 0.5, -600), (x + 0.5, 1100), (x - 0.5, 1100)])
    hit = pathops.op(path, column, pathops.PathOp.INTERSECTION, fix_winding=True)
    return sorted((c.bounds[1], c.bounds[3]) for c in hit.contours)


@pytest.mark.parametrize("ending", ENDINGS)
@pytest.mark.parametrize("stroke", [80, 100, 120])
@pytest.mark.parametrize("name", ["e", "eacute", "oe", "ae"])
def test_bar_of_e_leaves_equal_openings(name, stroke, ending):
    """The mouth under the bar, at its narrowest, is as high as the hole above the bar, and the
    bar is exactly as thick as every other stroke."""
    m = Metrics(ending=ending, stroke=stroke)
    path = pathops.Path()
    REGISTRY[name].recipe(path.getPen(), m)
    path.simplify(fix_winding=True)
    centre = m.x_height / 2 + (m.x_height - m.stroke if name in ("oe", "ae") else 0)
    base, bar, top = _bands(path, centre)[:3]
    assert bar[1] - bar[0] == pytest.approx(stroke, abs=0.6)
    hole = top[0] - bar[1]
    # the highest ink under the bar, anywhere in the right half, is the corner of the cut
    mouth = min(b[1][0] - b[0][1] for b in
                (_bands(path, centre + dx) for dx in range(0, m.x_height // 2 - 5, 2)) if len(b) >= 2
                and b[0][1] < bar[0])
    assert hole == pytest.approx(mouth, abs=2)


@pytest.mark.parametrize("ending", ENDINGS)
@pytest.mark.parametrize("char", "gj")
def test_top_of_f_is_the_tail_of_g_and_j_turned_round(char, ending):
    """One curve: at the top of f, and turned half a circle at the bottom of g and j."""
    m, size = Metrics(ending=ending), 2.5 * U

    def curl(letter: str, turn: str, stem: float) -> pathops.Path:
        """The top 2.5 units of the letter, right of its stem, moved down to the baseline."""
        path, moved, rec = outline(letter, turn, m), pathops.Path(), RecordingPen()
        path.draw(rec)
        pen = moved.getPen()
        for op, args in rec.value:
            getattr(pen, op)(*[(x, y - path.bounds[3] + size) for x, y in args])
        return _window(moved, U, 9 * U, size, dx=stem)

    assert same_shape(curl("f", "", U), curl(char, "rotate", 0))


@pytest.mark.parametrize("name", ["oe", "ae"])
def test_mono_oe_and_ae_follow_the_bar_of_e(name):
    """The narrower Mono drawings keep equal openings too."""
    path = pathops.Path()
    REGISTRY[name].mono_recipe(path.getPen(), M)
    path.simplify(fix_winding=True)
    centre = path.bounds[2] - 2 * U  # the right-hand stadium is 4 units wide
    base, bar, top = _bands(path, centre)
    mouth = min(b[1][0] - b[0][1] for b in
                (_bands(path, centre + dx) for dx in range(0, 195, 2)) if len(b) >= 2
                and b[0][1] < bar[0])
    assert bar[1] - bar[0] == pytest.approx(U, abs=0.6)
    assert top[0] - bar[1] == pytest.approx(mouth, abs=2)


def test_no_mono_glyph_leaves_its_cell():
    font = build_ufo(list(REGISTRY.values()), M, mono=True)
    for glyph in font:
        box = glyph.getBounds(font)
        if box is not None and glyph.name != "underscore":  # underscores join on purpose
            # the letter keeps its place in the cell, so its accent may use half the margin
            margin = U / 4 if glyph.name in {g.name for g in ACCENTED} else U / 2
            assert box.xMin >= margin - 1 and box.xMax <= glyph.width - margin + 1, glyph.name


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
def test_flat_alternative_finishes_every_open_curve_like_s(char):
    """The Flat font has one ending throughout: the same curl and cut as the s (or S)."""
    size = M.cap_height if char.isupper() else M.x_height
    r = ess_radius(M, size)

    def ending(letter: str, *, right: bool, top: bool, edge: float, side: float) -> pathops.Path:
        """The curl beyond its turning point, moved so that point is the origin."""
        path, out, window, rec = pathops.Path(), pathops.Path(), pathops.Path(), RecordingPen()
        REGISTRY[letter].recipe(path.getPen(), FLAT)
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


def _window(path: pathops.Path, x0: float, x1: float, y1: float, dx: float = 0) -> pathops.Path:
    """The part of ``path`` between x0 and x1, up to y1, moved left by dx."""
    moved, box, rec = pathops.Path(), pathops.Path(), RecordingPen()
    path.draw(rec)
    pen = moved.getPen()
    for op, args in rec.value:
        getattr(pen, op)(*[(x - dx, y) for x, y in args])
    pen = box.getPen()
    pen.moveTo((x0, 0)); pen.lineTo((x1, 0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return pathops.op(moved, box, pathops.PathOp.INTERSECTION, fix_winding=True)


@pytest.mark.parametrize("ending", ENDINGS)
def test_foot_of_t_is_the_top_of_r_turned_over(ending):
    """Bottom of t, top of r and top of f are one shape. r's stem adds its corner, as on n;
    in Stemless the match includes the stem."""
    r = M.x_height / 2
    for corners, left in ((True, U), (False, 0)):
        m = Metrics(ending=ending, stem_corners=corners)
        loop = _window(outline("t", m=m), left, 9 * U, r, dx=U)
        assert same_shape(loop, _window(outline("r", "flip", m), left, 9 * U, r))
        assert same_shape(loop, _window(outline("f", "flip", m), left, 9 * U, r, dx=U))


def test_upright_endings_are_vertical():
    """Every open curve of the Upright font has a vertical end, and none is slanted."""
    m = Metrics(ending="upright")
    for char in "cerftgjsCGSJ23569?":
        rec = RecordingPen()
        path = pathops.Path()
        name = {"2": "two", "3": "three", "5": "five", "6": "six", "9": "nine",
                "?": "question"}.get(char, char)
        REGISTRY[name].recipe(path.getPen(), m)
        path.simplify(fix_winding=True)
        path.draw(rec)
        ends, cur, start = [], None, None
        for op, args in rec.value:
            here = args[-1] if args else start
            if op == "moveTo":
                start = here
            elif op in ("lineTo", "closePath"):
                ends.append((abs(here[0] - cur[0]), abs(here[1] - cur[1])))
            cur = here
        assert any(dx < 0.5 and U < dy < 1.4 * U for dx, dy in ends), char
        if char not in "2":  # its spine is a diagonal
            assert not any(dx > 0.5 and dy > 0.5 for dx, dy in ends), char

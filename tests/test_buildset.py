"""Compile smoke test: the full font compiles to valid .otf/.ttf (slow)."""

from __future__ import annotations

import pytest
from fontTools.ttLib import TTFont

from perfect_font.compile import TTF_GRID_SCALE, compile_font
from perfect_font.glyphs import ALL_GLYPHS
from perfect_font.glyphs.base import DIAGONAL, FLAT, NARROW, ROUND
from perfect_font.metrics import Metrics
from perfect_font.ufo_builder import build_ufo


@pytest.mark.compile
@pytest.mark.parametrize("mono", [False, True])
def test_full_font_compiles_and_is_valid(tmp_path, mono):
    m = Metrics()
    font = build_ufo(ALL_GLYPHS, m, mono=mono)
    paths = compile_font(font, tmp_path, stem="probe")
    assert {p.suffix for p in paths} == {".otf", ".ttf"}

    for p in paths:
        tt = TTFont(p)
        grid = TTF_GRID_SCALE if p.suffix == ".ttf" else 1
        assert tt["head"].unitsPerEm == m.upm * grid
        assert tt["hhea"].ascent == m.cap_height * grid
        assert tt["hhea"].descent == m.descender * grid
        cmap = tt.getBestCmap()
        for ch in "AaZz0o .?":
            assert ord(ch) in cmap, f"{ch!r} missing from cmap in {p.name}"
        assert tt["OS/2"].sxHeight * 2 == pytest.approx(tt["OS/2"].sCapHeight, abs=2)


@pytest.mark.compile
def test_otf_and_ttf_have_identical_proportions(tmp_path):
    font = build_ufo(ALL_GLYPHS, Metrics(), mono=False)
    by_ext = {p.suffix: TTFont(p) for p in compile_font(font, tmp_path, stem="probe")}
    otf, ttf = by_ext[".otf"], by_ext[".ttf"]
    for name, (advance, lsb) in otf["hmtx"].metrics.items():
        t_advance, t_lsb = ttf["hmtx"].metrics[name]
        if name == ".notdef":
            continue
        assert t_advance / TTF_GRID_SCALE == pytest.approx(advance, abs=1), name
        assert t_lsb / TTF_GRID_SCALE == pytest.approx(lsb, abs=1), name


@pytest.mark.compile
def test_side_gaps_are_measured_from_ink(tmp_path):
    """Every Sans glyph's visible ink starts exactly one sidebearing in."""
    m = Metrics()
    (otf_path,) = compile_font(build_ufo(ALL_GLYPHS, m, mono=False), tmp_path,
                               stem="probe", formats=("otf",))
    metrics = TTFont(otf_path)["hmtx"].metrics
    side = {FLAT: m.side_flat, ROUND: m.side_round, NARROW: m.side_narrow,
            DIAGONAL: m.side_diagonal}
    for gdef in ALL_GLYPHS:
        if not gdef.is_blank and gdef.box is None:
            assert metrics[gdef.name][1] == pytest.approx(side[gdef.spacing], abs=1), gdef.name

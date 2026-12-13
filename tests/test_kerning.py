"""One rule: every pair of letters has the same gap between its nearest ink."""

from __future__ import annotations

import string

import pytest
from fontTools.ttLib import TTFont

from perfect_font.compile import TTF_GRID_SCALE, compile_font
from perfect_font.glyphs import ALL_GLYPHS, REGISTRY
from perfect_font.kerning import MAX_TUCK_UNITS, nearest_gap, profile
from perfect_font.metrics import Metrics
from perfect_font.proof import pen_positions
from perfect_font.ufo_builder import build_ufo

M = Metrics()
LETTERS = string.ascii_letters


@pytest.fixture(scope="module")
def sans():
    return build_ufo(ALL_GLYPHS, M, mono=False)


@pytest.fixture(scope="module")
def profiles(sans):
    return {c: profile(sans[REGISTRY[c].name], M) for c in LETTERS}


def _shift(sans, a: str, b: str) -> float:
    return sans.kerning.get((REGISTRY[a].name, REGISTRY[b].name), 0)


def test_every_letter_pair_has_the_same_gap(sans, profiles):
    for a in LETTERS:
        for b in LETTERS:
            gap, shift = nearest_gap(profiles[a], profiles[b]), _shift(sans, a, b)
            if gap is None or shift == -MAX_TUCK_UNITS * M.unit:  # nothing facing / at the limit
                continue
            assert gap + shift == pytest.approx(M.gap, abs=1), a + b


def test_alphabet_order_has_no_exceptions(sans, profiles):
    for row in (string.ascii_uppercase, string.ascii_lowercase):
        for a, b in zip(row, row[1:]):
            gap = nearest_gap(profiles[a], profiles[b]) + _shift(sans, a, b)
            assert gap == pytest.approx(M.gap, abs=1), a + b


def test_j_tail_never_runs_under_the_letter_before_it(sans, profiles):
    for a in LETTERS:
        a_ink = max(profiles[a].right.values())
        j_tail = profiles[a].width + min(profiles["j"].left.values()) + _shift(sans, a, "j")
        if a not in "FLPTVWYfr":  # these deliberately overhang or tuck
            assert j_tail >= a_ink - 1, a


def test_mono_has_no_kerning():
    assert not build_ufo(ALL_GLYPHS, M, mono=True).kerning


@pytest.mark.compile
def test_ttf_kerning_is_scaled_with_its_grid(tmp_path, sans):
    (path,) = compile_font(sans, tmp_path, stem="probe", formats=("ttf",))
    font = TTFont(path)
    table = font["kern"].kernTables[0].kernTable
    assert "GPOS" in font
    assert table["A", "V"] == sans.kerning["A", "V"] * TTF_GRID_SCALE
    a_width = sans["A"].width + sans.kerning["A", "V"]
    assert pen_positions(path, "AV", M.upm) == pytest.approx([0, a_width])  # proof shows it

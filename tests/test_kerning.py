"""One rule: every pair of letters shows about the same white between its shapes."""

from __future__ import annotations

import statistics
import string

import pytest
from fontTools.ttLib import TTFont

from perfect_font.compile import TTF_GRID_SCALE, compile_font
from perfect_font.glyphs import ALL_GLYPHS, REGISTRY
from perfect_font.kerning import MAX_TUCK_UNITS, MIN_GAP_UNITS, WHITE_UNITS, nearest_gap, profile, white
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


def _white(sans, profiles, a: str, b: str) -> float:
    capitals = a.isupper() and b.isupper()
    return (white(profiles[a], profiles[b], M, capitals=capitals) + _shift(sans, a, b)) / M.unit


def _nearest(sans, profiles, a: str, b: str) -> float:
    return (nearest_gap(profiles[a], profiles[b]) + _shift(sans, a, b)) / M.unit


def test_letters_look_evenly_spaced(sans, profiles):
    """Measured as white, the pairs vary at most half as much as with equal nearest ink."""
    now, before = [], []
    for a in LETTERS:
        for b in LETTERS:
            gap = nearest_gap(profiles[a], profiles[b])
            if gap is None:
                continue
            now.append(_white(sans, profiles, a, b))
            old = max(M.gap - gap, -MAX_TUCK_UNITS * M.unit)
            before.append(now[-1] + (old - _shift(sans, a, b)) / M.unit)
    assert statistics.pstdev(now) < statistics.pstdev(before) / 2
    assert statistics.mean(now) == pytest.approx(WHITE_UNITS, abs=0.15)


def test_no_two_letters_come_too_close(sans, profiles):
    for a in LETTERS:
        for b in LETTERS:
            if nearest_gap(profiles[a], profiles[b]) is not None:
                assert _nearest(sans, profiles, a, b) >= MIN_GAP_UNITS - 0.01, a + b


def test_round_letters_sit_closer_than_stems(sans, profiles):
    """What Roscoe saw in HealthTech: e-c and e-a looked wide, h-T looked tight."""
    stems = _nearest(sans, profiles, "h", "l")
    for pair in ("ec", "ea", "oe", "co"):
        assert _nearest(sans, profiles, *pair) < stems - 0.5, pair
    assert _nearest(sans, profiles, "W", "A") > 1.5
    assert _nearest(sans, profiles, "h", "T") > 1.5


@pytest.mark.parametrize("pair", ["fo", "fi", "al"])
def test_open_and_straight_pairs_do_not_drift_apart(sans, profiles, pair):
    """The first drafts left these visibly loose."""
    assert _nearest(sans, profiles, *pair) <= 2.5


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

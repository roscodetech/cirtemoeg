"""Coverage, accents and spacing of the extended character set."""

from __future__ import annotations

import unicodedata

import pytest
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from perfect_font.compile import compile_font
from perfect_font.glyphs import ALL_GLYPHS, REGISTRY, unicodes
from perfect_font.glyphs.marks import ABOVE, ACCENTED
from perfect_font.kerning import pair_shift, profile
from perfect_font.metrics import Metrics
from perfect_font.proof import kerning_between
from perfect_font.ufo_builder import build_ufo

M = Metrics()
LANGUAGES = {
    "ASCII": "".join(map(chr, range(0x20, 0x7F))),
    "Afrikaans": "\u00ea\u00eb\u00ef\u00ee\u00f4\u00fb\u00e1\u00e9\u00ed\u00f3\u00fa",
    "French": "\u00e0\u00e2\u00e6\u00e7\u00e9\u00e8\u00ea\u00eb\u00ee\u00ef\u00f4\u0153\u00f9\u00fb\u00fc\u00ff\u00ab\u00bb",
    "German": "\u00e4\u00f6\u00fc\u00df\u00c4\u00d6\u00dc\u201e\u201c",
    "Spanish and Portuguese": "\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc\u00bf\u00a1\u00e3\u00f5\u00e7\u00e2\u00ea\u00f4",
    "Nordic": "\u00e5\u00e4\u00f6\u00e6\u00f8\u00f0\u00fe\u00fd\u00c5\u00c4\u00d6\u00c6\u00d8\u00d0\u00de",
    "Polish": "\u0105\u0107\u0119\u0142\u0144\u00f3\u015b\u017a\u017c",
    "Czech and Slovak": "\u010d\u010f\u011b\u0148\u0159\u0161\u0165\u016f\u017e\u013a\u013e\u0155\u00f4",
    "Hungarian": "\u0151\u0171",
    "Romanian": "\u0103\u00e2\u00ee\u0219\u021b",
    "Turkish": "\u011f\u0131\u0130\u015f\u00e7",
    "Baltic": "\u0101\u0113\u0123\u012b\u0137\u013c\u0146\u016b\u0173\u0117\u012f",
    "Punctuation": "\u2013\u2014\u2018\u2019\u201c\u201d\u2026\u2022\u20ac\u00a3",
}


@pytest.mark.parametrize("language", LANGUAGES)
def test_language_is_covered(language):
    have = set(unicodes())
    assert [c for c in LANGUAGES[language] if ord(c) not in have] == []


def _bounds(glyph, mono: bool):
    pen = BoundsPen(None)
    (glyph.mono_recipe if mono and glyph.mono_recipe else glyph.recipe)(pen, M)
    return pen.bounds


@pytest.mark.parametrize("mono", [False, True])
def test_marks_rise_above_the_letter_by_at_most_four_units(mono):
    for glyph in ACCENTED:
        letter, mark = unicodedata.normalize("NFD", chr(glyph.unicode))
        if mark in ABOVE:
            top = _bounds(glyph, mono)[3]
            base = M.x_height if letter in "aceginorsuwyzj" else M.cap_height
            assert base <= top <= base + 4 * M.unit, glyph.name


@pytest.fixture(scope="module")
def ttf(tmp_path_factory):
    font = build_ufo(ALL_GLYPHS, M, mono=False)
    (path,) = compile_font(font, tmp_path_factory.mktemp("f"), stem="p", formats=("ttf",))
    return font, TTFont(path)


def _is_capital(name: str) -> bool:
    return chr(REGISTRY[name].unicode).isupper()


@pytest.mark.compile
def test_accented_letters_keep_the_one_rule_in_the_built_font(ttf):
    font, tt = ttf
    scale = tt["head"].unitsPerEm / M.upm
    sample = [REGISTRY[n] for n in ("T", "V", "o", "l", "eacute", "icircumflex", "dcaron", "Aring",
                                    "Lslash", "aogonek", "AE", "oslash", "idieresis", "Wcircumflex")]
    profiles = {g.name: profile(font[g.name], M) for g in sample}
    for a in profiles:
        for b in profiles:
            capitals = _is_capital(a) and _is_capital(b)
            want = pair_shift(profiles[a], profiles[b], M, capitals=capitals)
            assert kerning_between(tt, a, b) / scale == pytest.approx(want, abs=1.5), (a, b)


@pytest.mark.compile
def test_accents_are_not_clipped_and_line_spacing_is_unchanged(ttf):
    _, tt = ttf
    scale = tt["head"].unitsPerEm / M.upm
    tallest = max(_bounds(g, False)[3] for g in ALL_GLYPHS if not g.is_blank)
    assert tt["OS/2"].usWinAscent >= tallest * scale
    assert tt["hhea"].ascent - tt["hhea"].descent == M.upm * scale
    assert tt["OS/2"].fsSelection & (1 << 7)

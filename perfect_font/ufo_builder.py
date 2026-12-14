"""Assemble a ufoLib2.Font from glyph definitions + metrics + spacing mode."""

from __future__ import annotations

import ufoLib2
from fontTools.misc.transform import Offset
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

from perfect_font import spacing
from perfect_font.glyphs.base import GlyphDef
from perfect_font.kerning import kern_classes, kern_pairs
from perfect_font.metrics import Metrics


def _draw_into(font_glyph, gdef: GlyphDef, metrics: Metrics, *, mono: bool) -> int:
    """Draw a glyph, place it, return its advance width."""
    if gdef.is_blank:
        # Blank glyphs (space) get a fixed advance and no contours.
        return metrics.mono_advance if mono else metrics.cap_height // 2

    recording = RecordingPen()
    recipe = gdef.mono_recipe if mono and gdef.mono_recipe else gdef.recipe
    recipe(recording, metrics)

    bounds_pen = BoundsPen(None)
    recording.replay(bounds_pen)
    if bounds_pen.bounds is None:  # pragma: no cover - defensive
        raise ValueError(f"glyph {gdef.name!r} produced no contours")

    x0, y0, x1, y1 = bounds_pen.bounds
    box = gdef.mono_box if mono else gdef.box
    if box is not None:
        x0, x1 = box(metrics)
    advance, dx = spacing.place(metrics, (x0, y0, x1, y1), mono=mono)
    recording.replay(TransformPen(font_glyph.getPen(), Offset(dx, 0)))
    return advance


def build_ufo(
    glyphdefs: list[GlyphDef],
    metrics: Metrics,
    *,
    mono: bool,
    family_name: str = "Cirtemoeg",
) -> ufoLib2.Font:
    style = "Mono" if mono else "Sans"
    font = ufoLib2.Font()
    info = font.info
    info.unitsPerEm = metrics.upm
    info.familyName = f"{family_name} {style}"
    info.styleName = "Regular"
    info.ascender = metrics.ascender
    info.descender = metrics.descender
    info.capHeight = metrics.cap_height
    info.xHeight = metrics.x_height
    info.openTypeOS2TypoAscender = metrics.cap_height
    info.openTypeOS2TypoDescender = metrics.descender
    info.openTypeOS2TypoLineGap = 0
    # Accents on capitals rise above the line height. Windows clips at the Win values, so they
    # cover the accents; bit 7 tells it to keep taking the line spacing from the Typo values.
    info.openTypeOS2WinAscent = round(metrics.cap_height + 4 * max(metrics.unit, metrics.stroke))
    info.openTypeOS2WinDescent = -metrics.descender
    info.openTypeOS2Selection = [7]
    info.openTypeHheaAscender = metrics.cap_height
    info.openTypeHheaDescender = metrics.descender
    if mono:
        info.postscriptIsFixedPitch = True

    for gdef in glyphdefs:
        glyph = font.newGlyph(gdef.name)
        glyph.width = _draw_into(glyph, gdef, metrics, mono=mono)
        if gdef.unicode is not None:
            glyph.unicodes = [gdef.unicode]

    if not mono:
        letters = {g.name: g.unicode for g in glyphdefs if g.unicode and chr(g.unicode).isalpha()}
        pairs = kern_pairs(font, letters, metrics)
        groups, grouped = kern_classes(pairs, list(letters))
        font.groups.update(groups)
        font.kerning.update(grouped)
        # The plain alphabet is also listed pair by pair, for the old-style kern table.
        plain = {name for name, code in letters.items() if code < 0x80}
        font.kerning.update({p: v for p, v in pairs.items() if plain.issuperset(p)})

    return font

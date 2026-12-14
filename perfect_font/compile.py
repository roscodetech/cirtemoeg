"""Compile a ufoLib2.Font to .otf and/or .ttf via ufo2ft (fontmake's own engine).

We call ufo2ft's compileOTF/compileTTF directly rather than fontmake's
run_from_ufos, because the latter mutates the shared in-memory Font across calls
(it rescaled unitsPerEm when invoked twice for two formats). Overlap removal is
delegated to skia-pathops, so recipes may overlap freely and be merged at compile.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import ufoLib2
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
from ufo2ft import compileOTF, compileTTF


# TrueType stores curves as many short quadratics on an integer grid. At 1000 units/em the
# rounding bends their tangents enough to look faceted at display sizes, so the .ttf is
# written on a finer grid. Proportions are unchanged; .otf cubics do not need it.
TTF_GRID_SCALE = 4

_SCALED_INFO = (
    "unitsPerEm", "ascender", "descender", "capHeight", "xHeight",
    "openTypeOS2TypoAscender", "openTypeOS2TypoDescender", "openTypeOS2TypoLineGap",
    "openTypeHheaAscender", "openTypeHheaDescender",
    "openTypeOS2WinAscent", "openTypeOS2WinDescent",
)


def _on_finer_grid(font: ufoLib2.Font, scale: int) -> ufoLib2.Font:
    """A copy of ``font`` with every dimension multiplied by ``scale``."""
    out = deepcopy(font)
    for field in _SCALED_INFO:
        value = getattr(out.info, field)
        if value is not None:
            setattr(out.info, field, value * scale)
    out.kerning = {pair: value * scale for pair, value in out.kerning.items()}
    for glyph in out:
        glyph.width *= scale
        for contour in glyph:
            for point in contour:
                point.x *= scale
                point.y *= scale
    return out


def _add_legacy_kerning(tt: TTFont, font: ufoLib2.Font) -> None:
    """Repeat the plain alphabet's kerning in a ``kern`` table, for software that only reads
    that. The table cannot hold groups, or anywhere near every accented pair."""
    if not font.kerning:
        return
    table = KernTable_format_0()
    table.coverage = 1  # horizontal
    table.kernTable = {pair: round(value) for pair, value in font.kerning.items()
                       if not pair[0].startswith("public.")}
    tt["kern"] = newTable("kern")
    tt["kern"].version = 0
    tt["kern"].kernTables = [table]


def compile_font(
    font: ufoLib2.Font,
    out_dir: Path,
    *,
    stem: str,
    formats: tuple[str, ...] = ("otf", "ttf"),
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fmt in formats:
        if fmt == "otf":
            tt = compileOTF(font, removeOverlaps=True, overlapsBackend="pathops")
        elif fmt == "ttf":
            fine = _on_finer_grid(font, TTF_GRID_SCALE)
            tt = compileTTF(fine, removeOverlaps=True, overlapsBackend="pathops")
            _add_legacy_kerning(tt, fine)
        else:  # pragma: no cover - defensive
            raise ValueError(f"unsupported format {fmt!r}")
        target = out_dir / f"{stem}.{fmt}"
        tt.save(target)
        written.append(target)
    return written

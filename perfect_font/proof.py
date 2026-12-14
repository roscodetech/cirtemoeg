"""Render a specimen PNG from a compiled font, with metric guide lines."""

from __future__ import annotations

from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from perfect_font.metrics import Metrics

ROWS = [
    "ABCDEFGHIJKLM",
    "NOPQRSTUVWXYZ",
    "abcdefghijklm",
    "nopqrstuvwxyz",
    "0123456789",
    ".,?!:;'\"-()/ Hoxbqg",
    "&@#$%+=* []{}<>|\\_^`~",
    "\u00c0\u00c9\u00ce\u00d5\u00dc\u00c5\u00c7\u0160\u0104\u0118\u0141\u00d8\u00c6\u0152\u00d0\u00de",
    "\u00e0\u00e9\u00ee\u00f5\u00fc\u00e5\u00e7\u0161\u0105\u0119\u0142\u00f8\u00e6\u0153\u00f0\u00fe\u00df",
    "\u201cHi\u201d \u2018a\u2019 \u00abo\u00bb \u2013\u2014\u2026\u2022",
    "\u20ac\u00a3\u00a5\u00a2 \u00a9\u00ae \u00d7\u00f7\u00b1\u2260\u2264\u2265 \u00a1\u00bf\u00b0",
]


def kerning_between(tt: TTFont, left: str, right: str) -> int:
    """The shift the font's GPOS table gives a pair: single pairs first, then groups."""
    if "GPOS" not in tt:
        return 0
    for lookup in tt["GPOS"].table.LookupList.Lookup:
        for table in lookup.SubTable:
            table = getattr(table, "ExtSubTable", table)
            if table.LookupType != 2 or left not in table.Coverage.glyphs:
                continue
            if table.Format == 1:
                records = table.PairSet[table.Coverage.glyphs.index(left)].PairValueRecord
                value = next((r.Value1 for r in records if r.SecondGlyph == right), None)
                if value is None:
                    continue
            else:
                first = table.ClassDef1.classDefs.get(left, 0)
                second = table.ClassDef2.classDefs.get(right, 0)
                value = table.Class1Record[first].Class2Record[second].Value1
            return getattr(value, "XAdvance", 0) or 0
    return 0


def pen_positions(font_path: Path, text: str, size: float) -> list[float]:
    """Where each character starts, kerning included.

    Pillow's basic layout divides kerning by 64 twice, which all but removes it, so the
    proof reads advances and kerning from the font and places every letter itself.
    """
    with TTFont(font_path) as tt:
        names = [tt.getBestCmap().get(ord(ch), ".notdef") for ch in text]
        scale = size / tt["head"].unitsPerEm
        positions, x = [], 0.0
        for name, following in zip(names, [*names[1:], None]):
            positions.append(x * scale)
            x += tt["hmtx"][name][0] + (kerning_between(tt, name, following) if following else 0)
    return positions


def render_proof(
    font_path: Path,
    out_png: Path,
    metrics: Metrics,
    *,
    size: int = 150,
    guides: bool = True,
    rows: list[str] | None = None,
) -> Path:
    if rows is None:
        rows = ROWS
    scale = size / metrics.upm
    cap = metrics.cap_height * scale
    xh = metrics.x_height * scale
    desc = -metrics.descender * scale
    font = ImageFont.truetype(str(font_path), size)

    margin = 60
    line_h = int((metrics.cap_height - metrics.descender) * scale + 60)
    width = 1500
    height = margin * 2 + line_h * len(rows)
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)

    for i, row in enumerate(rows):
        baseline = margin + line_h * i + cap
        if guides:
            for y, color in [
                (baseline, "#cc3333"),
                (baseline - xh, "#3399cc"),
                (baseline - cap, "#33aa55"),
                (baseline + desc, "#bbbbbb"),
            ]:
                d.line([(margin, y), (width - margin, y)], fill=color, width=1)
        for ch, x in zip(row, pen_positions(font_path, row, size)):
            d.text((margin + x, baseline), ch, font=font, fill="black", anchor="ls")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png

"""The declarative glyph data model.

A glyph recipe is a *pure function of Metrics* that draws into a pen using glyph-local
coordinates. It bakes in no sidebearing (the spacing engine normalises placement) and
resolves strict-vs-optical entirely through Metrics, so one recipe serves all four
build variants (proportional/mono x strict/optical).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from perfect_font.metrics import Metrics

# Widest drawing (in units) that fits a monospace cell with air on both sides.
MONO_WIDTH = 7

# A recipe receives (pen, metrics) and draws one glyph.
Recipe = Callable[[object, Metrics], None]

# The horizontal span spacing is measured from, when it differs from the ink.
Box = Callable[[Metrics], tuple[float, float]]

# Spacing classes drive proportional sidebearing selection.
FLAT = "flat"
ROUND = "round"
NARROW = "narrow"
DIAGONAL = "diagonal"


@dataclass(frozen=True)
class GlyphDef:
    name: str
    unicode: int | None
    recipe: Recipe
    spacing: str = FLAT
    is_blank: bool = False  # space: no contours, fixed advance
    # Set when ink is the wrong thing to space by: c fills o's box despite its opening,
    # f's hook and j's tail hang past theirs, digits share one column width.
    box: Box | None = None
    mono_recipe: Recipe | None = None  # narrower drawing for glyphs wider than a mono cell

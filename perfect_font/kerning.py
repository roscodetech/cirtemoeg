"""Kerning pairs, in grid units (1 unit = cap height / 8)."""

from __future__ import annotations

_OPEN_LOWER = "acdegoqs"


def _pairs(lefts: str, rights: str, units: float) -> dict[tuple[str, str], float]:
    return {(left, right): units for left in lefts for right in rights}


KERNING: dict[tuple[str, str], float] = {
    **_pairs("A", "VWY", -1.5),
    **_pairs("VWY", "A", -1.5),
    **_pairs("A", "T", -1),
    **_pairs("T", "A", -1),
    **_pairs("L", "TVWY", -1),
    **_pairs("P", "A", -1),
    **_pairs("T", _OPEN_LOWER, -1.5),
    **_pairs("VWY", _OPEN_LOWER, -0.5),
    # j's tail hangs under its left neighbour; push it clear of other descenders
    **_pairs("gjpqy", "j", 2),
}

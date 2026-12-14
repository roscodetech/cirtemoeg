"""The parametric metrics model.

Every dimension in the font derives from this single dataclass. The user's hard
constraints are encoded as *derived properties* so they cannot drift:

    x_height == cap_height / 2      ("a is half as tall as A")
    ascender == cap_height         ("b is the same height as A")

Overshoot is the *optical-correction seam*: strict geometric purity is the default
(``overshoot_enabled=False`` => every round/pointed extremum sits exactly on its metric
line). Flip ``overshoot_enabled=True`` later and the *same glyph recipes* start
overshooting -- no glyph is ever redrawn.
"""

from __future__ import annotations

from dataclasses import dataclass

# Control-point distance for approximating a quarter circle with one cubic Bezier.
# k = 4/3 * (sqrt(2) - 1). Centralised here so every "true circle" is identical.
KAPPA = 0.5522847498307936

ENDINGS = ("slanted", "upright", "flat")

# Heaviest stroke (fraction of cap height) at which every glyph can still be constructed;
# beyond it the two loops of '&' collide.
MAX_STROKE_RATIO = 0.30


@dataclass(frozen=True)
class Metrics:
    # --- primary free parameters ---
    upm: int = 1500          # units per em: 10 units up + 5 down
    cap_height: int = 1000    # height of A..Z and of ascenders
    stroke: int = 100        # monoline weight, uniform everywhere
    descender: int = -500    # below baseline (negative): g j p q y, comma

    # --- optical-correction seam (strict by default) ---
    overshoot: int = 18          # applied to round/pointed extrema WHEN enabled
    overshoot_enabled: bool = False

    # --- how open curves end (see glyphs/parts.py finish) ---
    # "slanted" = cut across the stroke; "upright" = cut vertically, parallel to the stems;
    # "flat" = straighten first, then curl like s and cut across the stroke
    ending: str = "slanted"

    # --- where a stem meets a curve: run on to a square corner, or stop in the curve ---
    stem_corners: bool = True

    # --- proportional spacing ---
    side: int = 75           # every glyph, both sides: half the letter gap

    # --- monospace cell ---
    mono_advance: int = 800

    def __post_init__(self) -> None:
        if self.ending not in ENDINGS:
            raise ValueError(f"ending must be one of {ENDINGS}, got {self.ending!r}")
        if self.upm <= 0:
            raise ValueError(f"upm must be positive, got {self.upm}")
        if self.cap_height <= 0 or self.cap_height % 2 != 0:
            raise ValueError(f"cap_height must be a positive even integer, got {self.cap_height}")
        if self.stroke <= 0 or self.stroke % 2 != 0:
            raise ValueError(f"stroke must be a positive even integer, got {self.stroke}")
        if self.stroke >= self.x_height:
            raise ValueError(
                f"stroke ({self.stroke}) must be smaller than x_height ({self.x_height})"
            )

        if self.stroke > self.cap_height * MAX_STROKE_RATIO:
            raise ValueError(
                f"stroke ({self.stroke}) must be at most {MAX_STROKE_RATIO:.0%} of "
                f"cap_height ({self.cap_height})"
            )

    # ---- derived invariants (cannot drift) ----
    @property
    def unit(self) -> float:
        """The grid module: 1/10 of cap height. Every width is a whole number of units and
        the default stroke is exactly one."""
        return self.cap_height / 10

    @property
    def gap(self) -> int:
        """Nearest ink to nearest ink between any two letters: 1.5 units."""
        return 2 * self.side

    @property
    def x_height(self) -> int:
        """Exactly half the cap height: 'a is half as tall as A'."""
        return self.cap_height // 2

    @property
    def ascender(self) -> int:
        """Ascenders reach cap height: 'b is the same height as A'."""
        return self.cap_height

    @property
    def baseline(self) -> int:
        return 0

    @property
    def half_stroke(self) -> int:
        return self.stroke // 2

    @property
    def figure_height(self) -> int:
        """Lining figures: digits are cap height."""
        return self.cap_height

    # ---- overshoot resolution (the seam) ----
    def _over(self) -> int:
        return self.overshoot if self.overshoot_enabled else 0

    def round_top(self, top: float) -> float:
        return top + self._over()

    def round_bottom(self, bot: float) -> float:
        return bot - self._over()

    def pointed_top(self, top: float) -> float:
        return top + self._over()

    def pointed_bottom(self, bot: float) -> float:
        return bot - self._over()

# Perfect Font — a parametric, mathematically-exact geometric typeface

A geometric font generated entirely from math. Every glyph is built from exact
primitives — true circles, constant-width strokes, exact arcs — driven by a single
parametric metrics model. Strict geometric purity is the base; optical correction is a
seam you can flip on later without redrawing a single glyph.

Two families build from the **same** glyph skeletons:
- **Cirtemoeg Sans** — proportional monoline geometric sans
- **Cirtemoeg Mono** — fixed-width, from the identical outlines

## The geometric contract

| Rule | Encoded as |
|------|-----------|
| `a` is exactly half as tall as `A` | `x_height == cap_height / 2` (derived property) |
| `b` is the same height as `A` | `ascender == cap_height` |
| `o` is perfectly round | true-circle annulus, `kappa = 0.5522847498307936` |
| uniform stroke | one `stroke` parameter, perpendicular width on every slant |
| strict purity | `overshoot = 0` by default; round/pointed glyphs sit exactly on metric lines |

Change one number in `metrics.py` (cap height, stroke weight, x-height ratio, overshoot)
and the entire font re-derives. Nothing is hard-coded per glyph.

## Install

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
```

Dependencies are pure-Python / prebuilt wheels (`fontmake`, `ufoLib2`, `fonttools`,
`skia-pathops`, `Pillow`) — no C toolchain, safe on spaced Windows paths.

## Build

```powershell
# both families + proof sheets into dist/
python -m perfect_font.cli --all --proof

# single variants / overrides
python -m perfect_font.cli --mono
python -m perfect_font.cli --optical --overshoot 12      # flip the optical seam on
python -m perfect_font.cli --cap 800 --stroke 90 --proof
```

Outputs: `dist/Cirtemoeg-Sans.otf`, `.ttf`, `Cirtemoeg-Mono.otf`, `.ttf`, and
`*-proof.png` specimen sheets with baseline / x-height / cap / descender guide lines.

## Architecture

```
metrics.py     parametric model (x=cap/2, asc=cap, overshoot seam)
geometry.py    pure math — kappa circle, arc-to-bezier, constant-width stroke, stadium
pens.py        primitive vocabulary (circle, ring, arc, disc, stroke, stadium)
glyphs/
  base.py      GlyphDef (declarative recipe = pure fn of Metrics)
  parts.py     shared sub-shapes (stem, bar, half-rings, arcs, bowl band)
  joins.py     exact corner/tangent joins (K N R Y Z k z 2 7 &)
  strokes.py   chevron — constant-width diagonal join (A V W M K X y ...)
  uppercase.py / lowercase.py / digits.py / punctuation.py
  __init__.py  registry + name↔unicode map + completeness guard
spacing.py     proportional sidebearings | monospace centred advance
ufo_builder.py declarative recipes -> ufoLib2.Font (normalised, spaced)
compile.py     ufo2ft -> .otf/.ttf with skia-pathops overlap removal
proof.py       Pillow specimen renderer
config.py/cli.py   build axes: spacing (sans|mono) x optics (strict|optical)
```

A glyph recipe speaks only in metric anchors and primitives, so one definition feeds
all four variants (sans/mono × strict/optical). Overlapping parts (b's stem+bowl, A's
apex join) are merged at compile time by pathops — recipes stay simple.

## Test

```powershell
python -m perfect_font.cli            # quick build
pytest                                 # geometric invariants (fast)
pytest -m compile                      # + full compile smoke (slow)
pytest --cov=perfect_font              # coverage
```

Tests assert outline math, not rasters: `o` bbox is a perfect square on its metric
lines, `x_height == cap/2`, ascenders reach cap, descenders reach the descender, stems
equal the stroke weight, designated glyphs are mirror-symmetric, monospace advances are
all equal, and the full set compiles to valid `.otf`/`.ttf` with complete cmap coverage.

## Design choices

- **Single-story `a` and `g`** (Futura-style) — the honest geometric forms.
- **x-height = cap/2 (400/800).** Deliberately literal to "a is half as tall as A";
  this is lower than typical text faces, so it reads distinctive/long-legged. It is a
  one-parameter change (`cap_height // 2`) if you ever want it taller.

## The grid

One unit = 1/8 of cap height = the stroke = 100. Every letter width is a whole number:

| Units wide | Letters |
|---|---|
| 1 | `i l` |
| 3 | `r s` |
| 4 | `a b d e f g h j k n o p q t u v x y z J` (`c` is the same circle, opened) |
| 5 | `B E F L P R S` and every digit's box |
| 6 | `A D H K N T U V X Y Z` |
| 7 | `m w` |
| 8 | `C G M O Q` |
| 10 | `W` |

Heights: x-height 4, `t` and the i/j dots 6, capitals and ascenders 8, descenders -4.
`b d p q` are one shape turned; `n` and `u` are one shape turned; `f` and `t` share a hook.
`tests/test_grid.py` enforces all of this.

## Outline quality rules

- Strokes meet on shared corner points or true tangents (`glyphs/joins.py`), never under
  filler discs, so the merged outline has no nubs. `tests/test_outline_quality.py` enforces
  this on the merged shapes at three stroke weights.
- Stroke ends are cut square. Only dots, commas and quotes are round.
- Arcs carry a point at every horizontal/vertical extreme; spacing is measured from ink.
- The `.ttf` is written at 4800 units/em (the `.otf` at 1200) so its curves stay smooth.
- Stroke weight can be at most 30% of cap height.

## Known limits

- **Mono:** `C G M O Q W @ %` are wider than the 700-unit cell, so they touch or overlap
  their neighbours.
- Kerning covers only the common pairs (`AV`, `To`, `LT`...). No accents, curly quotes, long dashes, brackets or currency signs except `$`.

## Later (not built yet)
- Pixel/bitmap variant rendered from the same skeletons.
- Optical-correction tuning pass (the seam exists; values need eyeballing).

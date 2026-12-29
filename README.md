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
# Sans + Mono of all four families, and proof sheets, into dist/
python -m perfect_font.cli --all --proof

# single variants / overrides
python -m perfect_font.cli --mono
python -m perfect_font.cli --ending upright               # or slanted (default), flat
python -m perfect_font.cli --stemless                    # combines with --ending and --mono
python -m perfect_font.cli --optical --overshoot 12      # flip the optical seam on
python -m perfect_font.cli --cap 1000 --stroke 90 --proof
```

Outputs: `dist/Cirtemoeg-Sans.otf`, `.ttf`, `Cirtemoeg-Mono.otf`, `.ttf`, the same for
`Cirtemoeg-Upright-*`, `Cirtemoeg-Flat-*` and `Cirtemoeg-Stemless-*` (own families, installable side by side), and
`*-proof.png` specimen sheets with baseline / x-height / cap / descender guide lines.

## Architecture

```
metrics.py     parametric model (x=cap/2, asc=cap, overshoot seam)
geometry.py    pure math — kappa circle, arc-to-bezier, constant-width stroke, stadium
pens.py        primitive vocabulary (circle, ring, arc, disc, stroke, stadium)
glyphs/
  base.py      GlyphDef (declarative recipe = pure fn of Metrics)
  parts.py     shared sub-shapes (stem, bar, half-rings, arcs, bowl band)
  marks.py     accents and every accented letter
  latin.py     AE OE slashed O eth thorn sharp s and friends
  symbols.py   brackets, dashes, curly quotes, currency, maths
  joins.py     exact corner/tangent joins (K N R Y Z k z 2 7 &)
  strokes.py   chevron — constant-width diagonal join (A V W M K X y ...)
  uppercase.py / lowercase.py / digits.py / punctuation.py
  __init__.py  registry + name↔unicode map + completeness guard
spacing.py     proportional sidebearings | monospace centred advance
kerning.py     even white space for every letter pair, computed from outlines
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
- **x-height = cap/2 (500/1000).** Deliberately literal to "a is half as tall as A";
  this is lower than typical text faces, so it reads distinctive/long-legged. It is a
  one-parameter change (`cap_height // 2`) if you ever want it taller.

## The grid

Everything is in tenths: one unit = 1/10 of cap height = the stroke = 100.

| Units wide | Letters |
|---|---|
| 1 | `i l` |
| 3.5 | `s` |
| 4.5 | `c r J` and the tail of `j` |
| 5 | `a b d e g h k n o p q u v x y z` |
| 5.5 | `f t` |
| 6 | `B E F L P R S` and every digit's box |
| 7 | `A D H K N T U V X Y Z` |
| 9 | `m w C M` |
| 10 | `G O Q` |
| 12 | `W` |

- Heights: x-height 5, `t` and the i/j dots 7, capitals and ascenders 10, descenders -5.
- **One thickness:** every line in every letter is one stroke thick, bars included. No letter
  gets a thinner bar to make room.
- `e` is `c` with a bar. The bar sits halfway between the corner of the cut and the top of the
  inside, so the mouth below and the hole above are equally high at any weight: 0.7 units each
  at the default stroke. `e_bar_y()` in `parts.py`; accented e, `ae` and `oe` follow it.
- Where a curve meets a full-height stem (`a b d g h m n p q r u`) the step beside it is
  exactly 1/10 of x-height. `b d p q` are one shape turned, and so are `n u`.
- Letters made of two stacked circles (`s S B P R`) are one of those circles plus half a unit
  of flat wide: `stacked_width()` in `parts.py`.
- Every digit and symbol sits in a box of whole or half units too. `( )` are cut from a
  5-12-13 triangle (10 tall, 2 wide). Exceptions: a tilde is 1.8 tall and an ogonek ends 1.2
  units past the foot it hangs from.
- **319 characters:** all of ASCII, accented Latin for western, central and northern Europe,
  Turkish, Baltic, Romanian and Welsh, plus quotes, dashes, currency and basic maths. Each
  accent is one drawing (`glyphs/marks.py`), one unit above the letter, and `unicodedata`
  says which letters to build. Not covered: Northern Sami, Vietnamese, Greek, Cyrillic.
- **Cirtemoeg Stemless** is the alternative without those steps (`Metrics.stem_corners`):
  the stems of `a b d g m n p q r u` stop inside the curve. `a` keeps its foot, or it would
  be an `o`. Every other glyph is the same as the main font.
- **Even white space between letters:** every Sans pair is moved two thirds of the way from equal
  nearest ink (1.5 units) to equal mean white (3.2 units), so round letters sit closer than
  stems. Hollows such as the mouth of `c` count up to 2.4 units deep, rows above x-height count a
  third unless both letters are capitals, and ink never comes closer than 0.75 units.
  `kerning.py` computes it from the outlines, with no exceptions per letter. Mono has no kerning.
- **One ending per font:** every open curve (`c e f g j r s t C G J S 2 3 5 6 9 ?`) stops in the
  same cut, drawn by `tip()` in `parts.py`. So `c` is an incomplete `o`, `e` is `c` plus a
  bar, and the loops of `t`, `r`, `f` and `e` are one shape. `Metrics.ending` picks the cut:
  - `slanted` (Cirtemoeg): across the stroke, at the 3-4-5 triangle's angle. Widths above.
  - `upright` (Cirtemoeg Upright): vertical, parallel to the stems, 2/3 of the way out along
    the inner radius. Open letters are about 1 unit narrower.
  - `flat` (Cirtemoeg Flat): straightens first, then curls on the small circle of the `s`.
- `g` and `j` share one tail, and the top of `f` is that same curve turned half a circle. On `j` it passes below the previous letter without touching it.
- **Mono:** `I i l j` have bars, so no stem stands alone in its cell.
- **Mono:** 8-unit cell. `C G M O Q W m w % @` have narrower 7-unit Mono drawings, so the
  round ones are stadiums, not circles; `@` is scaled down and therefore lighter.

`tests/test_grid.py` enforces these rules.

## Outline quality rules

- Strokes meet on shared corner points or true tangents (`glyphs/joins.py`), never under
  filler discs, so the merged outline has no nubs. `tests/test_outline_quality.py` enforces
  this on the merged shapes at three stroke weights.
- Stroke ends are cut square. Only dots, commas and quotes are round.
- Arcs carry a point at every horizontal/vertical extreme; spacing is measured from ink.
- The `.ttf` is written at 6000 units/em (the `.otf` at 1500) so its curves stay smooth.
- Stroke weight can be at most 30% of cap height.

## Known limits

- Kerning covers letter pairs only, not punctuation. No accents, curly quotes, long dashes, brackets or currency signs except `$`.

## Later (not built yet)
- Pixel/bitmap variant rendered from the same skeletons.
- Optical-correction tuning pass (the seam exists; values need eyeballing).

# Lessons

## Dimensions must come from one rule, not per-glyph ratios (2026-12-14)
**Correction:** Roscoe called 382, 497 and 486 "weird" and the widths "shocking".
**Rule:** Express every width and height as whole grid units (cap/8) and reuse the `o` circle
for lowercase curves. Never tune a letter with its own one-off ratio.

## Measure gaps between rendered letters, and check the proof shows kerning
**Correction (2026-12-14):** Roscoe saw uneven gaps (A B 1.2 units, C D 2.5) and j's tail under i. Spacing used four sidebearing classes, and the proof had never drawn kerning.
**Rule:** Spacing is one number (nearest ink to nearest ink) computed from outlines, never per-class or hand-picked. After a spacing change, measure the pairs in the built font.

## A fix to one letter applies to every letter sharing that part
**Correction (2026-12-14):** I shortened j's tail and left g's long, and weakened the test that required them to match. Roscoe asked why they differ.
**Rule:** When changing a shared part (tail, hook, stem step), change it in every letter that has it. If a consistency test fails, that is the warning: do not rewrite the test.

## A new detail is a font-wide rule, not a one-letter fix
**Correction (2026-12-14):** e got the s ending while c, t, f, r, g, j kept another cut. Roscoe: "it needs to be consistent throughout".
**Rule:** Before showing a new ending, join or cut on one letter, list every letter with the same feature and show them all with it. Put the shape in one shared function.

## A letter in a family follows the family's rule, in every version
**Correction (2026-12-14):** I rounded r in the main font while n m u p kept their stem corner. Roscoe: "r seems to be missing its stem".
**Rule:** When a request changes one letter of a family, show it beside the rest of that family before shipping. If it then stands out, offer the change as an alternative font instead.

## On the grid is not the same as good
**Correction (2026-12-14):** I put & on the grid and shipped it, though it was an 8 with a stick on its side. Roscoe: "that is horrible".
**Rule:** Before shipping a symbol, look at it large, beside letters, and ask whether it is the form people write. Fix the form first, then the measurements. If I have doubts about a shape, redraw it; do not hand it over with "have a look at this one".

## Never thin one line to solve a space problem
**Correction (2026-12-30):** I suggested a 20% thinner bar for e. Roscoe: "We can't change it just for one E.
We have the same thickness across every single vertical line and horizontal line."
**Rule:** Stroke thickness is fixed across the whole font. If a letter is cramped, move its parts instead.

## Equal distance is not even spacing
**Correction (2026-12-30):** With every pair 1.5 units apart at its nearest ink, Roscoe saw uneven gaps in HealthTech.
**Rule:** Judge spacing by the white between letters, and look at rendered words (f, T, AV, al) before calling it even.
This replaces "spacing is nearest ink to nearest ink" in the 2026-12-14 lesson; one computed rule, no hand-picking, still holds.

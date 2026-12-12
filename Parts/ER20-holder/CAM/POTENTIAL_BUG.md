# Potential bug: a WCS turned about Z posts table XY, with no warning

Status: draft, not filed. Found on 2026-12-12 with camcraft 0.31.0
(build 7d51faf81). Posts tried: Grbl 1.1 and grblHAL.

## Summary

A setup WCS that is turned about Z shows its turned triad in the viewport.
The posted program does not use the turned axes. In the default WCS rotation
mode (`bake`), the post writes XY in the table axes, minus the WCS origin.
The turn changes only the direction of the passes. No warning, refusal or
note tells the user that the program axes and the shown WCS axes differ.

## Steps to reproduce

1. Use a part of 180 x 68 x 21 mm. Its long side is along world X. The part
   spans X -90..90, Y -34..34, Z 0..21.
2. Put G54 at the corner (-90, 34, 0). Turn G54 -90 degrees about Z. Now
   G54 +X points along world -Y (the short side), and G54 +Y points along
   world +X (the long side). The viewport triad shows this correctly.
3. Add a Face operation. Generate it.
4. Post it with Grbl 1.1 (or grblHAL). Keep the WCS rotation option at its
   default (`bake`).

## Reproduction project

[`Bug1.camproj`](Bug1.camproj) (in this folder) reproduces it with a
+90 degree turn. G54 is at (110, -54, -2), turned +90 degrees about Z. The
setup has one Face operation (`Face1`) and the Grbl 1.1 post.

```
camcraft-cli process Bug1.camproj -o bug1.nc --cps "Grbl 1.1"
```

| | X range | Y range |
|---|---|---|
| Face1 path in world | -100 .. 118 | -82 .. 62 |
| Expected, in the turned G54 axes | -28 .. 116 | -8 .. 210 |
| Posted (world minus the origin, no turn) | -210 .. 8 | -28 .. 116 |

The program starts at `G0 X8 Y-28`. The first move in world is
(118, -82). 118 - 110 = 8 and -82 - (-54) = -28: the turn is not applied.

## What happens

The first cached move is at world (-92, 54). The program starts at
`X-2 Y20`. That is world minus the origin (-90, 34), with no turn.

| | X range | Y range |
|---|---|---|
| Expected, in the G54 axes that the viewport shows | -20 .. 118 | -2 .. 210 |
| Posted | -2 .. 210 | -118 .. 20 |

The long passes come out along machine X, not machine Y. The program is
correct only if the part is clamped as it lies in world space. A user who
clamps the part as the G54 triad shows gets a program that is turned
90 degrees from the stock. The cutter then moves over the vise and the
clamps. The same happens with a +90 degree turn.

## Expected

One of these:

- The post writes XY in the turned G54 axes, as the viewport shows them.
  This is the usual meaning of WCS orientation in CAM software.
- Or, when the post writes table XY (`bake`) for a turned WCS, the user
  sees this before the post: a visible note or warning on the WCS page, in
  the post dialog, and in the program header. On a post that cannot write
  the turn to the control (no G68, for example Grbl and grblHAL), consider
  a refusal by name.

## Why this matters (Prime Directive)

The program and the screen disagree, and nothing says so. The only hint is
the setup sheet text "baked into XY". A silent difference between the shown
frame and the posted frame can put the cutter in the wrong place.

## Code notes

These come from a read-only code trace. They were not read again before
this note was written.

- `crates/post/src/post/wcs_rotate.rs` (`apply`, about lines 129-168):
  `bake` mode does not turn XY moves. Only `control` mode turns them
  (G68 or ROT).
- `crates/app/src/schema.rs` (about lines 956-960): `WcsRotationOutput::Bake`
  is the default. Its doc says "Post Setup/table XY relative to the origin,
  without controller rotation."
- `crates/app/src/operation/generate.rs` (about lines 317-342) and
  `crates/app/src/operation/wcs_yaw.rs`: the generator turns the pass
  direction into the WCS, then maps the path back to table coordinates.
- `crates/app/src/posting_wcs_rotation.rs` (about lines 246-256): a Z-turned
  milling offset in `bake` is not refused. The header comment of this file
  (lines 1-9) still says that each turned offset is refused. That text is
  out of date.
- Tests that pin `bake` with a turned WCS use the Fanuc post only:
  `crates/app/tests/wcs_rotation_carry.rs`,
  `crates/app/tests/wcs_rotation_control.rs`, `crates/app/tests/rotated_wcs.rs`.
  No test covers Grbl, grblHAL or LinuxCNC with a turned WCS.

## Related issues

- #315 (closed): a rotated work offset posts unrotated coordinates.
- #760 (closed): a rotated work offset is display-only. The yaw carry fixed
  the pass direction.
- #2359 (closed): the Bake doc said that the coordinates are turned, but the
  post writes them unchanged.
- #5603 (closed): a work frame turned 90 degrees about Z.

The behaviour is by design after #760 and #2359. This report asks if the
design is safe as the default, and if the user must get a warning.

## Workaround

Turn the part in the setup (part alignment), not the WCS. Keep the WCS
unturned. A WCS with both X and Y flipped (a half turn) and the grblHAL post
gave correct output in one test.

## Done means

A user who turns the WCS about Z gets a program in the shown G54 axes, or
sees a clear statement before the post that the program uses the table axes.
A test pins this with a post that has no G68 (for example Grbl).

---

# Other findings (not confirmed as bugs)

## 1. Keep-down link between levels is never used in pockets

- Setting: `links.level = keep_down` on a 2D Pocket and on a 3D Pocket.
- Result: the tool lifts to the retract plane at each level change (16 to
  17 times). The note says: "the tool lifted to the retract plane ... instead
  of the keep-down level/pass link - staying down would have crossed passes
  on that plane or left the area proved safe".
- Tried: 3D Pocket with each strategy (auto, zigzag, offset_rings, waterline,
  adaptive) and each `pass_start` (auto, inside, outside). Each one lifted
  at every level.
- Shape: a round conical pocket (ER20 collet taper, diameter 14.3 mm at the
  floor to 19.1 mm at the top, 6 mm end mill). The pocket narrows with
  depth. The end of a level can be outside the area of the next level.
- Question: is the link check too strict? A move at the current level,
  inside the area that was just cleared, then down, looks safe. The code was
  not read.

## 2. Two identical pockets give different results

- Two 3D Pockets, each on one ER20 taper of the same shape, with the same
  parameters.
- One pocket reports "skipped levels that are too narrow for the 6 mm tool
  ... Material stays at these levels: Z20.4". The other pocket does not.
- Question: why do two identical features give different level sets?

## 3. Tool reference text about WCS flips

- The MCP tool reference (`set_wcs_flip`) says that only Fanuc and Haas
  carry a flipped X or Y, and that other posts refuse it.
- A WCS with both X and Y flipped posted through grblHAL with no refusal,
  and the output was correct.
- Question: is the text out of date, or is a flip of both X and Y read as a
  half turn?

## 4. 3D Pocket on a single wall face

- A 3D Pocket with only the conical wall of a hole picked fails: "the open
  area is too narrow for the 6 mm tool ... at every level". With the floor,
  the wall and the top chamfer picked, it generates.
- This is probably correct behaviour. A clearer message (for example, "the
  picks hold no floor; pick the floor or the top edge") could help.

# Mekarpall-claude

Low workshop stool (for example for sitting while changing tyres), made from 45x45 timber and 10 mm plywood.
Modelled in SolidCraft; parametric (`L`, `W`, `H`, `rg`, `ply`, `ov`, `lowz`, `clr`).

![Render](IMG/Mekarpall-claude-render.png)

## Size

| | mm |
|---|---|
| Frame (legs outer) | 400 x 300 |
| Seat | 420 x 320, R20 corners (10 mm overhang) |
| Height to seat top | 300 |
| Lower shelf top | 115 above floor |

## Cut list

| Part | Qty | Size (mm) | Material |
|---|---|---|---|
| Leg (`Ben`) | 4 | 45x45x290 | 45x45 timber |
| Upper long rail (`Ovre_lang`) | 2 | 45x45x310 | 45x45 timber |
| Upper short rail (`Ovre_kort`) | 2 | 45x45x210 | 45x45 timber |
| Lower long rail (`Nedre_lang`) | 2 | 45x45x310 | 45x45 timber |
| Lower short rail (`Nedre_kort`) | 2 | 45x45x210 | 45x45 timber |
| Seat (`Sits`) | 1 | 420x320x10, R20 corners | 10 mm plywood |
| Shelf (`Hylla`) | 1 | 400x300x10, 4 corner notches 46x46 (R3 in the inner corners) | 10 mm plywood |

Total timber: 3.24 m of 45x45.

## Construction

- Rails sit between the legs; the top of the upper rails is flush with the top of the legs. The lower rails have their underside 60 mm above the floor.
- The seat is fastened on top of the upper frame, the shelf rests on the lower rails (1 mm clearance around each leg).
- Joints are modelled as plain butt joints; fasteners (screws, glue, dowels) are not modelled.

## Checks (SolidCraft)

- Bounding box 420 x 320 x 300, 14 bodies, total volume 9 017 004 mm³ as calculated.
- `inspect.interference`: 0 overlaps, also after changing L, W and H (500/350/350).

## Files

- `CAD/Mekarpall-claude.sc`, `CAD/Mekarpall-claude.step`
- `IMG/` SolidCraft screenshot and Blender render
- CAM files: not made yet

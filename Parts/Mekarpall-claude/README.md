# Mekarpall-claude

Low workshop stool (for example for sitting while changing tyres), made from 45x45 timber and 10 mm plywood.
The legs are turned on a rotary 4th axis from 45x45 stock: square blocks are left where the rails join, with tapered round shafts and feet in between.
Modelled in SolidCraft; parametric (`L`, `W`, `H`, `rg`, `ply`, `ov`, `lowz`, `clr`, leg radii `rs1`, `rs2`, `rf1`, `rf0`).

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
| Leg (`Ben`), turned on 4th axis | 4 | 45x45x290 stock | 45x45 timber |
| Upper long rail (`Ovre_lang`) | 2 | 45x45x310 | 45x45 timber |
| Upper short rail (`Ovre_kort`) | 2 | 45x45x210 | 45x45 timber |
| Lower long rail (`Nedre_lang`) | 2 | 45x45x310 | 45x45 timber |
| Lower short rail (`Nedre_kort`) | 2 | 45x45x210 | 45x45 timber |
| Seat (`Sits`) | 1 | 420x320x10, R20 corners | 10 mm plywood |
| Shelf (`Hylla`) | 1 | 400x300x10, 4 corner notches 46x46 (R3 in the inner corners) | 10 mm plywood |

Total timber: 3.24 m of 45x45 (legs are turned from the same stock).

## Leg profile (turned)

| Zone (height above floor) | Shape |
|---|---|
| 245-290 | square block 45x45 (upper rails) |
| 105-245 | tapered shaft, R19 at top to R15 at bottom |
| 60-105 | square block 45x45 (lower rails) |
| 0-60 | tapered foot, R19 at top to R14 at the floor |

## Construction

- Rails sit between the legs; the top of the upper rails is flush with the top of the legs. The lower rails have their underside 60 mm above the floor.
- The seat is fastened on top of the upper frame, the shelf rests on the lower rails (1 mm clearance around each leg).
- Joints are modelled as plain butt joints; fasteners (screws, glue, dowels) are not modelled.

## Checks (SolidCraft)

- Bounding box 420 x 320 x 300, 14 bodies, total volume 8 114 627 mm³ as calculated (each leg 361 656 mm³).
- `inspect.interference`: 0 overlaps, also after changing L, W and H (500/350/350).

## Files

- `CAD/Mekarpall-claude.sc`, `CAD/Mekarpall-claude.step`
- `IMG/` SolidCraft screenshot and Blender render
- CAM files: not made yet

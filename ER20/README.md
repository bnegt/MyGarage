# ER20 collets

A tray for a set of 12 ER20 collets, and a collet model used to check the fit.

## Holder

![ER20 holder](img/er20-holder.png)

- 6 x 2 tapered pockets, 180 x 68 x 21 mm
- Pockets 18 mm deep with an 8 degree per side taper and 0.3 mm radial clearance
- Engraved sizes 2 to 13 mm
- Files: [`cad/er20-holder.sc`](cad/er20-holder.sc), [`cad/er20-holder.step`](cad/er20-holder.step), [`stl/er20-holder.stl`](stl/er20-holder.stl)

Printing: flat on the bottom face, no supports. Suggested start: 0.2 mm layers, 3 walls, 15 % infill.
The fit has been checked in CAD only; it has not been test printed yet.

Main parameters in the `.sc` file: `rear_d`, `clearance`, `depth`, `pitch_x`, `pitch_y`.

## Collet model

![ER20 collet](img/er20-collet.png)

A reference model for fit checks, not a manufacturing drawing. Files: [`cad/er20-collet.sc`](cad/er20-collet.sc),
[`cad/er20-collet.step`](cad/er20-collet.step), [`stl/er20-collet.stl`](stl/er20-collet.stl).
The bore is the parameter `bore` (6 mm as saved).

| Dimension | Value | Basis |
|---|---|---|
| Largest diameter | 21 mm | [supplier table](https://littlemachineshop.com/info/er_collet_sizes.php) |
| Length | 31.5 mm | [supplier table](https://littlemachineshop.com/info/er_collet_sizes.php) |
| Long taper, per side | 8 degrees | [ISCAR drawing](https://www.iscar.com/eCatalog/Ecat/datafileENI/INFO/ER.pdf) |
| Nose taper | 30 degrees | [ISCAR drawing](https://www.iscar.com/eCatalog/Ecat/datafileENI/INFO/ER.pdf) |
| Nose length | 3.5 mm | estimate |
| Extraction groove, width x diameter | 2 x 18.6 mm | estimate |
| Slots | 8 from each end, 0.8 mm wide | estimate |
| Narrow end diameter | about 13.7 mm | follows from the estimates |

The estimated values have not been measured on a real collet.

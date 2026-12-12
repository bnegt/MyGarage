# ER32 collet

## Collet model

![ER32 collet](IMG/er32-collet.png)

A reference model for fit checks, not a manufacturing drawing. Files: [`CAD/er32-collet.sc`](CAD/er32-collet.sc),
[`CAD/er32-collet.step`](CAD/er32-collet.step), [`STL/er32-collet.stl`](STL/er32-collet.stl).
The bore is the parameter `bore` (10 mm as saved). Below about 5 mm the slots meet near the axis,
so the model's bore is not true to size there.

| Dimension | Value | Basis |
|---|---|---|
| Largest diameter | 33 mm | [supplier table](https://littlemachineshop.com/info/er_collet_sizes.php), [ISCAR drawing](https://www.iscar.com/eCatalog/Ecat/datafileENI/INFO/ER.pdf) |
| Length | 40 mm | [supplier table](https://littlemachineshop.com/info/er_collet_sizes.php), [ISCAR drawing](https://www.iscar.com/eCatalog/Ecat/datafileENI/INFO/ER.pdf) |
| Long taper, per side | 8 degrees | [ISCAR drawing](https://www.iscar.com/eCatalog/Ecat/datafileENI/INFO/ER.pdf) |
| Nose taper | 30 degrees | [ISCAR drawing](https://www.iscar.com/eCatalog/Ecat/datafileENI/INFO/ER.pdf) |
| Nose length | 5 mm | estimate |
| Extraction groove, width x diameter | 3 x 29.8 mm | estimate |
| Slots | 8 from each end, 1 mm wide | estimate |
| Solid web at each slot end | 5 mm | estimate |
| Narrow end diameter | about 24 mm | follows from the estimates |

The estimated values have not been measured on a real collet.

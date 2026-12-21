# Pinecone 7 mm pendant shade

![Birch finish concept](IMG/Birch.png)

[SolidCraft](CAD/Pinecone7.sc) · [STEP](CAD/Pinecone7.step) · [CAD view](IMG/Pinecone7.png) · [Blender](CAD/Pinecone7.blend) · [Original lamp](../Pinecone/)

The shade measures 407.6 × 407.6 × 292.7 mm. Six staggered tiers of eight leaves use one template. The nominal parts occupy 0.411 m² of plywood before nesting waste. The net wood volume is 2.874 liters, about 1.87 kg at an assumed 650 kg/m³, excluding glue, finish and hardware.

## Cutting from 7 mm sheet

| Part | Quantity | Nominal | 3 mm router |
|---|---:|---|---|
| Leaf, 118 × 72 mm | 48 | [Leaf](DXF/Leaf1.dxf) | [Leaf](DXF/Router3mm/Leaf1.dxf) |
| Rib for rows 1, 3, 5 | 8 | [Rib 1](DXF/Rib1.dxf) | [Rib 1](DXF/Router3mm/Rib1.dxf) |
| Rib for rows 2, 4, 6 | 8 | [Rib 2](DXF/Rib2.dxf) | [Rib 2](DXF/Router3mm/Rib2.dxf) |
| Upper ring, Ø40 mm fitting hole | 1 | [Crown](DXF/Crown.dxf) | [Crown](DXF/Router3mm/Crown.dxf) |
| Lower ring, Ø126 mm opening | 1 | [Lower](DXF/Lower.dxf) | [Lower](DXF/Router3mm/Lower.dxf) |

Choose one column. The router profiles add dogbone reliefs at the closed ends of the slots. The SolidCraft and STEP models show nominal square corners. Apply cutter compensation in CAM and check the simulated contours. Test a rib-to-ring and a leaf-to-rib joint in the actual sheet before batch cutting.

Measure the stock. In SolidCraft, set LeafT and BodyT to the measured thicknesses. Fit adds 0.2 mm total, so both slot widths default to 7.2 mm. MountDia controls the assumed fitting hole. LeafWidth sets the maximum leaf width. All 66 solids passed interference checks at 7.0 and 6.8 mm with eight fully constrained sketches.

The DXFs are static exports. After changes, export the Rib1, Rib2 and Leaf1 outline sketches again. Update body, fit and mount in CAD/rings.py, run it and then run CAD/reliefs.py with ezdxf to refresh the router set.

## Assembly

Align the two Ø180 mm rings on a jig with the midplanes 240 mm apart. Alternate the two 252 mm rib types around the rings, shallowest slots at the top. Center the ribs axially so they extend 2.5 mm beyond each outer ring face. Allow 0.2 mm at the slot bottoms. Dry fit before gluing. Starting at the bottom, slide each leaf short end first into its angled slot and center it on its rib. The root center is 90.5 mm from the axis. The clearance joints require adhesive.

The cord, brass fitting and light are illustrative Blender elements. Verify the holder dimensions, rated support, heat clearance and assembled strength before hanging. No physical load test or CAM simulation has been performed.

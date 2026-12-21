# Pinecone pendant shade

[![Birch pendant with warm light](IMG/Birch.png)](IMG/Birch.png)

[SolidCraft](CAD/Pinecone.sc) · [STEP assembly](CAD/Pinecone.step) · [Blender scene](CAD/Pinecone.blend) · [CAD preview](IMG/Pinecone.png) · [DXF profiles](DXF/)

The Blender render shows a possible birch finish. The cord, suspension hardware and lighting are illustrative and appear only in the Blender scene. The CAD files contain the 82 shade parts.

The assembled shade spans 310.7 × 297.2 × 225.7 mm. All 60 leaves share one 91 × 51 mm outline. Each row has ten leaves and alternates by 18° with the next. The six angles below horizontal are 18°, 29°, 40°, 51°, 60° and 68°.

## Cut list

| Profile | Quantity | Sheet | Purpose |
|---|---:|---:|---|
| [Leaf1](DXF/Leaf1.dxf) | 60 | 2 mm | All six rows |
| [Rib1](DXF/Rib1.dxf) | 10 | 4 mm | Rows 1, 3 and 5 from the top |
| [Rib2](DXF/Rib2.dxf) | 10 | 4 mm | Rows 2, 4 and 6 |
| [Crown](DXF/Crown.dxf) | 1 | 4 mm | Top ring, assumed Ø40 mm fitting hole |
| [Lower](DXF/Lower.dxf) | 1 | 4 mm | Bottom ring, Ø94 mm opening |

The DXFs are full-size nominal profiles in millimeters for sheet cutting. Apply kerf compensation in CAM. For a rotary cutter, allow for inside corner radii at the slot bottoms. Test one joint of each type in the actual material before batch cutting.

## Fit and assembly

1. Check the fitting against the crown before cutting. The model covers the shade only. Suspension, socket, bulb, heat clearance and load capacity remain to be verified for the chosen hardware.
2. Hold the rings coaxially in a jig, with their midplanes 184 mm apart and their slots aligned. Fit the ribs radially into the ring slots, alternating Rib1 and Rib2. The shallower leaf slopes go at the top. Each rib extends 2 mm beyond each outer ring face with 4 mm stock. Leave 0.2 mm at the inner end of each ring slot.
3. Dry fit before gluing. These are clearance joints requiring adhesive. Keep finish off mating surfaces. Start at the lowest row and slide the flat short end of each leaf inward and upward along its slot. Center the leaf across the rib. The root edge is 68.5 mm from the lamp axis at its mid-thickness, leaving 0.2 mm at the closed end. Glue and support each row while it sets.

## SolidCraft parameters

- **LeafT** controls all leaves and the angled rib slots. **BodyT** controls both rings, all ribs and ring slots.
- **Fit** adds 0.2 mm total to slot widths, giving 2.2 mm and 4.2 mm at the defaults. **MountDia** sets the crown opening. **LeafWidth** sets the common maximum width.
- The model rebuilt at 2/4 mm and 3/5 mm leaf/frame thicknesses with 82 closed solids, no interference and eight fully constrained sketches. Check interference after edits, particularly around the lowest leaves.
- DXFs are snapshots. After changes, export the Rib1, Rib2 and Leaf1 outline sketches again as needed. Match the body, fit and mount values in [rings.py](CAD/rings.py) to regenerate the rings. Recheck all dimensions before cutting.

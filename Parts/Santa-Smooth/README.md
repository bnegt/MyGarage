# Smooth Santa

<img src="IMG/Front.png" width="31%" alt="Front view"> <img src="IMG/Quarter.png" width="31%" alt="Three-quarter view"> <img src="IMG/Back.png" width="31%" alt="Rear view">

[Blender model](CAD/SmoothSanta.blend) · [Rotary STL](STL/SmoothSanta-X.stl) · [Blender generator](CAD/santa.py)

The rolled hat hides the eyes and the full beard covers the mouth. Broad cuffs, mittens and a rounded coat replace the small details of the [original Santa](../Santa/).

## Rotary setup

- Use 45 × 45 mm lumber with extra length beyond the 105 mm carving for workholding and cutoff. The finished radius is at most 21 mm, leaving 1.5 mm per face when centered. The square blank sweeps about Ø63.64 mm before rounding.
- Import the STL in millimeters with the base at X = 0, the hat tip at X = 105 and the nose toward +Z. Keep the rotation axis at Y = Z = 0. Centering on the bounding box would shift the axis.
- The mesh is watertight with one radius at each angle along the carving. Excluding the flat end caps, the steepest angle between a triangle normal and the outward radial direction dropped from 77.3° on the original to 60.1° here. This measures surface slope only. Simulate cutter and holder clearance in CamCraft, especially around the brim, nose and fixtures. Finish the flat ends separately as needed.

## Resize

For a smaller carving, uniform scaling to 95% gives a 99.75 mm length and a 39.9 mm maximum diameter. To change only the height in Blender, select SmoothSanta and press S then Z. Export selected geometry to STL with Forward −Z, Up X, scale 1, Scene Unit off. Each Blender unit represents one millimeter.

Run `python CAD/santa.py` from this project with Python 3.11, bpy 4.5.3, NumPy 1.26.4 and SciPy 1.17.1 to regenerate the model, STL and renders. This replaces those files.

## Color and painted wood finishes

| Solid color | Painted wood |
|---|---|
| ![Red and ivory Santa](IMG/Color.png) | ![Wood grain with gold trim and Nordic stars](IMG/Painted.png) |
| [Blender scene](CAD/SmoothSanta-Color.blend) | [Blender scene](CAD/SmoothSanta-Painted.blend) |

Both finishes use the original carving geometry. Run [finishes.py](CAD/finishes.py) with the Python environment above to regenerate both scenes and renders from the original Blender model.

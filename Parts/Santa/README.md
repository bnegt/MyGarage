# Rotary Santa

<img src="IMG/Front.png" width="31%" alt="Front view"> <img src="IMG/Quarter.png" width="31%" alt="Three-quarter view"> <img src="IMG/Back.png" width="31%" alt="Rear view">

[Blender model](CAD/Santa.blend) · [Rotary STL](STL/Santa-X.stl) · [Generator](CAD/santa.py)

## Stock and orientation

The 105 mm carving fits a **42 mm diameter** cylinder. Centered in nominal 45 × 45 mm lumber, it leaves 1.5 mm per face. The square blank sweeps a diameter of about 63.64 mm before rounding. Allow extra length at both ends for your workholding and cutoff. The STL contains the finished carving only.

For CamCraft, import the STL in millimeters. The base is at X = 0 and the pom-pom ends at X = 105. The face points toward +Z. Use rotation about X through **Y = Z = 0**. Preserve this origin because the mesh bounding box is asymmetric. Check the length after import.

The surface has one radius per angle at each interior X station. The exported mesh is closed with consistent winding and 560,800 triangles. Tool diameter and holder clearance can still limit access, especially around the moustache and cuffs. Simulate with the actual blank, fixtures and cutter before cutting. Finish the end faces separately as needed. The images are Blender renders. No CamCraft toolpath has been tested.

## Resizing

Uniform scale multiplies both length and diameter. At 95% the carving is 99.75 mm long and fits Ø39.9 mm. At 105% it is 110.25 mm long and fits Ø44.1 mm, leaving only 0.45 mm per face on perfectly centered nominal stock. Measure the blank before increasing scale.

In Blender the model stands upright along Z with its origin at the base. Select Santa and press S to scale uniformly, or S then Z to change height only. To reproduce the rotary orientation, export STL with Selection Only, Forward −Z, Up X, scale 1, Scene Unit off. The scene uses one Blender unit per millimeter.

To regenerate the files from scratch, run `python CAD/santa.py` using Python 3.11 with bpy 4.5.3, NumPy 1.26.4 and SciPy 1.17.1. This overwrites the model, STL and renders.

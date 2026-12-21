# Smooth Santa R4

<img src="IMG/Front.png" width="31%" alt="Front"> <img src="IMG/Quarter.png" width="31%" alt="Three-quarter view"> <img src="IMG/Back.png" width="31%" alt="Rear">

[Rotary STL](STL/SantaR4-X.stl) · [Blender scene](CAD/SantaR4.blend) · [Earlier Smooth Santa](../Santa-Smooth/)

This third carving has wider mittens, broader beard locks, a rounder nose and more pronounced boots. A rolling sphere of radius 4.65 mm blends narrow valleys to leave room for a nominal **8 mm diameter ball nose**. The design keeps the low brim over the eyes and the beard over the mouth.

## Rotary setup

- Use millimeters. The STL runs from X = 0 at the base to X = 105 at the hat. The face points toward +Z. Preserve the rotary axis at Y = Z = 0. The bounding box is asymmetric.
- The carving fits Ø42 mm inside centered 45 × 45 mm lumber. The square blank sweeps Ø63.64 mm before rounding. Allow extra length for holding and cutoff. The STL includes the carving only.
- Simulate with the actual cutter, shank, holder, stock and fixtures in CAM. Pay particular attention to clearance past the hat tip. Plan for separate cleanup of the flat ends. No machine toolpath has been tested. Recheck tool access after scaling.

## Geometry check

The exported STL is a closed solid. At each of 279,600 side vertices, [check.py](CAD/check.py) places a 4 mm radius sphere along the outward vertex normal and checks the distance to the nearest mesh vertex. Zero samples exceeded 0.01 mm of intrusion, compared with 54,338 on the previous Smooth Santa. This discrete test excludes the end caps and does not check continuous triangle contact or simulate machining.

Run `python CAD/check.py` with NumPy, trimesh and SciPy to repeat the test. To regenerate the Blender model, renders and STL, run `python CAD/santa.py` with Python 3.11, bpy 4.5.3, NumPy 1.26.4, SciPy 1.17.1 and g++ with OpenMP. The generator compiles [rolling.cpp](CAD/rolling.cpp) in a temporary directory and overwrites this project's outputs.

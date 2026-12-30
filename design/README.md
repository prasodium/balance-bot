# 3D design

> **Draft.** Nothing has been printed or tested yet, and some sizes are estimates, so holes may not line up. Measure your parts first. Have someone qualified check the design before you use it.

[The live design](https://claude.ai/artifact/2vArvksj3PrHPGjsEa8Tik) has a 3D view, a simulation, building steps and strength tests.

| Folder | What's in it |
|---|---|
| `print/plates/` | Three ready plates for a Bambu Lab A1 mini, with walls and infill set |
| `print/stl/` | One STL for each printed part, lying on its printing side |
| `cad/robot.step` | The whole robot for Fusion, FreeCAD, SolidWorks and others |
| `source/` | The design's own source files, as text |
| `pictures/` | Pictures |

| Front | Back | Underneath |
|---|---|---|
| ![Front](pictures/front.png) | ![Back](pictures/back.png) | ![Underneath](pictures/underneath.png) |

## Print

PETG, 0.2 mm layers, 0.4 mm nozzle, no supports. About 108 g in all.

1. `plate-2-white-motor-holder` first. It's small. Check that both motors fit snugly.
2. `plate-1-white`: frame, face, bow.
3. `plate-3-black`: headband, paws, glasses, two board clips.

Her name on the frame's back is sunk 0.8 mm deep and prints in the frame's color. Fill it with a black marker or paint (white on a black frame).

Or print the STL files, one of each, lying as they load:

| Part | Walls | Infill |
|---|---|---|
| white-1-frame | 4 | 20% |
| white-2-face | 4 | 100% |
| white-3-motor-holder | 4 | 40% |
| white-4-bow | 4 | 30% |
| black-1-headband-with-ears | 4 | 40%, with a 5 mm brim |
| black-2-paws | 5 | 40% |
| black-3-eye-rings | 4 | 40% |
| black-4 and black-5 board clips | 4 | 100% |

## Measure before you print

| Your part | The design fits |
|---|---|
| Motor gearbox | 12 x 10 mm, 9 mm long (up to about 12.3 x 10.3 mm) |
| Motor shaft | 10 mm long |
| Wheel | 44 mm across, 18 mm wide, hub about 4 mm below the edge, 20 mm or more of room inside the teeth |
| Battery holder | Up to 77.5 x 41 mm and 20.4 mm tall, wires at its ends |
| Circuit board | Up to 70.5 x 50.3 x 1.6 mm |
| Display, 0.96 inch, 4 pins | 27 to 27.7 mm wide, up to 28 mm tall. The glass starts 3.5 to 5 mm below the board's pin edge |
| Distance sensor | Up to 45.5 x 20.5 mm, eyes 26 mm apart |
| Ball casters | 15 mm tall, 22 mm wide, screws 15 to 16 mm apart |
| ESP32 | Pin rows 25.4 mm apart. With 22.86 mm the small modules under it don't fit |

## Level casters

The two balls sit 0.3 mm above the lowest point of the wheels: level to the eye, but the wheels always carry the robot. In the simulator, casters at exactly the same height took so much weight off the wheels that it couldn't drive straight, and 0.2 mm lower it didn't move at all.

## Strength estimates

From computer simulation, for a typical PETG print. The number is how many times stronger the part is than the load needs.

| Case | Estimate | Target |
|---|---|---|
| Landing on a paw | 2.86 | 2 |
| Landing on a caster | 4.8 | 2 |
| Falling over without paws, on the back edge | 2.8 (rough) | 2 |
| **Falling off a table** | **0.12, breaks** | 2 |

Use it on the floor, not on a table.

# 3D design

> **Draft: don't print yet.** The strength estimates for ordinary falls now pass, but the sizes of several boards are still estimates, so holes may not line up. Measure yours first (see [docs/match-your-robot.md](../docs/match-your-robot.md)). Two battery fuses and an automatic motor cutoff are now included, but nobody has built or tested them. Have someone qualified check the design before you use it.

The live design, with 3D view, building steps and tests: https://claude.ai/artifact/2vArvksj3PrHPGjsEa8Tik (only its owner can open it unless it's shared).

| Folder | What's in it |
|---|---|
| `print/` | STL of each printed part, laid on its printing side, and a 3MF with print settings. All marked DRAFT |
| `cad/robot.step` | The whole robot for Fusion, FreeCAD, SolidWorks and others |
| `source/` | The design's own source files, as text |
| `pictures/` | Pictures |

These files are a copy of version 1798292264-1079. When the design changes, they need exporting again, and `simulator/robot.json` needs its new weight.

## Print settings

PETG, one of each part, laid flat as the files are.

| Part | Walls | Infill |
|---|---|---|
| Frame | 5 | 20% |
| Base plate | 6 | 30% |
| Face plate | 4 | 100% |
| Goggles | 4 | 40% |
| Battery clamp | 5 | 40% |
| Training bumpers | 5 | 40% |

## Strength estimates

These come from computer simulation. Nothing has been printed or tested. The number is how many times stronger the part is than the load needs.

| Case | Estimate | Target |
|---|---|---|
| Landing on a training bumper | 3.03 | 3 |
| Bumper nut in the base plate | 3.14 | 3 |
| Fall on the back edge, no bumpers | 4.03 | 3 |
| Fall on the front, face plate edge | 3.08 | 3 |
| Fall on the front, frame arm | 3.30 | 3 |
| Base joint (two screws and hook), landing on the back bumper | 3.25 | 3 |
| Base joint, landing on the front bumper | 3.54 | 3 |
| Lifted and shaken | 12.7 or more | 3 |
| Battery clamp | 2.07 | 2 |
| **Fall off a table** | **0.54, fails** | 2 |

Use it on the floor, not on a table.

![The robot](pictures/robot.png)

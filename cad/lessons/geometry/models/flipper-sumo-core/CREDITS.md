# Flipper Sumo · Core Set 45544

[David Luders’ Flipper SumoBot](https://ev3lessons.com/RobotDesigns/instructions/Flipper.lxf) © 2020 EV3Lessons.com. Adapted and redrawn by Brick Studio under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [LDraw part authors and licences](../../../../../ldraw/AUTHORS.md).

[Build](BUILD.md) · [Parts and cables](../../../../../robots/flipper-sumo-core/PARTS.md) · [Program](../../../../../robots/flipper-sumo-core/PYTHON.md)

## Changes for one Core Set

The [Home guide](../flipper-sumo/CREDITS.md) explains the revised assembly order, front rail, raised EV3, wiring and original ports. This build keeps the EV3 one hole higher. It uses the same first 35 drawings. Steps 36–101 show the new fork, supports, sensor, wheels and finished chassis. Steps 102–112 show battery service on this chassis.

* Replace the double joint with two triangles on short axles. Use two 12-tooth bevel gears. Align the teeth before closing the pivot and leave a little play. The new fork starts 8.41° lower and rises about 14 mm at the tip for 15° of motor travel. The equal gears give less lifting torque than the original reduction.
* Fit one 56 × 28 mm tyre per side, with the rim’s cross socket facing the motor. Two bushes locate each wheel and a third retains it. The wheel centres are 136 mm apart. The axle rises 6.4 mm. Move the rear rollers two holes back and one down on the bent beams.
* Fit the ultrasonic sensor on the upper cross axle beside the three-pin beam. Keep the eyes clear. Use the Home version for remote control.
* Leave the rechargeable pack in place to charge it. For six AA cells, work with a helper and leave port 4 connected. Release the other four plugs only if the cables pull tight.

| Device | Port | Cable | Drawing |
|---|---|---|---|
| Fork | A | 25 cm | Red |
| Left drive | B | 25 cm | Blue |
| Right drive | C | 25 cm | Orange |
| Colour sensor | 3 | 25 cm | Yellow |
| Ultrasonic sensor | 4 | 35 cm | Green |

## Rebuild from the repository root

Use the drawing environment in [cad/README.md](../../../../README.md). Edit the shared steps in the Home source or edit the Core changes in core.json and changes.ldr. The generated plan uses the same placement IDs. Keep the Home drawings current before exporting.

```sh
model=cad/lessons/geometry/models/flipper-sumo-core
python "$model/generate.py"
python tools/prepare_drawings.py
python "$model/finish_views.py" --plates --output build/core --draw build/lib --only cover,36-101,112
python "$model/finish_views.py" --output build/core --draw build/lib
python "$model/finish_views.py" --service --output build/core --draw build/lib
python "$model/export.py"
python "$model/../buildsteps.py" flipper-sumo-core --check
python "$model/export.py" --check
```

For captions alone, keep the checked pictures. After generate.py, run
`python "$model/../buildsteps.py" flipper-sumo-core --output build/core`,
then `python "$model/export.py" --reuse-plates` and repeat with `--check`.
For a partial drawing rebuild, start with the complete output above. Pass the changed plate
numbers to `--only` (for example `--only 45,46,76,80,82,86,112`). For step 111
run the service command with `--only 111`. Repeat the export and both checks.
The Core plate command places the orientation marks above the gears and wheels,
clear of the detail numbers even with enlarged text.
Use Python 3.12, NumPy 2.3.5, Pillow 13.0.0, Open3D CPU 0.19.0, Node.js 24.22.3
and the pinned LDraw 2026-11 archive.

Keep the flipper-sumo-core entry in studio/guides/lessons/ev3lessons.yml in sync with public.yml. Run tools/inventory.py after updating the guide.

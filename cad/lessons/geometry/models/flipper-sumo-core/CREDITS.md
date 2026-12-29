# Flipper Sumo · Core Set 45544

[David Luders’ Flipper SumoBot](https://ev3lessons.com/RobotDesigns/instructions/Flipper.lxf) © 2020 EV3Lessons.com. Adapted and redrawn by Brick Studio under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [LDraw part authors and licences](../../../../../ldraw/AUTHORS.md).

[Build](BUILD.md) · [Parts and cables](../../../../../robots/flipper-sumo-core/PARTS.md) · [Program](../../../../../robots/flipper-sumo-core/PYTHON.md)

## Changes for one Core Set

The [Home guide](../flipper-sumo/CREDITS.md) explains the revised assembly order, front rail, raised EV3, wiring and original ports. This build keeps the EV3 one hole higher. It uses the same first 35 drawings. Steps 36–101 show the new fork, supports, sensor, wheels and finished chassis. Steps 102–111 show battery service on this chassis.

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
python "$model/../buildsteps.py" flipper-sumo-core --output build/core --draw build/lib --only cover,36-101
python "$model/finish_views.py" --output build/core --draw build/lib
python "$model/finish_views.py" --service --output build/core --draw build/lib
python "$model/export.py"
python "$model/../buildsteps.py" flipper-sumo-core --check
python "$model/export.py" --check
```

Keep the flipper-sumo-core entry in studio/guides/lessons/ev3lessons.yml in sync with public.yml. Run tools/inventory.py after updating the guide.

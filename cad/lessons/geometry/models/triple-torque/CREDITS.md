# Triple Torque Battlebot

[David Luders’ original model and building sequence](https://ev3lessons.com/RobotDesigns/instructions/TripleTorqueBattlebot.lxf) © 2020 EV3Lessons.com. Redrawn by Brick Studio with [parts from LDraw.org](../../../../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0. This adaptation retains [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Changes from the original

The [93-step guide](BUILD.md) builds the lift and the two mirrored drives separately. It installs the wheel axles from the inside before joining the motors. Both 36-tooth gears have their tooth gaps centred on the 12-tooth pinions. The tyres sit centrally on their rims. Each wheel has two half bushes between its rim and outer bearing and one outside the rim. The two 9-hole fork extensions follow the slopes of their arms.

The ultrasonic bracket points forward to give its plug room behind the sensor. Its cable goes in before fitting the controller. Two blue friction pins replace the loose studded axles and a 9-hole rear support replaces the 7-hole one. The controller uses A for lift, B for left drive, C for right drive, 1 for right colour, 3 for left colour and 4 for range. The drawings show one possible route for each flat cable with both EV3 plugs. `check_build.py` measures the length from tip to tip, the bends and the distance to the parts and the other cables. Keep spare length looped clear of the moving parts.

The kit uses 117 pieces and six cables. One 45544 needs one additional large motor and one additional colour sensor. A second 45544 or a 31313 supplies both. The 45544 already has the four 25 cm cables and two 35 cm cables. Its 50 cm cable is spare.

Install the rechargeable battery or six AA batteries at step 86. Keep the loop from the ultrasonic sensor ahead of the descending EV3. The final service section follows the 93 building steps. It lifts only the EV3, leaving all six leads connected. The two front supports and the rear beam stay on the chassis. The drawing shows 64 mm of lift to expose the battery lid.

## Source and reproduction

The original LXF has SHA-256 `43b29e57ca5f2a12842629f9aa2c716c4781f9b8c25e929cdb3e34f2715a9710`. Surviving part IDs in [model.ldr](model.ldr) are the source Part refID plus one. IDs 133 and 134 replace 1 and 19. ID 135 replaces 26. Each step in [plan.json](plan.json) lists source stages or a new cable or inspection step. A motor appears as its case and drive hub, and a cable as its two plugs.

Run these commands from the repository root. The reference build uses LDraw 2026-11, offline archive SHA-256 `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`. The service drawings use Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, PyYAML 6.0.5, Open3D 0.19.0, Node.js 24.22.3 and DejaVu Sans Bold.

```sh
model=cad/lessons/geometry/models/triple-torque
generator=cad/lessons/geometry/models/buildsteps.py
out=build/triple-check/review/triple-torque
python tools/prepare_drawings.py
mkdir -p build/parts
python cad/lessons/geometry/models/partpics.py build/lib build/parts triple-torque:95656-71 95656-71
python cad/step_plan.py "$model" --step right-wheel --output build/right-wheel.ldr
python "$generator" triple-torque --draw build/lib --output build/detail --only 28,48,67,71,86,batteries
python "$generator" triple-torque --draw build/lib --output "$out"
python "$generator" triple-torque --draw build/lib --output "$out" --visibility
python "$generator" triple-torque --check
python ldraw/check.py "$model"
python tools/hole-marks/check_shapes.py
python cad/lessons/geometry/check.py ldraw/used-parts.zip "$model/model.ldr"
python tools/routine-check/battery.py "$model/model.ldr"
python "$model/check_build.py"
python tools/routine-check/routine.py "$out/order.ldr" "$out/reader.json" --library ldraw/used-parts.zip --sets 45544+31313
```

The optional battery picture is in `build/parts/95656-71.webp`. Copy it to `studio/guides/own/parts/` and run `python studio/guides/lengths.py ldraw/used-parts.zip`.

The full export writes BUILD.md and public.yml, a numbered order.ldr, reader.json, the cover and steps/*.png. Keep BUILD.md and public.yml beside the editable sources and replace the contents of the `triple-torque` entry in `studio/guides/lessons/ev3lessons.yml` with public.yml. Put the steps in studio/guides/lessons/cad-tracked and the cover in studio/guides/lessons/cad-covers.

## Interpreting the checks

The battery checker tests the closed chassis. Both battery types fit and the charging socket stays accessible, but the motors block direct removal. The build check measures the rechargeable battery against the tyre contact plane and tests the leads at both heights of the EV3. Check the grip needed to release eight pins and the flexibility of the loops on real bricks.

The routine checker does not model electrical connections. At 74, 87–88 and 90–91 it reports the twelve plug bodies as loose and compares the trays to individual plugs. At 1, 21 and 41 it compares the single motor in each tray to the case and hub separately. The [build check](check_build.py) verifies every plug against the receiving socket transform, counts each lead at its first end, pairs each motor with its hub and compares each tray by part and colour. It maps the four documented axle-to-bush connections at 67–68 to their row numbers in the exported order.

The gear check samples one tooth pitch at seven depths. The simplified tooth outlines can overlap by about 0.08 mm while turning. The guide calls for a free-turn check of each wheel at 39 and 59. The unloaded fork sweep is sampled at one-degree intervals through 10°. Start near 7 mm tip clearance. Physical checks remain necessary for friction, cable slack under movement, colour readings over the actual border and stopping distance.

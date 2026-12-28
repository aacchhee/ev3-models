# Rebuilding Endeavour

[Guide and parts](../../../../../robots/endeavour/GUIDE.md) · [Source and credits](CREDITS.md)

Edit `model.ldr` for the final positions and `plan.json` for the sequence,
translations, camera directions, sections and leads. `author.ldr` preserves the
converted original. Each original part ID equals the LXF Part refID plus one.
The [original file](https://ev3lessons.com/RobotDesigns/instructions/Endeavour.lxf)
contains no assembly steps. The building order is by Brick Studio.

* Part 57 enters from the robot's left so its collar stays outside the beam.
* Part 53 sits centrally in the colour sensor bracket. Axle 20 seats against
  the outer bush like axle 30 on the opposite wheel.
* Part 89 adds the missing ball to the caster. The ball is in set 45544.

One EV3 Education Core Set 45544 supplies all 85 pieces and seven leads.
The 89 LDraw placements include three motor hubs and one touch button as
individual shapes. The trays count those shapes with their parent devices.
The brick faces positive X, the robot's left is positive Z and down is positive Y.
Cable paths use LDraw units (0.4 mm). They indicate the route between the two
plugs. The flexible leads bend in use and spare length folds behind the brick.

## Environment

Run commands from the repository root. Tested with Python 3.12.14,
NumPy 2.3.5, SciPy 1.17.0, Open3D 0.19.0, Pillow 13.0.0, PyYAML 6.0.3,
DejaVu Sans, Node.js 24.22.3 and the repository's pinned ev3-libs.
The renderer reads the checked-in LDraw 2026-11 subset
`ldraw/used-parts.zip` (SHA-256
`c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`).
For a source comparison, save the credited original as `build/Endeavour.lxf`
(SHA-256 `33e96c36badee57228b3426b07c887f081f44f866e5be3ee7975b9a87c35321f`).

## Draw

```sh
e=cad/lessons/geometry/models/endeavour
out=build/endeavour
g=studio/guides/lessons
python tools/prepare_drawings.py
python cad/step_plan.py "$e" --step mount-touch --output build/partial.ldr
python "$e/generate.py" --output "$out" --only touch-tip,31
python "$e/generate.py" --output "$out" --images
```

The last command draws all 62 plates and both covers. Use `--covers` alone
for the two covers. Without image options the generator writes the reader
chapters, build notes, `reader.json` and `staged.ldr` to the output folder.
The last two files pair each tray with the physical parts added at that step.
`final-check` is the fully wired robot. Subsequent views show battery access.

## Publish and verify

Inspect the new drawings before copying. Keep the original preview page.

```sh
cp "$out"/steps/endeavour-step-*.png "$g/cad-tracked/"
cp "$out/endeavour.png" "$g/cad-covers/endeavour.png"
cp "$out/endeavour-drive.png" "$g/cad-drive/endeavour.png"
cp "$out/public.yml" "$out/BUILD.md" "$e/"
python tools/rover_guide.py endeavour --original build/Endeavour.lxf
python tools/rover_parts.py endeavour --original build/Endeavour.lxf
python "$e/generate.py" --output "$out" --check
python ldraw/check.py "$e"
python cad/lessons/geometry/check.py ldraw/used-parts.zip "$e/model.ldr"
python "$e/check.py"
python tools/hole-marks/check_shapes.py
python tools/routine-check/count_guide.py "$out/reader.json" --sets 45544
python tools/routine-check/routine.py "$out/staged.ldr" --library ldraw/used-parts.zip --sets 45544 --json "$out/routine.json"
python tools/rover_parts.py endeavour --original build/Endeavour.lxf --check
python tools/rover_guide.py endeavour --original build/Endeavour.lxf --check
python -m unittest discover -s tests -p test_endeavour.py
python -O -m unittest discover -s tests -p test_endeavour.py
node -e "const c=require('./cad/lessons/credits.cjs'); c.check('build/endeavour/steps'); c.check('build/endeavour')"
```

The visibility check tests the exposed pin tips, receiving holes, new parts
and plug arrows across both views. It measures the length and the bends of
every flat cable, and its distance to the parts and to the other cables, with
the deeper rechargeable battery installed. The cables of steps 38 and 39 are
measured before the EV3 is lowered. Real cables may lie differently. Inspect each tyre's grip on the rim separately from
its running clearance beside the beam. Mount sensors on their loose beams
and complete each wheel before joining those units to the chassis.

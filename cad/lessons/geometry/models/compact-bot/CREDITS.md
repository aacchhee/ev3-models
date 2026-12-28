# Compact Bot

[Build the robot](BUILD.md) · [Original LXF by Brian Wheeler, Hoosier Girlz](https://ev3lessons.com/RobotDesigns/instructions/compact-bot_ball-caster.lxf)

© 2020 EV3Lessons.com. Redrawn by Brick Studio under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
[LDraw contributors](../../../../../ldraw/AUTHORS.md) supply the part geometry under CC BY 2.0 and 4.0.

The original ball-caster file contains a completed model with 101 bricks and 108 component placements. It supplies the plugs and the caster socket. Brick Studio added the ball, two wheel retainers, a spacer option, cable routing, assembly order and drawings. The source view is retained in the reader at step 60.

## Parts and options

| Build | Parts excluding cables | 25 cm leads | Total |
| --- | ---: | ---: | ---: |
| Gyro on port 2 | 100 | 4 | 104 |
| Red spacer in place of gyro | 99 | 3 | 102 |

One [45544 core set](https://le-www-live-s.legocdn.com/sc/media/files/element-surveys/ev3/45544_element_survey-e40199b2a68b9ce583e2ad99844ce865.pdf)
contains the ball, four 25 cm leads and two dark tan 3L studded axles (LEGO element [6031821](https://www.bricklink.com/catalogList.asp?q=6031821), part 6587). Add one large motor 95658 from another 45544 or Home 31313. Keep the studs facing out. Plain 3L axles sit flush in the legs, and the motor prevents pushing them out from behind for battery changes.

One motor comprises a case and a red hub in LDraw. Each pair of plugs counts as a single lead, taken when its first end is fitted. IDs 1–108 preserve the placements in [author.ldr](author.ldr). ID 109 is the steel ball. IDs 113 and 114 are half bushes. For the spacer build, [without-gyro.ldr](without-gyro.ldr) provides IDs 110–112 in place of the sensor, its three fasteners and its lead. Follow step 38 or steps 39–41, then resume at 42. Skip 59 with the spacer.

## Reproduce and inspect

Use the repository [drawing setup](../../../../../DRAWINGS.md) with Python 3.12.14, Open3D 0.19.0, SciPy 1.17.0, NumPy 2.3.5, Pillow 13.0.0, PyYAML 6.0.5, Node.js 24.22.3 and the DejaVu Sans Bold font. Run from the repository root. The renderer uses the checked-in LDraw subset. The example uses a fresh scratch folder so the two options and the published plates stay separate.

```sh
model=cad/lessons/geometry/models/compact-bot
builder=cad/lessons/geometry/models/buildsteps.py
python tools/prepare_drawings.py
python "$builder" compact-bot --draw build/lib --output build/compact
python "$builder" compact-bot --draw build/lib --output build/compact --visibility
python "$builder" compact-bot --draw build/lib --output build/one --only wheel-locks
python cad/step_plan.py "$model" --option spacer --step test --output build/spacer.ldr
python cad/lessons/geometry/check.py ldraw/used-parts.zip --root build/compact build/compact/order-*.ldr
python "$builder" compact-bot --check
python tools/routine-check/battery.py build/compact/order-*.ldr
python "$model/verify.py"
```

Use `verify.py --lxf path/to/compact-bot_ball-caster.lxf` to check the credited original too.
Edit [plan.json](plan.json), regenerate `BUILD.md` and `public.yml` with `python "$builder" compact-bot`, and replace the Compact Bot entry in `studio/guides/lessons/ev3lessons.yml` with the generated section. Review the scratch output before copying its cover to `studio/guides/lessons/cad-covers/` and its numbered PNGs to `studio/guides/lessons/cad-tracked/`.

For battery service, steps 61–62 release the supports and lift the brick. Step 63 uses `restore` to show the assembled state of `test` after following the referenced fitting and wiring drawings again. It uses the selected gyro or spacer and requires no new pieces.

## Geometry checks

LDraw uses 0.4 mm per unit. The front is +X and the robot’s left is +Z. A drives the middle attachment. B and C drive the left and right wheels directly. The two drive cases have the same orientation, so both motors use the same forward sign. The drive centres are 160 LDraw units (64 mm) apart and the tread centres are 295 units (118 mm) apart. Each 56 mm tyre contacts the ground. The steel ball sits 7.5 units higher in the level model, so the chassis settles about 1.4° towards the rear over a 300-unit wheel-to-ball distance.

Each 8L stop axle goes through a rail, a motor hub, a grey bush and a rim. The outward cross socket ends 17.5 units before the axle tip. A 10-unit half bush sits against the rim and leaves 7.5 units outside. The sweep check compares radial and axial coordinates sampled on the rims and tyres against the fixed parts. The flexible tyres grip their rims. The sections in steps 55–57 show the rim at its central socket so both bushes remain visible. Check floor contact with each battery fitted.

The drawings show one possible route for each flat cable with both EV3 plugs. `verify.py` measures it against both battery shapes and the other leads, with the front plugs seated, pulled out and loose. It also checks the ribbons against the swept cylinders of the wheels and middle beam and the charging plug path. From tip to tip A, B and C take about 22, 22 and 24 cm, and the gyro 22 cm, all within the 25 cm leads. Keep the flat cables against the tops of the side motors and the excess behind the brick or above the motors. CAD checks cannot determine the actual stiffness of the leads, wheel drag or the loaded caster contact. Check those on the physical build.

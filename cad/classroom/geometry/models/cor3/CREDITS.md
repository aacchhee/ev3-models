# COR3 · sources and rebuilding

Original design by Michael Buss Andersen. [Original building guide](https://ev3lessons.com/RobotDesigns/instructions/COR3.pdf) © 2020 EV3Lessons.com. Redrawn by Brick Studio, with parts from LDraw.org under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Individual LDraw authors and terms](../../../../../ldraw/AUTHORS.md). The original and these adaptations retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Build from the [numbered drawings](BUILD.md). The [50 original pages](../../../../../studio/guides/lessons/ev3lessons/cor3/) remain as a separate reference. Their photos and diagrams describe the designer's version. PDF thumbnails show the original for comparison. Use the numbered drawings for the changed drive, mounts and wiring. The tool instructions are independent of the PDF trays.

| Original pages | Changes in the numbered adaptation |
| --- | --- |
| 1–2 | Same core set. The base includes the two inputs, two large motors and one medium motor. |
| 3–15 | Assemble the sides separately and join them lying flat. Move the colour sensor forward by two studs for plug clearance and extend the button with an axle and bush. Both sensors sit on 2L and 3L beams, pins and a red 2L axle in place of the original axles, cross blocks and round sleeves. One 5L axle with three bushes ties the rear lugs of the two large motors in place of the chain of black connectors and red axles (original steps 18–21). Connect the buried sockets before closing the sides. |
| 15–18 | Use two 12-tooth double bevels followed by two 16-tooth spur gears in place of the four knob wheels. The two ratios are both 1 to 1. The first bevel sits right at the motor hub and one bush holds it there, so the black cross block that carries the longer original shaft in front of the motor (original step 25) and the long axle with stop that holds this block on the colour side (step 27) are left out. |
| 19–31 | Use direct 8L wheel axles with bushes in place of the two large spacer gears and their four black pins. Two black pins and a red 2L axle hold the caster cup in place of two axles with stops and one blue axle pin. Shift the flat frames two holes back for tyre clearance. Keep the lower rear frame and caster. Install drive leads before the upright rear frame and both wheels before their bearings and white guards. |
| 32–36 | One upright 5L beam on each side joins the rear white upright directly to the EV3 and ends 8.4 mm above the tyre. It replaces the folding clamps and the bent 9L beam, whose tip ends just above the tyre. Each 5L beam has one black pin at either end, where the original has two pins at the white upright. The outer white L-beams sit one hole further back for this. Pull off both 5L beams before lifting off the EV3. Route leads away from the tool and its teeth. |
| 37–41 | Collector, steps 99–115. Two red elbows and stacked bars replace the original rectangle. |
| 42–47 | The original dispenser is shown only in the original PDF. The two 11L forks at steps 116–131 are a new alternative. |
| 48–49 | Hook, steps 132–139. Fit a 3L finger pointing inwards. Both top half bushes go inside the arm on all three tools. |
| 50 | Original author credit retained. |

Apart from the changes in the table, a page by page comparison found the pins of the original at every joint of the base. This includes two long pins on each side of the medium motor (steps 6 and 32), the second hold of each red arm on the gear shaft or the long pin through the black 3L beam (steps 41 and 44) and the black pin in the rear corner of each flat frame (step 68).

The new wiring steps 22–23, 36, 59 and 92–97 have no equivalent cable diagram in the original. Steps 76–82 combine both sides from pages 27–30. Steps 83–85 show the touch side on page 30 and 86–88 show the colour side on page 28. Step 90 shows the USB side (original pages 35–36) and step 91 the speaker side (pages 33–34).

## Wiring and motion

B drives the wheel on the button side directly and C the one on the colour side. Seen from behind the robot, the button side is on the left. Input 1 is the button, 4 is the downward colour sensor. The medium motor on A drives the tool. Use 25 cm leads on A and 1, 35 cm on B and C and 50 cm on 4. Lead colours in the drawings are trace colours. Lead 1 runs between the two large motors, behind the medium motor and over the three bushes, and comes up behind the brick. It goes in at step 36, before the sides are joined. The direct run to port 4 takes about 24 cm, too tight for a 25 cm lead, so the 50 cm lead makes one loop behind the brick. Keep some slack at every plug.

Colours in the cable drawings label the individual runs and the badges name the EV3 port of each lead. Loose loops indicate where to hold spare length. Final runs use rigid 933c01 plugs seated in the socket frames. The latch faces down on the button, forward on the colour sensor and up on the three motors and on every EV3 port. The close-ups at 22, 23, 59 and 92–96 show each plug before and after seating. To unplug, press the latch and pull the plug.

The leads are drawn flat, 6.4 × 2.4 mm (16 × 6 LDU). This is the cable exit of the LDraw plug, not a measurement of a real lead. On a straight lead the two latches sit on [opposite faces along the same edge](https://philohome.com/nxtcables/nxtcable.htm). Each run in [flat_cable.py](../../../../flat_cable.py) shares the twist this needs evenly along its length. The nearest flat runs pass the model by 1.4 LDU on A, 2.5 on 1, 2.6 on B and C and 4.1 on 4. Including both plugs they measure 19.3 cm on A, 25.7 on B, 27.5 on C, 21.3 on 1 and 47.8 on 4, so every lead has at least 2 cm to spare. The tightest drawn bends have a radius of 13 LDU (5 mm) on B and C and 14 LDU on A. Real leads bend and sag differently. The cable checks sample the flexible runs, their insertion paths and the room to press each latch. Verify latch engagement, bend radius and slack by hand, especially at the colour sensor, the battery and the two large motors. The rear edge of each tyre clears its flat frame by 40 LDU (16 mm) through a full turn in the model. Check for rubbing with both wheels off the ground and power off.

At steps 24–26 and 36–37 the colour side lies flat with its white L-beams down. It rests on the large motor and the colour sensor, and the medium motor unit, the rear axle and the second side are lowered onto it from above. Nothing has to be held in the air. The outer 16T gear keeps the short gear shaft in place from step 35 on.

For hand counting, remove the complete tool with power off. Turn the drive backwards from the bare red sleeve only, leaving the teeth untouched. The ratio is 1 to 1 in both directions. Stop at resistance. The mounted arms cannot complete a full revolution.

Set the long arm about 34° ahead of vertical by turning a sleeve with power off. Seen from the button side, the arm then covers the top front corner of the dark grey block and leaves the bottom corner showing. In the model this holds from 29° to 39°. All three tools stay clear of the base when the 15° stroke starts at the lower end of that range. Lower the arm by 15° to about 19° from vertical and return to the mark. If anything rubs or catches, stop, press both arms fully into their sleeves and try again.

Clockwise motion seen looking into the medium motor hub drives the lower transverse shaft through the bevels. The spur pair reverses the transverse rotation, lowering the tool. The program uses a short positive 15° stroke followed by equal negative travel. It has no automatic homing or load sensor. Verify how to stop the program on the chosen EV3 runtime before attempting a powered check. Stop for wrong motion or binding. Enter is sampled only at launch. The program does not poll Back. Outputs release when the program ends. Before another run, power off and return the arm to the start mark. Verify direction, free travel and cable slack with real bricks before relying on the motion.

[The example](../../../../../examples/ev3lessons.py) checks the motor sizes, samples Enter once, then checks for three connected motor encoders before any movement. Check the hardware sizes against the [profile](../../../../../robots/cor3/profile.json) before running. An encoder reading alone cannot distinguish the intended sizes. It checks the bumper before rolling and again before dipping. Contact at the second check cancels the dip and the reverse drive. There is no continuous collision sensing. Only run on an open, level floor. Keep fingers away from the gears. To change the sockets use the same assignments in the profile and program. In the code, left is the button side and right the colour side.

```python
from ev3lessons import Cor3Wiring
from models import robot_for

wires = Cor3Wiring(left_motor="C", right_motor="D", tool_motor="B",
                   bumper=3, floor_sensor=2)
Robot = robot_for("cor3", ports=wires.ports())
```

## Batteries

The guide uses the rechargeable pack. Six AA batteries are the backup, and both fit. The charging plug goes in from behind, below ports 1 to 4. In the model the way to the socket is free over 30 mm with every tool and all five leads fitted. Lead 1 passes it at 18 LDU (7 mm) and the nearest piece at 20 LDU (8 mm).

The motors cover the AA lid from below, so the EV3 has to come off. Steps 140–145 show how, with our own drawings. After unplugging the five leads, pull off the two upright 5L beams (90, 91) and lift the EV3 off its two tan pins. Only the two tan pins and the upper pin of each beam hold it. No other piece moves, and a fitted tool can stay on. The leads have too little length to spare to turn the EV3 over while plugged in. By estimated weights the robot stands on its wheels and ball without the EV3. These six steps add no pieces and count apart from the 139 building steps.

## Parts

[Inventory by design and colour](stock.csv) counts solid placements. The 95646c01 EV3 assembly contains the 95656 rechargeable pack. Both pieces are in 45544. The assembly is one LDraw placement, so a loose-piece count including the separate pack adds one to each total. The AA cover stays off. Each motor, sensor, wheel rim, tyre, ball and cup counts separately. The five routed leads are counted separately from the LDraw placements. Substituting a different colour of the same mould is fine. The part boxes show one step's new parts. A step joining previously built units reuses them.

| Version | Solid placements | Leads | Total |
| --- | ---: | ---: | ---: |
| Bare base | 178 | 5 | 183 |
| With collector | 204 | 5 | 209 |
| With forks | 198 | 5 | 203 |
| With hook | 183 | 5 | 188 |

The leads are common to all four builds.

| Lead length | 45544 stock | Used | Sockets | First shown |
| --- | ---: | ---: | --- | --- |
| 25 cm | 4 | 2 | A and 1 | 23 and 22 |
| 35 cm | 2 | 2 | B and C | 59 |
| 50 cm | 1 | 1 | 4 | 22 |

One 45544 covers any one row of the assembly table. Holding the sleeve, pull each arm straight out sideways. First slide both collector bars off the blue pins. Reuse the parts. To keep all three tools assembled at once, add six half bushes (32123) and two 2×4 bent beams (32140) in any colour.

## Recipe

The verified LDraw library is release 2026-11. The [preserved archive](../../../../../ldraw/used-parts.zip) has SHA-256 `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`. The saved PNGs are [here](../../../../../studio/guides/lessons/cad-tracked/) with filenames beginning `cor3-`.

The drawings used Python 3.12.13, NumPy 2.3.5, SciPy 1.17.0, Open3D CPU 0.20.0, Pillow 13.0.0, DejaVu Sans and Node 22.24.0. Software checks used ev3-libs 1.1.1. Run from the repository root using the [drawing dependencies](../../../../README.md#regenerating-pictures). The LDraw files contain the placements. Edit [plan.json](plan.json) for the steps, translations, cable paths and views. Its `upsideDown` list names the steps drawn with the base rolled onto its top, and `lying` those drawn with the colour side flat on the table. Their pulls, arrows and cameras stay in upright coordinates. A loose lead marked `threaded` already passes between pieces, so the fit check tests it as drawn and not along the pull. `crossed` names the fitted leads that stay visible, pale, while another one is plugged in or routed over or under them. `fixedRoutes` names those `routes` of a step that nobody touches in it, so they are pale too. `apart` holds the pieces that come off in the battery section, with their distance and arrows. Steps marked `optional` 1 to 3 belong to the tools and 4 to the battery section, which goes into the base reader as its only extra section. Replaced steps have new IDs. Part IDs 23 and 30–33 were retired with the earlier sensor spacers, 65 with a bush on the tool shaft, and 163, 165, 167–170, 172, 174 and 176–179 with the earlier brick clamps. Additional sources each start from the bare base. The [plan standard](../../../../../STEP-PLANS.md) explains how to split or reorder steps.

```sh
model=cad/classroom/geometry/models/cor3
python tools/prepare_drawings.py
python ldraw/check.py "$model"
python tools/hole-marks/check_shapes.py
python cad/step_plan.py "$model" --step transverse-output --output build/cor3-output.ldr
python "$model/generate.py" --only transverse-output,69-71 --output build/cor3-preview
python "$model/generate.py" --images
python "$model/generate.py" --check --bundles build/cor3
python "$model/check_fit.py"
for version in base collector fork hook; do
    python tools/routine-check/routine.py "build/cor3/$version/model.ldr" --library ldraw/used-parts.zip
done
python -m studio.guides.catalogue
python tools/inventory.py
python tools/inventory.py --check
python -m unittest tests.test_cor3 tests.test_ev3lessons
python -O -m unittest tests.test_cor3 tests.test_ev3lessons
```

The guide generator writes the build notes, stock, base reader, translated chapters and set notes. Use `--images` to rebuild the cover and every step. A preview with `--output` leaves saved illustrations alone. Each bundle contains the base, the selected tool (if any), the corresponding pictures and a reader with just those steps. The base bundle also has the battery section. For the shared checker, references in the assembly guides retain the original full-guide number on each illustration.

The sloped recess above the large motor on the button side lets the medium lead pass below the rechargeable pack. Do not trap it on the high end of the motor. The pack sits 3 LDU above the highest motor surface, with 0.5 LDU nominal clearance at the rear elbows.

The powered tool is carried on a single transverse axis. The red sleeves and their cross axles transmit torque to both arms. Build each arm on the table, including both spacers, before inserting its axle into a sleeve. The hook finger is free at its inner end.

The two motor lugs, nested triangles and caster have stacked bores. The visibility report includes buried surfaces even after the outside entry hole is visible. Use the green entry mark and seated section together. The fit check also treats every pin and axle as a joint and rejects any unit that could still turn or slide on them, such as one held on a single line of pins. Only the two gear shafts with the mounted tool and the two rear sleeves may turn. The front is also checked before the wheel guards tie it together. It also samples the way out of both 5L beams and of the EV3 against the base, the hanging leads and each tool, and the room for the charging plug. Motion and clearance checks use nominal geometry. No physical build is recorded.

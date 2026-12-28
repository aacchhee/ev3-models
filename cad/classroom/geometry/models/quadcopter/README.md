# Quadcopter

[Airframe guide](BUILD.md) · [Separate controller](controller/BUILD.md)

Both builds are for display only. Keep them switched off, with every socket and
battery holder empty and the covers fitted. Never turn the blades by hand or by motor.
With the numbered ports nearest the viewer the simulated labels are front A,
rear B, left C and right D. The gyro is part of the airframe. A program can leave
out its input 2. The controller has no link to the mixer.

## Source and parts

Adapted from [Quadcopter](https://ev3lessons.com/RobotDesigns/instructions/Quadcopter.pdf)
and [Controller](https://ev3lessons.com/RobotDesigns/instructions/Controller.pdf)
by Sanjay Seshan and Arvind Seshan, © 2020 EV3Lessons.com.
Redrawn by Brick Studio with parts from LDraw.org (CC BY 2.0 and 4.0).
These adaptations retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The original pages in the web guide accompany the drawings for comparison.
Follow the drawings and parts boxes for the assembly order.

Two 45544 core sets cover both builds at once. Colours may vary. An airframe alone
requires 185 pieces. With only one set, borrow two more large motors, six 9-hole
beams (40490), one 5 × 7 frame (64179), four connectors (32034), four knob wheels
(32072), four black 6 × 4 bent beams (6629), four 8-tooth gears (10928) and two
40-tooth gears (3649). The optional 51-piece controller fits one set by itself.

## Assembly notes

* The parts sit where the original puts them. Both builds need only the two sets,
  no tools and no helper.
* The end with ports 1–4 is the front. Step 15 says so in the guide.
* Steps 30–51 build one arm. The parts boxes there count all four arms.
* Seen from the EV3 along any arm, the red bracket is on the left and the gears are on
  the right. The blades rest diagonally with their tips bent clockwise from above, as on
  PDF page 42.
* The knob wheel on the 3L axle sits against the closing beam, as on PDF pages 26–28.
  Steps 44–48 build that beam on the table with its wheel and both small gears. Step 49
  slides it on. Its top knob then stands between two knobs of the rotor wheel.
  LDraw draws the seated pair touching by up to 0.12 mm on each side.
  check_build.py follows the wheel along its whole way in.
* The 40-tooth gear only slides on when its teeth meet the gaps of the small gear.
  Turning the red motor hub by up to half a tooth, 4.5°, lines them up. Nothing
  else moves with the hub before the gear is on.
* Steps 54, 55, 58 and 59 correspond to PDF pages 30, 32, 33 and 31. The two lower
  motor pins go into the holes on either side of the middle hole of each beam.
* The empty battery cover carries the airframe. The large gears hang 7 mm above the
  table when every pin is fully in.
* On the controller the fork of the medium motor takes a black pin in its top hole and a
  blue pin in its bottom hole, as on PDF pages 7–9. The motor then stands high enough for
  the crank. The crank is one 3L axle with two blocks that point opposite ways, page 11.
  The lower block passes 4.4 mm above the EV3 through a full turn.
* The pivot axle goes in over three steps, through a bush, the lever and a second bush.
  Each section shows how far it has come.
* The controller cannot stand on its grip. Hold it or lay it down.

## Rebuild

From the repository root, follow the [drawing setup](../../../../README.md#regenerating-pictures).
These steps use Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0, Open3D CPU 0.20.0,
Node 24.22.3 and the pinned archive in [ldraw](../../../../../ldraw/README.md).
The two commands with `build.py` update the step illustrations under
`studio/guides/lessons/cad-tracked/`, the EV3Lessons reader, the local
Markdown guides and the part lists. Run the following for both complete plans.

```sh
python tools/prepare_drawings.py
q=cad/classroom/geometry/models/quadcopter
python "$q/build.py"
python "$q/build.py" --controller
python "$q/check_build.py"
python cad/classroom/geometry/check.py ldraw/used-parts.zip "$q/model.ldr" "$q/controller/model.ldr"
python tools/routine-check/routine.py "$q/model.ldr" --library ldraw/used-parts.zip
python tools/routine-check/routine.py "$q/controller/model.ldr" --library ldraw/used-parts.zip
```

Edit the identified placements in each `model.ldr` and the pulls, cameras and
translations in its `plan.json`. The plan names a source page for each step.
The section tags identify the shaft, support and axis in LDraw. `start` and `stage` draw an
axle that is only partly in, in the main picture and in the section. A detail with `face`
looks straight at a beam and marks the holes for its `pins`. `reverse` sets the camera of
the second picture that shows those pins. Other orientation details use the seated
placements. The wrong-way example transforms only a drawing copy. Keep LDraw STEP groups
aligned with the plan, including empty groups when joining already counted units. Pass
`--reader-only` to regenerate captions and trays. To redraw just the drive axle or
inspect its seated geometry, run

```sh
python "$q/build.py" --step motor-axle
python cad/step_plan.py "$q" --step motor-axle --output build/motor-axle.ldr
```

The generic collision check treats pin 87082 as a solid rod. Its transverse
hole accepts the 5L pivot in controller steps 38–40. The supplied check verifies
that bore, the gear centres, the way in of the closing beam and its wheels, the crank
circle, blade envelopes, corner attachments, mounting pins, support planes, parts trays
and combined stock. Geometry checks cannot verify physical fit.

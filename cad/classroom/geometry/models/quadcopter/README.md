# Quadcopter

[Airframe guide](BUILD.md) · [Separate controller](controller/BUILD.md)

Keep both models switched off and all sockets empty. These builds are for display.
With the numbered ports nearest the viewer the simulated labels are front A,
rear B, left C and right D. Input 2 represents the optional gyro in the simulator.
The separate controller has no link to the mixer. For both models leave the AA
holders empty and fit the covers shown. No batteries or cables are required.

## Source and parts

Adapted from [Quadcopter](https://ev3lessons.com/RobotDesigns/instructions/Quadcopter.pdf)
and [Controller](https://ev3lessons.com/RobotDesigns/instructions/Controller.pdf)
by Sanjay Seshan and Arvind Seshan, © 2020 EV3Lessons.com.
Redrawn by Brick Studio with parts from LDraw.org (CC BY 2.0 and 4.0).
These adaptations retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The original pages in the web guide accompany the drawings for comparison.
Follow the drawings and trays for the revised assembly order.

Two 45544 core sets cover both builds at once. Colours may vary. An airframe alone
requires 185 pieces. With only one set, borrow two more large motors, six 9-hole
beams (40490), one 5 × 7 frame (64179), four connectors (32034), four knob wheels
(32072), four black 6 × 4 bent beams (6629), four 8-tooth gears (10928) and two
40-tooth gears (3649). The optional 52-piece controller fits one set by itself.

## Assembly notes

* Fit the long pins before closing the beam layers. Have an adult support the
  eight-tip rail join. Complete one loose arm at a time, steps 30–61. Each
  drawing shows one arm and its tray counts parts for **all four**.
* Use the two bracket pins as a straight sight line through the centre of
  the red hub. Set the bare motor cross to + before adding the 6L axle.
  Verify the axle end against the upright holes again before the 40-tooth
  gear goes on. If the tooth tips meet, withdraw the unmeshed gear completely.
  Align only the isolated 6L axle. Leave the gear off if it cannot slide on
  freely with the blades still. Stop at resistance. Never turn the blades.
* An adult steadies the motor with one hand. With the other, hold the
  outer lower knob between blunt, flat tweezer tips (orange, 6 mm wide,
  at most 1 mm thick). The builder backs the hub with a stiff, smooth
  3 × 6 × 50 mm plastic strip (blue) from the outer end. Fit the upper
  8-tooth gear to the loose 3L axle first to keep it from slipping through
  the upright. Its cross and the loose wheel both form an X.
* The yellow plastic strip is 1.50 × 2 × 50 mm. An adult checks its thickness
  at both ends and the middle with a zeroed caliper. Before lifting the
  loose wheel with tweezers, rest the yellow strip above
  the short axle against the inside of the upright. Keep it there with a
  fingertip while pressing the axle in with your thumb. The
  hub touches the strip on one face and the upright touches the other.
  Keep the two strips in place while seating the tan pin and lower gear.
  Pull the blue strip straight out first, then the yellow one. Check the
  gap again with the same strip. Stop if it binds, rattles or shifts the wheel.
  The nominal insertion depth in the wheel is 6.3 mm including the chamfer.
* Fit the two inner locks on loose arms. Steps 64, 65, 68 and 69 correspond to
  PDF pages 30, 32, 33 and 31. Keep the screen up and the numbered sockets
  towards you. The empty battery cover supports the centre. Use four firm
  pads under the motor cases (28 × 50 mm, nominal height 24.4 mm, adjust for contact
  without lifting the centre). Keep all four in place through the bridge
  and sensor installation, even when the drawing omits arms. Nominal floor
  clearance below the gears is 7 mm. Leave support under any sagging arm.
* On the controller, both pins of each corner engage the diagonal. The medium
  motor gets its black pin from page 7 at step 16 alongside the blue pin
  from page 8. The fork uses a 3L axle through the middle cross and a blue pin through the
  top round hole. A second mounting point at the hub keeps the motor upright.
  Align the loose motor hub with its case before fitting the red 2L axle.
  Skip steps 18–21 if the crank cannot sit straight towards the letters.
  Build the button frame separately
  to leave both sides accessible while inserting the pins and axles.
  Feed the pivot axle through one bush, the eye and the second bush in turn.
  A helper supports the EV3 underneath throughout the build. The grip touches a flat table
  along a single line and cannot balance the model. Leave the lever centred
  and the crank at rest. The lower crank block can strike the side of the EV3.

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
Tool drawings in `aids.py` use temporary boxes in the arm coordinates.
They do not add any pieces to the model or its trays. The checker verifies
tool contact, clear withdrawal paths, the cross angles, and straight insertion
of both gear pairs on every arm. Printed sizes are dimensions, never templates.
The section tags identify the shaft, support and axis in LDraw. Orientation
details use the seated placements. The wrong-way example transforms only a
drawing copy. Keep LDraw STEP groups aligned with the plan, including empty groups when joining
already counted units. Pass `--reader-only` to regenerate captions and trays.
To redraw just the drive axle or inspect its seated geometry, run

```sh
python "$q/build.py" --step motor-axle
python cad/step_plan.py "$q" --step motor-axle --output build/motor-axle.ldr
```

The generic collision check treats pin 87082 as a solid rod. Its transverse
hole accepts the 5L pivot in controller step 41. The supplied check verifies
that bore, the gear centres, blade envelopes, corner attachments, mounting pins,
collars, support planes, parts trays and combined stock. Geometry checks cannot verify physical fit.

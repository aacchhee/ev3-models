# Enterprise drawing recipe

The [identified assembly](assembly.ldr) and [cover model](model.ldr) have
118 placements. Retained IDs follow the LXF. The [revised gyro support](CREDITS.md)
uses five replacement placements and one new spacer. Integral
motor hubs and the touch button count with their housings. The [plan](plan.json)
gives the student build order, four translations, placement groups, camera
positions, insertion distances, cable routes and detail views.

## Rebuilding

Run from the repository root. The tested environment uses Python 3.12.14,
NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Open3D CPU 0.19.0, PyYAML 6.0.5,
DejaVu Sans, Node 24.22.3 and GCC 14.2.0 with C++17. The drawings use the
[verified parts archive](../../../../../ldraw/README.md), shared Simple SuGO
drawing tools and Discovery's CPU rasterizer, compiled in a temporary folder.
The original LXF and PDF are optional comparison sources.

For one view and the assembled model at that point, choose an output directory.

```sh
d=cad/lessons/geometry/models/enterprise
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python cad/step_plan.py "$d"
python "$d/generate.py" --step roller-left --output build/enterprise/lessons
python cad/step_plan.py "$d" --step roller-left --output build/enterprise/roller.ldr
```

Repeat `--step` to select several stable IDs, including `cover`. Without a step
selection, the generator updates the numbered plates, all three covers,
the captions in `studio/guides/lessons/_enterprise.qmd` and the Enterprise entries
in `studio/guides/cad/plates.json` and `step-parts.json`. Use `--reader-only` to
update captions and indexes without rendering. A scratch build places the indexes
in the `cad` folder next to the chosen lessons directory. The plug close-ups of a
step share one strip. `separate` in the plan names the steps where each close-up is
a picture of its own, with their number.

```sh
python "$d/generate.py"
python tools/rover_guide.py enterprise
python "$d/generate.py" --check --visibility
python "$d/verify.py" --routine
python tools/routine-check/battery.py "$d/model.ldr"
python tools/rover_guide.py enterprise --check
python tools/hole-marks/check_shapes.py
node studio/guides/cad/inventory.cjs --check
node -e "for (const dir of ['cad','cad-covers']) require('./studio/guides/cad/credits.cjs').check('studio/guides/lessons/'+dir)"
python ldraw/check.py cad
python -m unittest tests.test_enterprise_build tests.test_enterprise_wiring tests.test_community
python -O -m unittest tests.test_enterprise_build tests.test_enterprise_wiring tests.test_community
```

For the source part comparison, add `--original path/to/enterprise.lxf` to
the guide command. Keep surviving step IDs when splitting steps. Update each
new ID's `printedStep` for the original page reference. Use `null` for
service steps with no printed counterpart. Check all translated
instructions that refer to another step after renumbering.

## Build choices

* A fresh render of the previous sequence matched the converted plan for all
  24 main views, 23 detail views and the cover before the redraw. The guide
  now builds both sides separately and shows each attachment and its wiring.
  The authors' original pages are still available in the reader.
* The original summary counts 82 pieces for the base. Counting the model
  through printed step 17 gives 84, including the two small front L-beams
  and their four pins. Range adds six pieces. Dual adds six and needs one
  additional 95650 from another Home 31313 or a Core 45544. The optional
  gyro 99380 comes from 45544.
* With the medium motor, gyro and infrared unit, Dual uses 112 pieces.
  Fitting the touch assembly and leaving it unplugged gives all 118. The
  alternative with touch connected and just the right colour sensor has 115.
  Each equipped version uses seven leads. Port 1 and the same 25 cm lead
  serve either touch or the left colour sensor.
* At steps 14 and 27 feed the long end of pin 6558 through the short beam.
  The collar stays on the motor side. Fit the bent support to the exposed
  blue end opposite the collar. At 41 and 46 the bare rear rims turn with
  their stopped axles and red links. Fit the drive tyres to the front rims.
* For the gyro, lay the 50 cm lead lengthwise in the gap before fitting the
  brick. A 16 LDU wide ribbon fits the 20 LDU gap. The plug is too wide.
  Plug the gyro in before mounting and remove it before releasing the catch.
  With infrared fitted, feed the left colour plug sideways above its socket.

## Power and access

The build ends at 101. The separate **Change the batteries** chapter
uses steps 102–117. Its empty trays leave the build count unchanged.
In the plan, `power` identifies the EV3, both power options and the units
that move. `service` selects their offsets and removal or refitting order.
The generic LDraw snapshot retains the complete build during service.
The drawing generator resolves these temporary positions separately.
The `portraits` entries select the visible parts, leads and angle for
each program cover.

Step 19 offers the rechargeable battery first and six AA batteries as a backup.
The standard charging check reserves a cylinder 8 mm across and 30 mm
long below ports 2 and 3. Its lower edge is tangent to the front frame.
The jack itself is slightly higher. Check the real charger housing
before relying on the clearance. The cover hits the frame and motors
if opened in place. Leave leads connected where they reach, keeping the
gyro lead in the channel between the motors. The touch and infrared
modules move out with their side supports. The rear uprights and rollers
slide sideways in complete units. Then the EV3 can lift off its two pins.
The drive base, tool, gyro and colour sensors can stay together.

The service check sweeps the five groups in both directions with all
optional devices fitted. Omitting a device only removes obstacles. Both
battery configurations are checked, including 48 mm of opening travel
after lifting the EV3. The cable check includes both power options,
the plug bodies and charging access. Loose cable movement during service
still needs a physical check.

## What the checks measure

* The visibility check combines paired views. Four internal bores have a
  visible entrance on the same shaft. The inset isolates and marks
  both openings in the H-frame above each fitted side section. Individual drawings
  can report an obscured opening before this combined check.
* The insertion check sweeps parts and joined units along the plan's arrows
  with the standard cover and rechargeable pack. It also tests the gyro's
  approach from below with the plug in place, the half-stud stand-off of the
  two front axles and their final insertion into the keyed connectors. Stretching the tyres over the
  rims is a flexible operation. The two blue axle ends entering red stop
  bushes are recorded in [joint exceptions](joint-exceptions.json).
  The flat list used by the general routine ends at the last solid part
  in step 98. It flags insertions at 13–14, 22–23, 26–27, 29, 39–40, 44–45
  and 81 that require the units to be loose. They stay on the table
  until the corresponding join. The separate plan sweep checks each
  join against the assembled robot. Repeated comparison insets show
  which end of the same 43093 pin enters the marked hole.
* The wheel check samples each turn every 15°. On a hard surface tangent
  to both rolling radii, the calculated underside clearance at the medium
  motor is only about 1.5 mm. The downward colour sensors are 64 mm apart
  and about 12 mm above that surface. Check floor clearance, end play and
  free rolling on a real build before driving.
* The cable check follows the rendered flat ribbon between keyed plug poses.
  It samples distances to part meshes including both battery covers, the floor
  and simultaneous leads. Length estimates include both plug tips. The
  tightest modelled bend radius is about 9 mm and the smallest cable clearance
  is about 0.8 mm at the gyro lead. The plug check samples axial approach
  and the space above the offset latch. The sketches show one way to loop
  slack. Cable stiffness, actual latch access, tyre compression and the
  suggested slack loops still need a physical check.

See [credits and source revisions](CREDITS.md) and the [parts and cable counts](../../../../../robots/enterprise/PARTS.md).

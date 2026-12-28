# DroidBot 2.0

Sanjay Seshan and Arvind Seshan designed DroidBot 2.0. XCode Monks prepared
the [photographic instructions](https://ev3lessons.com/RobotDesigns/instructions/droidbot2instructions.pdf).
See also the [original LXF](https://ev3lessons.com/RobotDesigns/instructions/droidbot2.lxf).
© 2020 EV3Lessons.com. Redrawn by Brick Studio with parts from LDraw.org
(CC BY 2.0 and 4.0). The adapted guide, model and illustrations retain
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The unaltered photos remain credited to their authors. See the
[parts library](../../../../../ldraw) for individual authors and licences.

## What changed

The [plan](plan.json) maps each illustrated action to a source page. The original
photo numbers run to 138. The new step numbers include separate operations for
loose assemblies and point to the same photograph when it shows several actions.
Additional illustrations show obscured joints, axle depth, sensor orientation,
the marker lock and the seven cable paths. In a view marked 2×, repeat the
operation on the opposite side. Close views omit parts outside the joint.
The cable illustrations use different colours to distinguish the leads.
The complete source manual remains available. Where its assembly order or
cabling differs, use the drawings and captions for this version.

Fit the right brace from the open side after lowering the EV3 (23–28).
With the drive inverted, lower the wired sensor behind the motor one stud
forward of the holes, then slide back to seat all four pins (53–54).
Mount the tail without the lower beams, then press each beam onto both
supports (76–81). The short arms of the grey angles point back (85).
Keep the sensor rails separate from the white front beam. Seat the front
connector on the blue axle pin first. Slide the sensor forward before
inserting its vertical rear axle (94–96). Fit the white beam alone, then
bring the rails in from the sides above the wheel bearings and lower them
straight onto the pins (97–99). There is no need to flex the rails.

The [LDraw file](model.ldr) keeps the original design on a stud grid. Each motor
and touch switch counts once. The four retired device components are listed in its
header. Use the centred caster with black pin 218 from pages 106–110. The shaft
stops sit outside the bearings. Both wheel rims present their narrow ribs to the
bearings. Pin collars, the short axles and the tyre centres are aligned for the
documented order. A black pin beside the red marker pin prevents rotation.

Count sides from behind with the ultrasonic sensor pointing forward. The two
drive motors connect to B on the left and C on the right. The medium motor
connects to A. Reserve 1 for the left colour sensor and 3 for the right. The
gyro uses 2 and the ultrasonic sensor uses 4. The touch switch stays in the
frame with its socket empty, a change from page 40. The complete build uses
214 pieces and seven cables. Add one EV3 colour sensor to set 45544.
See the [parts list](../../../../../robots/droidbot-2/PARTS.md).

The CAD axes are forward X, down Y and left Z. One LDraw unit is 0.4 mm.
The drive wheels are 56 mm in diameter with centres 104 mm apart. Colour
sensor 203 is on the left and 127 is on the right. Both optical faces point
down. Their mounting holes are 128 mm apart. The LED centres are 90.8 mm
apart and the receivers are 101.2 mm apart. The midpoints of the two
optical pairs are 96 mm apart. The nominal wheel and caster contact plane
gives about 9 mm of clearance beneath both sensor cases. Check illumination
on the actual surface before line following.

## Battery access

The rechargeable battery charges below ports 1–4 with the robot assembled.
For six AA cells, the additional drawings after step 105 start from the
completed robot on page 138. Release only leads 2 and 4. Their loops cross
the left brace. Hold lead 3 ahead of the right rail. The brace views omit
the cables. The EV3 lifts straight off the rear latch, leaving the two blue
pins and the beam in place. Short cable ends at the brick show which plugs
stay in. The last view separates the AA lid from the case using the two
components of part 95646. Reassemble in reverse order.

## Regenerate

Run from the repository root on Linux with Python 3.12, NumPy 2.3.5,
Pillow 13.0.0, open3d-cpu 0.19.0, Node.js, DejaVu Sans, PyYAML and SciPy.
The drawings use the shared
`simple-sugo-standard` renderer. The plan contains the camera, visible parts,
pulls, sections, temporary hinge angles, cable paths and translated actions.
The photo files are preserved byte for byte. Edit `model.ldr` and `plan.json`
and regenerate `public.yml`.

```sh
model=cad/classroom/geometry/models/droidbot-2
out=build/droidbot-2
python tools/prepare_drawings.py
python cad/step_plan.py "$model"
python cad/step_plan.py "$model" --step upper-locks --output build/upper-locks.ldr
python "$model/generate.py" --only 2,top-hinges,cover --output build/preview
python "$model/generate.py" --only 106,107,108,109,110 --output build/service --check
python "$model/generate.py" --images --output "$out"
```

Use a fresh output folder. Inspect the images and copy the reviewed files.
The publication command updates this guide in the shared reader, writes
the trays and builds the four illustrated guides.

```sh
cp "$out/public.yml" "$model/"
cp "$out"/cad-tracked/droidbot-2-*.png studio/guides/lessons/cad-tracked/
cp "$out/cad-covers/droidbot-2.png" studio/guides/lessons/cad-covers/
python tools/rover_guide.py droidbot-2
python tools/rover_guide.py droidbot-2 --check
python "$model/insertion.py"
python tools/routine-check/battery.py "$model/model.ldr"
python "$model/generate.py" --check --clearance --stage "$out/routine"
python tools/routine-check/routine.py "$out/routine/model.ldr" --sets 45544x2
python tools/routine-check/count_guide.py "$model/model.ldr" --sets 45544
python ldraw/check.py "$model"
python -m unittest tests.test_droidbot_2
python -O -m unittest tests.test_droidbot_2
```

The insertion check also sweeps the two braces and the EV3 along the
arrows in the battery drawings. Check the grip on the braces, the release
of the clips and how freely the cables follow the lift on a physical build.

The routine check reads the rigid assembly and its photo selection. The guide
publisher also checks the flexible leads. The clearance check measures the
drawn flat cables with both plugs, from tip to tip, against the final assembly and one another. Leave
slack above the frame and check both wheels turn freely after wiring. These
estimates do not model cable stiffness, plug latches or tyre compression.

Add `--check` to `--images` or `--only` to compare regenerated PNG pixels and
attribution with the checked-in illustrations. Use Poppler to compare all
source pages at a common scale. The original LXF can also be checked when
publishing.

```sh
python "$model/generate.py" --manual droidbot2instructions.pdf
python tools/rover_guide.py droidbot-2 --check --original droidbot2.lxf
```

| Source | SHA-256 |
| --- | --- |
| droidbot2instructions.pdf | `dae177f0072f1a7d257d7e692ecf7d6641a25cecd49828df9a65724437648042` |
| droidbot2.lxf | `02390cb4fe791bc1c9b69282504f589c57889f14a374c095314d746bb47c5565` |

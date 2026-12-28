# Discovery drawing recipe

[Assembly](assembly.ldr) holds the fitted placements. [Plan](plan.json) controls the steps,
translations, separate units, cameras, insertion offsets, detail views, wiring and trays.
[Model](model.ldr) preserves the source pose and part order for comparison.
Placement IDs match the LXF except that 156 replaces zero. The medium motor
uses the housing 37 and integral rotor 36, counted together as one 99455.
The rotor follows the 45° position of the cross axle.

## Rebuild

Run from the repository root. The tested Linux tools are Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0, Pillow 13.0.0, Open3D 0.19.0, PyYAML 6.0.3, Node 24.22.3,
GCC 14.2.0 with C++17, and DejaVu Sans. The generator compiles its CPU rasterizer
in a temporary directory. The shared Simple SuGO renderer provides the projection,
palette, insertion marks and visibility tests. The [verified LDraw archive](../../../../../ldraw/README.md)
supplies all parts. No original downloads are required to rebuild the drawings.

For one frame and a fitted LDraw snapshot, choose a new output location.

```sh
d=cad/lessons/geometry/models/discovery
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python cad/step_plan.py "$d"
python "$d/generate.py" --step fit-wheel-left --output build/discovery/lessons
python cad/step_plan.py "$d" --step fit-wheel-left --output build/discovery/wheel.ldr
```

Repeat `--step` for additional stable IDs or use `--step cover`. Omit it for all drawings.
The full command updates `studio/guides/lessons/_discovery.qmd`, the Discovery entries
in `studio/guides/cad/{plates,step-parts}.json`, and the PNGs in
`studio/guides/lessons/{cad,cad-covers}`, with one cover for each version. It removes superseded numbered Discovery pictures.
`--reader-only` updates captions, indexes and the three cable trays without rebuilding
the 3D views. In a scratch build, `--output` selects the lessons directory and the index
files go to its sibling `cad` directory.

```sh
python "$d/generate.py"
python tools/rover_guide.py discovery
python "$d/generate.py" --check --visibility
python "$d/verify.py" --routine
python tools/rover_guide.py discovery --check
python tools/hole-marks/check_shapes.py
node studio/guides/cad/inventory.cjs --check
node -e "for (const dir of ['cad','cad-covers']) require('./studio/guides/cad/credits.cjs').check('studio/guides/lessons/'+dir)"
python ldraw/check.py cad
python -m unittest tests.test_discovery_build tests.test_community
python -O -m unittest tests.test_discovery_build tests.test_community
```

For the source part comparison, append `--original path/to/discovery.lxf` to the guide command.
When splitting or merging steps, edit the plan, keep the surviving IDs and rebuild the reader.
`printedStep` maps stable IDs to the original page sequence. Check the branch destinations
in all four languages after renumbering.

## Build choices

The base uses 92 pieces. The range unit adds seven. Two colour units add fourteen,
including one extra EV3 colour sensor 95650 from a second 45544 or a 31313.
With the tool, touch, gyro, range and one colour sensor, the count is 145.
The equipped dual version omits the six-piece touch assembly for 146 pieces.
Fitting that assembly with its cable disconnected brings the total to 152.
Cables are listed separately. Input 1 and its 25 cm lead serve either the touch
switch or the left colour sensor.

The source pages and model establish the geometry. The guide splits busy steps,
builds the caster as a unit, fits the touch pins on the table, and adds
separate wiring, option and check views. The former 27 steps, 23 insets and
cover were compared with a fresh render at conversion before revising the drawings.

The plan's `portraits` give each version its own cover. They name the step that
shows its smallest build, the cables of its program and the angle.

## What the checks measure

- `generate.py --visibility` checks the paired views together. A hole hidden inside
  a stack requires a visible entrance on the same shaft and a side section through
  the corresponding type of support. The individual raster views may report those
  obscured openings before the combined test.
- `verify.py` sweeps the actual pulls and joined units with the AA cover and
  rechargeable pack. The tyre stretch and ball snap are flexible connections.
  Contact between each tyre and its matching rim is intentional. The two documented
  stop-bush connections are listed in [joint-exceptions.json](joint-exceptions.json).
  Both blue axle ends enter the red stop bushes at the rear, as on page 3.
  The routine checker can flag the rim contact at 45 and 50 and the repeated
  cutaway at 94 and 100. Both colour sensors take the same centred axle.
- The LXF places the 9L axle in step 6 about 0.8 mm off the centre line.
  The two free ends measure approximately 8.6 and 7 mm at the motor tabs.
  Centre it by eye, with both L-beams fully seated. On the drive wheels,
  the section shows the seated position before allowing slight end play.
- At 67 hold knob wheel 54 against angle 48. At 68 advance axle 51 to the
  far face of the wheel. The plan's `stages` keep the axle 100 LDU
  short of its final position while bushes 53 and 52 go in at 69. Step 70
  pushes it through both bushes and angle 32. The renderer and insertion
  sweep use these stops. The common LDraw snapshot uses the final transform
  for each part in the tray.
- The touch pins sit in the two grey connectors from step 77. Their centre collar
  has a radius of 8 LDU and the holes in the front bar have 6, so they can't go in
  from the front. At 78 the sensor comes down with the pins 21 LDU behind their
  final place. It has about 3 LDU (1 mm) of room there between the front bar and
  the medium motor. At 79 it slides forward by that distance. The sweep repeats both
  moves with every other option fitted. The loops of cables B and C bow a few
  millimetres into the way down and have to be held back by hand.
- `verify.py` also applies the collar rule of `cad/lessons/geometry/pull.py` to every
  drawn step. A collar that has to pass a hole overlaps it so little that the sweep
  alone can miss it.
- The gear check samples a 90° period in 3° increments. The cable test measures
  the flat cables as drawn, with both plugs in their sockets (`cad/keyed_leads.py`):
  length from tip to tip against the 25, 35 or 50 cm cable, bends, and the gap
  to the parts, the other plugs and the leads in place at the same time. It
  also checks the loose plugs in the motor and sensor mounting views. A real
  cable takes its own curve. Confirm that each plug can turn through its gap and latch.
  Route surplus cable beside the brick. Keep it clear of tyres, gears and the caster.
- Check the front beam clearance physically before driving. The narrowest nominal
  gap to the swept 56 mm tyres is about 0.6 mm at the beam and roughly
  0.4 mm at the colour sensors. The two downward sensors are
  96 mm apart, with approximately 9 mm lens clearance on a flat floor.
  Tyre seating, axle end play and caster height affect these gaps.

See [source credits](CREDITS.md) and [the full parts list](../../../../../robots/discovery/PARTS.md).

## Change the batteries

Steps 109–114 are a separate chapter after the 108 building steps. They add
no parts and have no corresponding page in the original manual. The original
final check still supplies the cover. To refresh just this chapter, run from
the repository root with the same tools as above.

```sh
d=cad/lessons/geometry/models/discovery
python "$d/generate.py" --reader-only
python "$d/generate.py" --step ease-cables --step slide-wheels --step free-uprights \
    --step lift-uprights --step lift-ev3 --step replace-cells
python tools/rover_guide.py discovery
python "$d/generate.py" --check --visibility
python "$d/verify.py" --routine
python tools/routine-check/battery.py "$d/assembly.ldr"
python tools/rover_guide.py discovery --check
```

The assembled robot can charge below ports 1–4. The rear support and front
frame block the AA lid. The tyres prevent pulling off the two shorter
uprights in one straight motion. Sliding the wheels out 12 mm first leaves
about 11 mm of axle in each motor hub. Each upright can then clear its three
pins and slide up between the brick and the cable loops. Leave the side pins,
red beams and any gyro on the EV3. With a helper holding the two sections
5 cm apart, there is room to release the two catches and take off the lid.

The plan's `batteryMoves` and `batteryPoses` describe the displacements and
the cable loops during service. [The checks](discovery_service.py) sweep
the equipped model, test both battery options, measure clearance from the
floor through the tyre treads and caster, and sample the leads with the
brick seated, halfway up and raised. The drives and accessories stay
plugged in. The drawings show the base and hide cables after 109 for clarity.
Check the actual lead slack, grip on the pins, finger room at the catches
and the fit of the lid with real bricks.

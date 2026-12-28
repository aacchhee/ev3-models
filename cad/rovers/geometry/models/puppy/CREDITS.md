# Puppy · sources and rebuilding

Original design by LEGO. LEGO Education published the [45544 building instructions](https://assets.education.lego.com/v3/assets/blt293eea581807678a/blt074d025a1a1eccd9/5f8801e41189001a2dc76d4d/ev3-model-core-set-puppy.pdf?locale=en-us). The original pages and trademarks belong to their respective owners. LEGO's pictures are not copied.

Redrawn by Brick Studio, with parts from LDraw.org (CC BY 2.0 and 4.0). This is an independent reconstruction with its own drawings, captions and smaller steps. See the [authors and part licences](../../../../../ldraw/AUTHORS.md). The drawings by Brick Studio use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Build from the [numbered drawings](BUILD.md). They use the same parts, holes and cables as LEGO and keep LEGO's order. Each LEGO step is split into smaller ones, with a second view where a hole is hidden. The page numbers in the drawings lead to the matching LEGO page.

| LEGO's pages | Steps | What is built |
| --- | --- | --- |
| 3 | 1–4 | Bone |
| 4–16 | 5–21 | Head drive with the medium motor |
| 18–37 | 22–46 | Touch sensor, back, tail and the cable for motor C |
| 38–51 | 47–63 | Large motors and floor |
| 52–63 | 64–74 | Moving back above the touch sensor |
| 64–96 | 75–110 | Front and hind legs |
| 97–98 | 111–112 | Cable for motor A |
| 99–117 | 113–132 | Head and the cables for motor D and the colour sensor |
| 118–133 | 133–149 | EV3, cables, ears and bone |
| 134 | 150 | Starting position of the head |
| none | 151 | Sitting position for the Python lesson |

## Wiring and motion

Left and right are as seen by Puppy. D is the left hind leg, A the right one and C the head. The touch sensor under the back is on input 1, the colour sensor under the chin on input 4. As in LEGO's manual, C uses a 35 cm cable and the others 25 cm.

By calculation, negative power on A and D moves the hind feet back and lifts Puppy. Positive power folds them forward until it sits. Positive power on C lowers the head. One turn of the head takes 72 turns of the motor.

The [Python lesson](../../../../../examples/core.py) starts with Puppy sitting and its head raised. Line up the neck as in step 150, then fold the hind legs forward by hand as in step 151. No program may be running. By calculation Puppy sits on the rubber connectors at the back when the legs are 44 degrees forward. `stretch` turns the legs 25 degrees, so that Puppy rises a little, and sits down again. `nod` lowers the head by 5 degrees and raises it again.

Colours in the cable drawings tell the routes apart and the badges name the EV3 ports. The cables of the set are black. They are drawn flat, 6.4 × 2.4 mm (16 × 6 LDU). This is the cable exit of the LDraw plug, not a measurement of a real cable. Each run in [flat_cable.py](../../../../flat_cable.py) shares the twist it needs evenly along its length. While one end is still loose, the drawings show the cable held aside. To unplug, press the latch and pull the plug.

| Cable | Length with plugs | Smallest gap to the model | Lowest point above the floor |
| --- | ---: | ---: | ---: |
| C, 35 cm | 34.9 cm | 0.4 mm | 86 mm |
| 4, 25 cm | 25.0 cm | 0.6 mm | 84 mm |
| D, 25 cm | 25.0 cm | 0.6 mm | 97 mm |
| 1, 25 cm | 24.5 cm | 0.6 mm | 72 mm |
| A, 25 cm | 25.0 cm | 0.9 mm | 97 mm |

Real cables bend and sag differently. The checks sample the cable runs in every position, the way in for each plug and the room to press each latch, and move every later part past the finished cables. The latches at motors A and D sit under a bush, so press them with a fingernail from the side. Check the slack by hand when the head goes up and down.

The checks turn the head 20 degrees up and down, the hind legs from sitting to a long stretch, and the back until it presses the touch sensor. The red button is 1.1 mm away when the back is at rest.

## Parts

[Inventory by design and colour](stock.csv). The model has 294 solid placements and five cables. All fit one 45544. The bone uses 17 of the parts.

The EV3 is drawn with the rechargeable battery 95656, as on LEGO's page 118. It is thicker than the lid for AA batteries, so cable 4 goes around the left 13L beam as in LEGO's pictures. The lid for six AA batteries fits too. The charging plug reaches its socket on the finished robot. For AA batteries the ears, two white beams and the EV3 have to come off, as steps 152–159 show. Step 157 draws the EV3 with this lid. Cables 1 and 4 stay on the 13L beams meanwhile. With the rechargeable battery in the EV3 the gap beside these beams is 8.4 × 8.4 mm in the model, and the LDraw plug measures 10 × 11 mm, so neither cable can be threaded through later. LEGO's booklet has no such steps. The way out of each part was checked on the model. No battery has been changed in a real robot.

## Recipe

The verified LDraw library is release 2026-11. The [preserved archive](../../../../../ldraw/used-parts.zip) holds the part files. The saved PNGs are [here](../../../../../studio/guides/lessons/cad-tracked/) with filenames beginning `puppy-`.

The LDraw file contains the placements. Edit [plan.json](plan.json) for the steps, translations, cable paths and views. The [plan standard](../../../../../STEP-PLANS.md) explains how to split or reorder steps. The last chapter is the list `batteries` in the plan, read by [battery_steps.py](../../../../battery_steps.py). Run from the repository root using the [drawing dependencies](../../../../README.md#regenerating-pictures).

```sh
model=cad/rovers/geometry/models/puppy
python tools/prepare_drawings.py
python ldraw/check.py "$model"
python tools/hole-marks/check_shapes.py
python cad/step_plan.py "$model" --step bone-ends-b --output build/puppy-bone.ldr
python "$model/generate.py" --only brick,134-143 --output build/puppy-preview
python "$model/generate.py" --images
python "$model/generate.py" --check --bundle build/puppy
python "$model/check_fit.py"
python tools/routine-check/routine.py build/puppy/models/puppy/model.ldr --library build/puppy/library.zip --sets 45544
python -m studio.guides.catalogue
python tools/inventory.py --check
python -m unittest tests.test_puppy
```

Motion and clearance checks use nominal geometry. No physical build is recorded.

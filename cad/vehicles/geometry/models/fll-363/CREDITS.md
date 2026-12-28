# Passive Scoop

Model inspired by Fllcasts. FLLCasts published [Simple Catch Bot, material 363](https://www.fllcasts.com/materials/363-simple-catch-bot-lego-mindstorms-robot-for-catching-objects) on 6 January 2018. The public listing names no individual designer.

Brick Studio reconstructed the LDraw model from visible landmarks in the FLLCasts public preview. The mirrored forks, hanging motor supports on the side rails and stepped sensor arch follow the geometry shown there. Only the public picture and description were available. The preview shows bare drive shafts. It does not establish how the hidden joints, ground supports or cables were arranged.

Brick Studio made these choices for the Core Set adaptation.

- We used white lower motor brackets in place of the grey ones suggested by the preview. We chose the pin positions and the four grey blocks inside the sensor arch.
- Two more grey blocks carry the arms. We fixed their spacing with a 9L bridge, fitted 2L red axles through the fork cheeks and used short black pins at the tips. The pictured tips appear longer. Our fixed forks push an upright wheel or a tall stack. A flat tyre can pass underneath.
- We fitted 7L axles, bushes, six-spoke wheels and 56 mm tyres. Two grey elbows, red spacers and a white 15L crossbeam brace the motors at the rear. A pair of angle beams carries the ball holder and steel ball.
- We chose the B, C and 4 connections, cable lengths and routes, battery arrangements and programs. We developed the 32-step assembly sequence and battery change procedure independently. The guide uses our own CAD views throughout. It includes no FLLCasts instruction pages.

Drawn by Brick Studio. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) applies only to Brick Studio’s original drawings. FLLCasts retains its rights in the source material. Parts from LDraw.org use CC BY 2.0 and 4.0. See [authors and licences](../../../../../ldraw/AUTHORS.md).

## Build

One EV3 Core Set 45544 supplies all 82 pieces. The table counts the brick as one unit. Fit the charged EV3 pack first. Six matching AA cells, supplied separately, are the backup. Add two 25 cm cables and one 35 cm cable, counted separately in the last two steps.

| Part | LDraw design | Colour | Count |
| --- | --- | --- | ---: |
| EV3 brick | 95646 | white | 1 |
| Large motor | 95658 | white | 2 |
| Ultrasonic sensor | 95652 | white | 1 |
| Friction pin | 2780 | black | 22 |
| Long friction pin | 6558 | blue | 6 |
| Axle pin | 43093 | blue | 4 |
| Pin with stop bush | 32054 | red | 4 |
| Axle 2L | 32062 | red | 2 |
| Axle 7L | 44294 | grey | 2 |
| Bush | 3713 | grey | 4 |
| Beam 3L | 32523 | red | 2 |
| Beam 7L | 32524 | grey | 2 |
| Beam 9L | 40490 | grey | 1 |
| Beam 15L | 32278 | white | 3 |
| Angle 2×4 | 32140 | red | 2 |
| Angle 3×5 | 32526 | white | 4 |
| Angle 3×5 | 32526 | grey | 2 |
| Bent beam 4×6 | 6629 | black | 2 |
| Fork with twin pin holes | 41678 | black | 2 |
| Straight block with four pins | 48989 | grey | 6 |
| Elbow with four pins | 55615 | grey | 2 |
| Ball holder | 92911 | dark grey | 1 |
| Steel ball 18 mm | 99948 | metal | 1 |
| Six-spoke rim | 56908 | grey | 2 |
| Tyre 56×28 mm | 41897 | black | 2 |

Viewed from behind, the left motor goes to B and the right motor to C. The sensor goes to 4. Route the sensor lead over the left wheel. Check cable slack and wheel clearance by hand with power off. Check that the arch stays upright and the rear ball rolls freely.

The fork tips sit about 37 mm above a level floor in the model. Try a separate upright wheel or a stack at least 40 mm high and under 70 mm wide. Allow room for the load and the arms ahead of the sensor. Check braking distance on the actual floor before driving towards a wall.

## Battery access

The parts list counts the EV3 once. The LDraw assembly uses 95646 with its flat AA lid. The drawings show the rechargeable pack (95646c01) by default. Both covers use the same catches. The opening and closing views show both options. Charge the pack in place below ports 1–4. Keep the gap between the two grey scoop mounts clear.

The rear support and the two grey scoop mounts obstruct the covers. The left motor crowds a catch, and the scoop arms catch on the hubs if either motor stays in place. The [battery chapter](../../../../../robots/passive-scoop/battery.json) shows how to take the rear crossbar and caster off together, then the two elbows with their pins. Have a helper support both motors throughout. Slide each motor out three hole spacings (24 mm), keeping its wheel, white bracket and rear spacer attached. Leave all three leads plugged in. The whole scoop can then come straight off the underside. Refit the units in reverse order.

The drawings allow the loops above the crossbar to open as the motors move. Estimated lengths including both plugs stay below 240 mm for B and 242 mm for C on the illustrated route. Keep the loops slack. Stop if a cable pulls tight or a part catches. Check the latches, supports and wheel clearance by hand before switching on.

## Rebuild

The stable robot ID is `passive-scoop`. [model.ldr](model.ldr) supplies the numbered placements. [plan.json](plan.json) supplies the order, captions, views, detailed sections, wiring and credits. The two assembly steps use existing units. In step 6, the approach view shows the forks sliding over the beams. Green crosses identify the beam bores before the forks cover them. The next views show the same pair held together for the red axles. Step 26 marks the four EV3 side holes before the arch hides them. Cable steps have their own trays. For all other steps, the parts tray follows the new placement IDs. The reader uses [the shared part pictures](../../../../../studio/guides/own/parts).

Run from the repository root with Python 3.12 on Linux and DejaVu Sans regular and bold. Use the preserved [LDraw 2026-11 archive](../../../../../ldraw/README.md) and its [checksum](../../../../../ldraw/used-parts.sha256).

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 Pillow==13.0.0 open3d-cpu==0.19.0 PyYAML==6.0.5
d=cad/vehicles/geometry/models/fll-363
g=robots/passive-scoop/guide
out=build/vehicles/passive-scoop
python tools/prepare_drawings.py
python ldraw/check.py "$d"
python cad/step_plan.py "$d"
python cad/step_plan.py "$d" --step mount-scoop --output build/review/mount-scoop.ldr
python cad/vehicles/generate.py passive-scoop --only 6,27-29,motor-cables --output build/review/scoop
python cad/vehicles/generate.py passive-scoop --cover --output build/review/scoop
python "$d/battery.py" "$out/battery"
cp "$out"/battery/*.webp robots/passive-scoop/battery/
python cad/vehicles/generate.py passive-scoop --images --output "$out"
```

Use a fresh path for the partial assembly. Inspect the front and back, all 32 steps and every inset before copying the full build. The CAD steps run from `01.png` to `32.png`. The reader uses `1.webp` to `32.webp` and `cover.webp` for assembly. Extra views are part of the main image. [battery.py](battery.py) draws service steps 1–12 from the same placements. For selected service pictures, run `python "$d/battery.py" build/review/battery 4 5 8 9`. Inspect the pictures before copying them. Generate the reader after installing all 12 so that `33.webp` to `44.webp` match the service chapter.

```sh
cp "$out"/cad/*.png "$out"/cad/*.json "$d/"
cp "$out"/cad/steps/*.png "$d/steps/"
cp "$out"/guide/*.webp "$out"/guide/model.json "$g/"
python tools/routine-check/battery.py "$d/model.ldr"
python cad/vehicles/generate.py passive-scoop --check --visibility
python cad/vehicles/geometry/check.py build/lib/ldraw-library.zip "$d/model.ldr"
python tools/routine-check/routine.py "$d/model.ldr" --sets 45544 --library build/lib/ldraw-library.zip
python tools/routine-check/count_guide.py "$g/model.json" "$d/reader.json" --sets 45544
python "$d/check_fit.py"
python cad/check_vehicle_leads.py passive-scoop
python -m unittest tests.test_vehicle_sections
```

[check_fit.py](check_fit.py) checks both power options during the scoop and arch installation, wheel sweeps, ground contact, sensor height and access to the plug catches. The lead check samples the fitted cable surfaces and estimates spare length. Physical flexibility, grip and stopping distance need a build test.

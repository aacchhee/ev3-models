# Upright Rover, one core set

Follow the [32 illustrated steps](../../../robots/upright-rover-core/BUILD.md) with one EV3 Education Core Set 45544. The 100 identified parts include the EV3 with its rechargeable pack fitted. Set aside three 25 cm leads. The cable trays in steps 29 and 32 count these separately.

The screen and ultrasonic sensor face forward. Viewed from behind, the left motor connects to B, the right motor to C and the sensor to 4. Negative shaft speeds drive the nose forward. The wheels run directly on the large motor shafts. The nominal wheel diameter is 56 mm and the track is 128 mm.

## Edit and rebuild

The editable sources are [model.ldr](model.ldr) and [plan.json](plan.json). Each placement has a stable ID. The plan groups IDs into steps, joins the motor and nose units, and supplies four-language actions, pulls, cameras, depth details and cable paths. The EV3 is ID 1, motors C and B are 20 and 25, and the ultrasonic sensor is 81. The earlier base and camera files preserve the design history.

Run the commands below from the repository root. The [variant drawing environment](../README.md#drawings) used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Open3D CPU 0.19.0, DejaVu Sans and the [preserved LDraw parts](../../../ldraw/). To review only the axle step and two nearby details, run

```sh
python tools/prepare_drawings.py
python cad/step_plan.py cad/variants/upright-rover-core --step wheel-axles --output build/review/axles.ldr
python cad/variants/generate.py upright-rover-core --check --only wheel-axles,wheels,24 --output build/review
```

The [battery chapter](../../../robots/upright-rover-core/battery.json) supplies stable step IDs, captions and picture paths. [battery.py](battery.py) draws the eight service pictures. Use `--only 2 7` to check just the two sideways movements. To draw them all, run

```sh
python cad/variants/upright-rover-core/battery.py build/variants/upright-rover-core/battery
```

Check the four arrows and four receiving holes in view 7 and the B, C and 4 labels in view 8. Copy the reviewed WebP files from the output's `battery/` directory into [the reader’s battery folder](../../../robots/upright-rover-core/battery/). Then rebuild the reader, cover, 32 assembly pictures and eight numbered service copies in `build/variants/upright-rover-core/`.

```sh
python cad/variants/generate.py upright-rover-core --images
```

With a C++17 compiler, `python cad/variants/native_pixels.py` followed by `export EV3_NATIVE_PIXELS=1` enables the optional pixel processing extension. Review the generated images before copying the reader and pictures into the guide.

## Checks

```sh
python cad/variants/generate.py upright-rover-core --check
python ldraw/check.py cad/variants/upright-rover-core
python tools/routine-check/count_guide.py robots/upright-rover-core/guide/model.json --sets 45544
python tools/routine-check/battery.py cad/variants/upright-rover-core/model.ldr
python cad/variants/upright-rover-core/check.py
python cad/check_vehicle_leads.py upright-rover-core
```

The local check compares every CAD group and reader tray, including the three steps without new rigid parts. It checks the axle stacks, caster, tyre sweep, hub clearance and a plane tangent to both tyres and the ball. Each mirrored view keeps the previous assembly in place. Every Technic receiving hole has a green mark in at least one view. Step 24 shows all six holes before the sensor is in the way. The section then shows the seated axles. Steps 14, 16 and 22 compare correct and reversed orientations.

The wiring check follows a flat lead between keyed plugs, including the [offset latches](https://philohome.com/nxtcables/nxtcable.htm). The local check also samples the loose sensor lead, a 52 LDraw unit plug approach, a path to press each latch and a 10 mm wide path to the charging jack. These are CAD estimates. Check actual cable flex, finger access and ground clearance during a physical build.

## Battery access

Charge the pack in place through the round socket behind the numbered ports. Both the pack and the flat AA lid fit. The straight removal check reports the motors, their top pins and the forward bridge. A single sideways release lets the two motors, wheels and left grey L beam move back as one unit. Keep the right grey L beam on the EV3 and all three leads plugged in.

The four joints that separate are 34 and 35 into 41, and 36 and 37 into 40. The illustrated path goes 30 LDraw units to the left and 240 to the rear. Views 2 and 7 show both joints from the outside. Views 3 and 6 show the roll in opposite directions. View 5 shows the charged pack first, then the six-cell backup with the flat lid.

The service routes keep B's twist near +90° and C's near −180°. C passes through −180° as the wheels roll back. Using the same winding on return lets the ribbon retrace its path with both latches seated. The local check samples the lateral slide every 1 LDraw unit and the rear slide every 2, both along the rover and on a level surface. It compares the wide and narrow axes at 601 positions along each lead between adjacent poses. It checks both backs, lead 4, the opposite plugs, the two moving leads, bend radius and spare length, including estimated outer conductor paths.

These are geometry estimates. Real leads can resist sideways bending and the drawings leave some length for a loose loop. Check for kinks, snagging and tension on the actual rover. The latch check covers finger space, tilt about the opposite hooks and 120 units of lift outside the EV3. Verify clip force and hand access in a physical build.

## Credits

Model inspired by [Fllcasts](https://www.fllcasts.com/materials/377-space-explorer-lego-mindstorms-robot-for-exploring-the-space). Drawn by Brick Studio under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with [LDraw.org parts](../../../ldraw/AUTHORS.md) under CC BY 2.0 and 4.0. The 100 placements retain their original positions. Use the two grey 3×5 L beams at step 11 and two of the four white ones at step 26. The guide updates the assembly views, beam colours, cable routes and captions. See the [full list of changes](CREDITS.md).

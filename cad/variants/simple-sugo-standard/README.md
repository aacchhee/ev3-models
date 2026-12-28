# Simple SuGO Standard source

Follow the [step plan standard](../../../STEP-PLANS.md), [drawing rules](../../../BUILDING-GUIDE-RULES.md) and [regeneration recipe](#source-and-reproduction). Use the [reader guide](../../../robots/simple-sugo-standard/README.md) to check the result.

Edit [the plan](plan.json), [base and flag placements](model.ldr) and [second sensor placements](second-sensor.ldr). Preserve the ID immediately above each physical part. The first 111 IDs belong to the base, 112–132 to the flag and 133–138 to the second colour sensor. The sensor is introduced before the flag in the guide. IDs do not determine insertion order.

The plan holds the captions, trays by part reference, camera choices, cable routes and details. The Python files interpret the plan and draw it. The original `base.ldr`, `ball.py` and `design.py` record how the source geometry was derived. Do not maintain a second build sequence there.

To inspect the flag axle, run these commands from the repository root.

```sh
python cad/step_plan.py cad/variants/simple-sugo-standard --step flag-axle --output build/check/flag-axle.ldr
python cad/variants/generate.py simple-sugo-standard --only flag-axle --output build/check
```

The first file shows the installed axle, arm and pin on the base. The separate flag and optional second sensor are absent from this view. The numbered WebP shows insertion. The single side cutaway shows the axle seated in the red hub with three studs outside the long beam. Check the support pin four studs from that beam.

Retain the [source credits](#source-and-reproduction) with any adapted pictures or assembly exports.

## Parts and options

| Build | Steps | Pieces | Cables in addition |
| --- | --- | ---: | --- |
| Standard | 1–31 | 111 | Two 35 cm and two 25 cm |
| Both colour sensors | 1–34 | 117 | Two 35 cm and three 25 cm |
| Standard with flag | 1–31 and 35–39 | 132 | Two 35 cm and three 25 cm |
| Both colour sensors and flag | 1–39 | 138 | Two 35 cm and four 25 cm |

Set 45544 supplies the base and flag. Steps 32–34 require a second EV3 colour sensor (95650) from another 45544 or 31313 set. With one sensor, skip to step 35 or finish at 31. Steps 37–39 show the flag on the single-sensor base. A second sensor can stay in place. The medium motor is a required counterweight. Plug it into D only for the flag.

The left and right wheels are driven directly by B and C as seen from behind. The downward colour sensor on the port 4 side plugs into 3. Port 4 takes the ultrasonic sensor. The optional colour sensor plugs into 1. The cable paths show which sockets and clips to use. Keep excess cable off the wheels, steel ball, support, lenses and flag.

Cable drawings show one possible route for flat cables with both EV3 plugs. Each fits the nominal length from tip to tip. `check.py` measures the bends and the distance to the parts, the other cables, the turning wheels and the flag from −80° to +30°. Real leads vary in flexibility. Leave the plugs unstressed and check that the loops stay clear when the wheels and flag turn.

For the single-sensor base use `second_edge=None` and `flag_motor=None`. Select the optional ports only for connected accessories. Before running the [flag example](../../../EV3LESSONS.md#simple-sugo-with-standard-parts), turn the flag upright by hand. Start the program with `zero_flag()`. Each `move_flag()` angle is relative. The sequence −80°, +80°, +30°, −30° returns through upright and ends upright.

## Source and reproduction

[Phil Malone, GEARS, Simple SuGObot](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf), © GEARS, Inc. · © 2020 EV3Lessons.com. Redrawn by Brick Studio with [LDraw.org parts](../../../ldraw/AUTHORS.md) (CC BY 2.0 and 4.0). This core set adaptation retains [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The original guide remains available separately.

- Original pages 2–4 show the motor mounts, top brace and wheels in steps 1–8. A ball caster replaces the rear wheel on page 5 in steps 9–13.
- Pages 6–10 supply the front frame, sensor brackets and catcher. Steps 14–22, 31 and 32–34 use EV3 sensors and add front skids. The second colour sensor is optional.
- Page 11 shows the cable clips. Steps 23–30 change the ports and routing, add the rear motor and brace it from the caster. Steps 35–39 add a flag.

Use Python 3.12, NumPy 2.3.5, Pillow 13.0.0, Open3D CPU 0.19.0 and DejaVu Sans regular and bold. Keep the [verified 2026-11 LDraw archive](../../../ldraw/README.md). Run from the repository root.

```sh
python ldraw/check.py cad/variants/simple-sugo-standard
python cad/step_plan.py cad/variants/simple-sugo-standard
python cad/variants/generate.py simple-sugo-standard --images --output build/full
python cad/variants/generate.py simple-sugo-standard --only wheel-axles,wheel-discs,wheel-blue-pins,mount-wheels,28-30,flag-axle --output build/details
python cad/variants/generate.py simple-sugo-standard --check
python tools/hole-marks/check_shapes.py
python cad/variants/simple-sugo-standard/check.py --routine
```

Review the `model.json`, `cover.webp` and numbered WebP files in `build/full/simple-sugo-standard/` before copying reviewed outputs into `robots/simple-sugo-standard/guide/`. The selected run writes only the requested drawings. The plan's `drawing` entries select reverse cameras and side sections by stable step ID. The wheel sections show the axle against the rim, the two pins through the disc and the axle seated in the drive hub. Step 7 marks only the two visible openings on the disc. The holes directly behind them in the rim are hidden. The long ends pass into the rim, leaving one stud of each pin outside the disc. The support section shows one stud of axle above the block. The flag motor's hidden socket is visible in the side cutaway alone.

The model checker reconstructs trays and all four build paths. It checks axle depths, wheel and support connections, cable quantities and shortages against one 45544. With `--routine` it also runs the repository checks for each path in a temporary directory. The second sensor paths use two sets for the general stock check after the precise one-set comparison. Loose motor units at step 2 and loose wheels at step 5 remain separate until joined. Wiring and attachment steps do not add construction pieces.

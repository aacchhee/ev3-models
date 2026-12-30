# Simple SuGO Standard source

Follow the [step plan standard](../../../STEP-PLANS.md), [drawing rules](../../../BUILDING-GUIDE-RULES.md) and [regeneration recipe](#source-and-reproduction). Use the [reader guide](../../../robots/simple-sugo-standard/README.md) to check the result.

Edit [the plan](plan.json), [base and flag placements](model.ldr) and [second sensor placements](second-sensor.ldr). Preserve the ID immediately above each physical part. The base uses IDs 1–45, 66–100, 106, 155–173, 177–180, 183–184 and 186–193. IDs 46–65, 101–103, 107–111, 129–130, 132, 139–154, 174–176, 181–182, 197 and 199 are retired. The flag uses 104–105, 112–128, 131, 185, 194–196, 198 and 200–202 and the second colour sensor uses 133–138. The sensor is introduced before the flag in the guide. IDs do not determine insertion order.

The plan holds the captions, trays by part reference, camera choices, cable routes and details. The Python files interpret the plan and draw it. The original `base.ldr`, `ball.py` and `design.py` record how the source geometry was derived. Do not maintain a second build sequence there.

To inspect intermediate positions or the completed flag, run these commands from the repository root.

```sh
python cad/step_plan.py cad/variants/simple-sugo-standard --step caster-spacer --output build/check/first-yellow.ldr
python cad/step_plan.py cad/variants/simple-sugo-standard --step hub-beam --output build/check/flag.ldr
python cad/variants/generate.py simple-sugo-standard --only 9-16,32,37-45 --output build/check
```

The first snapshot stops the axle tips at the first yellow beam. The second shows the flag on the single-sensor robot. Retain the [credits](#source-and-reproduction) with any adapted pictures or assembly exports.

## Rear frame and ball holder

[Steps 9–16](../../../robots/simple-sugo-standard/BUILD.md#9--45) put the holder inside one 5 × 7 frame (64179). Turn the holder a quarter turn from the former build. Both 12L axles (3708) pass across the robot through the two frame walls and the two separate holes of the holder. There is no upper crossbeam. The ball stays on the centreline at the same mounting height. It moves three studs (24 mm) towards the rear, so check the stance and front skid clearance on the table.

Start the two axles from the right. The green bracket goes in first, then the holder from underneath, then one yellow beam at a time. Advance each axle just through the new piece. Steps 10–13 use physical `offsets` of 170, 130, 110 and 90 LDraw units to the right. The main drawing shows where the shafts start. The side view removes the long frame rails to show the tips after each push. In step 14 the second yellow beam goes in before the shafts pass through the left wall. Centre them with 2½ studs outside each wall.

[Steps 26–29](../../../robots/simple-sugo-standard/BUILD.md#26--45) connect both axles to both one-piece bent arms (32009). Each arm has three horizontal connections to the EV3. The arms carry vertical loads across the axles. Four half bushes limit sideways drift. Each axle projects equally on both sides, with just half a stud left beyond each arm before fitting the bushes.

[Steps 30–32](../../../robots/simple-sugo-standard/BUILD.md#30--45) fit the medium motor one stud farther back. Two low pins and a higher pin attach the motor to the brackets from steps 9 and 15. Each bracket spans both axles, two studs apart. The six grey blocks (42003) form three front and rear pairs. Two long pins pass through the inner pairs and the green beam. Two more pass through the outer pair and the red beam. The two axles together resist the motor tipping forwards or backwards. The motor is the counterweight and can be fitted after testing the caster. The two 25 cm drive leads pass between the white beams, under the rear beam and over the EV3. Keep them off the buttons and clear of the swinging flag.

### Flag with a supported drive axle

Keep the 5 × 7 frame, the two 12L axles and the motor mounting pins. Switch off the EV3 and unplug D. Pull off the previous flag, drive axle and any red beam pinned directly across the hub. Keep the upright red beam below the motor in place. Use two horizontal green 3-hole beams. The other two green beams in set 45544 go in the frame and the flag.

1. [Steps 37–39](../../../robots/simple-sugo-standard/BUILD.md#37--45) build the flag. Keep the grey bars on the outside. Pin the long leg of the 3 × 7 bent beam (32271) to the inner side of the white pole at holes 1, 3 and 6 from the bottom. Put the elbow on pin 1. Point the short leg towards the stripes. Keep this assembly intact if it is already built.
2. [Steps 40–41](../../../robots/simple-sugo-standard/BUILD.md#40--45) anchor the support to two faces of the motor. Insert the round end of a short blue axle pin (43093) in the upper corner facing the EV3. Fit the grey connector (6536) onto the cross end, round hole down. Insert two long blue pins (6558), short ends first, one in the motor beside the hub and one in the connector. Fit the first green 3-hole beam (32523) over both pins with its spare hole towards the EV3. Leave the drive hub clear.
3. [Steps 42–44](../../../robots/simple-sugo-standard/BUILD.md#42--45) use one grey 3L axle (4519). One stud goes into the motor hub, one through the short end of the bent arm and one through the rear round hole of the second green beam (32523). Turn the hub by hand to match the angled cross. Fit this outer beam last. Press its middle and front holes onto the two blue pins until both click. The axle tip finishes flush.
4. [Step 45](../../../robots/simple-sugo-standard/BUILD.md#45--45) connects D. The grey arm swings between the hub and the outer green beam. The pole sits behind the axle and the banner points forward. Turn it by hand from upright to 80° back, then 30° forward and return to upright. Stop if either green beam moves, the grey arm rubs, the axle creeps or a cable catches.

### Updating a 5 × 7 frame with a single row of motor supports

Keep the motor, frame, ball, axles and both side arms. The white arms in the pictures have the same shape as the black ones in the earlier drawing. Gather three extra dark grey blocks (42003), four long blue pins (6558) and a green 3-hole beam (32523). Set aside the three full grey bushes on the front axle and the two black pins from the upright red beam.

1. Power off and unplug the motor leads. Remove the flag if fitted. Pull the medium motor straight back with the flag and outer bearing removed. Take out the three pins from step 30.
2. Support the frame. Remove the four yellow half bushes, slide off the right arm, then pull the frame to the right out of the left arm. Remove the outer blocks and spacers. Support the holder and slide both axles out to free the inner pieces.
3. Rebuild steps 9–16. In step 9 the green beam projects over the rim. In step 15 the red beam projects above the two grey blocks. Fit the assembly at step 28 and continue to step 32.

### Updating the original grey crossbeam build

1. Switch off the EV3. Unplug B and C at the brick. If a flag is fitted, unplug D and remove the flag and its drive axle. Keep the wheels and front assembly in place.
2. Support the medium motor. Remove the red cable clips, long side beam, motor and its lower bracket. Remove the old caster and its four pins from the bottom of the brick. Clear the three rear side holes on each side.
3. Reuse the holder, ball, motor and matching loose pieces. Follow steps 9–16 and 26–32 of this guide. Keep the sensor wiring. If fitted, reinstall the flag as in steps 37–45.

### Load and movement checks

Before step 30, steady the front by hand because the counterweight is still off. On a flat surface press gently on the rear of the EV3, then over each side in turn. Release and repeat. Check that the frame stays square, the ball turns freely and the four half bushes are flush. Stop if a side arm twists, the axle bows, a bush creeps or the cup rises. After step 32 repeat the check with the motor fitted. Hold the frame and gently rock the motor forwards and backwards. Stop if one row lifts, a pin backs out or either bracket opens. Check that the wheels, skids and optional flag remain clear of the leads. The complete revised sequence still needs a physical test.

## Parts and options

| Build | Steps | Pieces | Cables in addition |
| --- | --- | ---: | --- |
| Standard | 1–33 | 114 | Three 25 cm and one 35 cm |
| Both colour sensors | 1–36 | 120 | Two 35 cm and three 25 cm |
| Standard with flag | 1–33 and 37–45 | 142 | Four 25 cm and one 35 cm |
| Both colour sensors and flag | 1–45 | 148 | Two 35 cm and four 25 cm |

Set 45544 supplies the base and flag. Steps 34–36 require a second EV3 colour sensor (95650) from another 45544 or 31313 set. With one sensor, skip to step 37 or finish at 33. Steps 40–45 show the flag on the single-sensor base. A second sensor can stay in place. The medium motor is a required counterweight. Plug it into D only for the flag.

The left and right wheels are driven directly by B and C as seen from behind. The downward colour sensor on the port 4 side plugs into 3. Port 4 takes the ultrasonic sensor. The optional colour sensor plugs into 1. The cable paths show the sockets and cable bends. Keep excess cable off the wheels, steel ball, support, lenses and flag.

Use 25 cm cables for B, C, 4 and D. Use 35 cm for each colour sensor, including the optional second sensor. The drawings use colours to distinguish the routes. Actual leads are black.

Cable drawings show one possible route for flat cables with both EV3 plugs. Each fits the nominal length from tip to tip. `check.py` measures the bends and the distance to the parts, the other cables, the turning wheels and the flag from −80° to +30°. Real leads vary in flexibility. Leave the plugs unstressed and check that the loops stay clear when the wheels and flag turn.

For the single-sensor base use `second_edge=None` and `flag_motor=None`. Select the optional ports only for connected accessories. Before running the [flag example](../../../EV3LESSONS.md#simple-sugo-with-standard-parts), turn the flag upright by hand. Start the program with `zero_flag()`. Each `move_flag()` angle is relative. The sequence −80°, +80°, +30°, −30° returns through upright and ends upright.

## Source and reproduction

[Phil Malone, GEARS, Simple SuGObot](https://ev3lessons.com/RobotDesigns/instructions/EV3SuGo.pdf), © GEARS, Inc. · © 2020 EV3Lessons.com. Redrawn by Brick Studio with [LDraw.org parts](../../../ldraw/AUTHORS.md) (CC BY 2.0 and 4.0). This core set adaptation retains [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The original guide remains available separately.

- Original pages 2–4 show the motor mounts, top brace and wheels in steps 1–8. The ball caster in steps 9–16 and 26–29 replaces the rear wheel on page 5.
- Pages 6–10 supply the front frame, sensor brackets and catcher. Steps 17–25, 33 and 34–36 use EV3 sensors and add front skids. The second colour sensor is optional.
- Page 11 shows the cable clips. Steps 26–32 use side arms, a new cable route and a three-point motor mount spanning both axles. Steps 37–45 add a flag.

Use Python 3.12, NumPy 2.3.5, Pillow 13.0.0, Open3D CPU 0.19.0 and DejaVu Sans regular and bold. Keep the [verified 2026-11 LDraw archive](../../../ldraw/README.md). Run from the repository root.

```sh
python ldraw/check.py cad/variants/simple-sugo-standard
python cad/step_plan.py cad/variants/simple-sugo-standard
python cad/variants/generate.py simple-sugo-standard --images --output build/full
python cad/variants/generate.py simple-sugo-standard --only wheel-axles,wheel-discs,wheel-blue-pins,mount-wheels,9-16,26-32,37-45 --output build/details
python cad/variants/generate.py simple-sugo-standard --check
python tools/hole-marks/check_shapes.py
python cad/variants/simple-sugo-standard/check.py --routine
```

Review the `model.json`, `cover.webp` and numbered WebP files in `build/full/simple-sugo-standard/` before copying reviewed outputs into `robots/simple-sugo-standard/guide/`. The selected run writes only the requested drawings. The plan's `drawing` entries select reverse cameras and side sections by stable step ID. The wheel sections show the axle against the rim, the two pins through the disc and the axle seated in the drive hub. Step 7 marks only the two visible openings on the disc. The holes directly behind them in the rim are hidden. The long ends pass into the rim, leaving one stud of each pin outside the disc. The side cutaways at steps 9 and 15 show the long pins seated across three layers with the collar between the beam and the last grey block. Step 14 shows the axle depth through both frame walls with 2½ studs exposed at each end. Step 10 marks the two entry holes. Steps 11–14 mark the holes that the axle tips enter after each part is in place. Step 41 shows both long blue pins from above. Steps 42–44 show the rotating axle before and after fitting the arm and bearing. Step 29 shows the half bushes flush with the ends. Step 30 shows the short end of the blue pin in the red beam. Step 32 shows the motor mount from two sides.

The checker reconstructs the step 29 chassis before the medium motor, validates all six side pins and checks that each transverse axle passes through the holder, both frame walls, both arms and both half bushes. It checks each pair of motor supports on separate axles, the four connecting pins, wheel and flag connections, cable clearance during steps 32 and 40–44 and all four bills of materials. It checks the short-end drive, then samples the flag swing at one-degree intervals. The LDraw motor has a fixed representation of its rotor. The axle orientation follows the moving arm. During insertion the checker allows the friction ribs and the angled axle to contact their own sockets only. With `--routine` the checker tests each build path in a temporary directory. The second sensor paths use two sets for the general stock check after the exact one-set comparison. The drive units at step 2 and wheels at step 5 are separate until joined. Wiring and attachment steps add no construction pieces unless shown in the tray.


The general insertion checker reads final positions from LDraw. It assumes seated axles at step 10 and therefore reports an obstruction for the last yellow beam. The model check replays the affected placements against the preceding partial assembly and checks the actual push into each layer. Inspect both results. The standard tests also verify the exported positions.

# Desert Walker

Our own design, checked in CAD, not built yet.

Model inspired by FLLCasts. The [public description of material 416](https://www.fllcasts.com/materials/416-camel-built-from-lego-ev3-mindstorms) suggested using gears to make a camel walk. Dated 1 August 2017. The public material did not identify a designer or grant a reuse licence. The subscription instructions were not accessed. We used our previous frame and drew the drive, legs, head, guide and programs here.

## Other sources of ideas

Public pages consulted 30 December 2026, including the page above. No reuse licence was visible for the designs on these pages. They informed the questions we tested. We used no third-party model, picture, instruction text or code.

- [Ben Vagle, 2016](https://engineeringwithbricks.com/posts/diy-walkers-trotbot-using-ev3) described axle twist under the EV3's weight. We put both hubs on one short coupled shaft, fixed the spacing and limited speed. Real twist remains to be measured.
- [Ben Vagle, 2017](https://makezine.com/article/technology/robotics/lego-mindstorms-trot-robots) discussed time in contact with the floor. We measured the change between the planted feet and the supporting rollers over a full turn.
- [Aswin, 2016](https://www.eurobricks.com/forum/forums/topic/140756-lobst3r-a-walking-robot/) used rolling contact on a walker. Here the free pulleys belong to the fixed soles. Each moving pair still has two plain feet.
- [oracid, 2018](https://www.eurobricks.com/forum/forums/topic/163763-ev3-toy-quadruped/) discussed how difficult it is to steer a mechanically phased walker. This one walks straight. The two motor outputs always work in the same direction.

## What changed

All dimensions below use 20 LDraw units (LDU) per hole pitch, 0.4 mm per LDU. The earlier drawing had 101 rigid placements. Against one Core Set it lacked two 24-tooth gears, two 15L beams, four bushes and one 5 × 7 frame. Its five gears per side used 40 LDU between adjacent centres. Its crankpins on both sides occupied the same corner. Both sides therefore returned together on fixed skids. The orbit radius was √200 LDU, giving 11.31 mm of ideal travel per revolution. The original power socket was clear but removing either battery in place crossed the frame. The hardware was absent from the old cable drawing. A fresh mass estimate gives a minimum rear tipping ratio near 0.43 g with the old support pattern. We could not reproduce the original 0.53 g and 0.76 g margins.

The [new count](kit.md) is 166 rigid placements plus three 25 cm leads. Four shorter uprights free two long beams for the raised neck. Its bottom is tied across the chest. Two bent beams per side form the hump around the display. A pair of parallel axles through the muzzle locks its angle. Four L beams carry separate shins and forward red toes. These replace the old moving frames. The first long-leg layout fouled its supports. Moving the supports inwards, bracing each pair and adding rollers gave a clear return. A stopped axle through each forward knee replaced a pin at a cross hole. The hump moved one pitch to put both pins in round holes.

### Drive and timing

The right 8L shaft goes through B and carries a full bush between the hub and the red joiner. The left 7L shaft goes through C. The connector centre moved from 8 to 10 LDU along the transverse axis to centre it on the joint. The new bush fills the open pitch at the right of the joint. Both motors face the same way. Positive rotation carries a foot backwards at the bottom of its orbit, moving the camel towards the ultrasonic head.

A rear 24-tooth gear drives a 40-tooth idler which drives a front 24-tooth gear. Centres are 80 LDU apart. The idler is set half a tooth (4.5°) ahead, including the axis and bush, and turns at −3/5 of shaft speed. A quarter-degree sweep across one tooth period gave a minimum surface distance of about 0.21 LDU at nominal spacing. Both dark gears on a side must show level rows of holes together. One tooth out puts a crank about 1.48 mm off its target. Start the right pair low and rearward and the left pair high and forward. Recheck after every battery change.

Each carrier travels a circle of radius √200 LDU without changing its angle. Feet reach 189 LDU below the shaft before adding the crank displacement. A roller reaches 190 LDU. Ignoring roll, grip changes hands about 1 LDU below mid-height. Two strokes of 2 × √199 LDU give about 22.6 mm per motor turn. Speed changes cadence. The measured step length will depend on grip, coasting, dead time, flex and slip.

### Checks and limits

- Checked triangle surfaces, joint types, stop and collar locations, the actual unit insertion order, assembly of both sides and straight removal with the rechargeable envelope. Steps 29 and 72 align the still-loose post over rail hole 4 before the next two pins. Both hole centres lie at longitudinal coordinate −100 LDU. Keep the two sides separate until step 105. The last four EV3 pins must enter from the inside of the loose frame.
- Swept the moving parts on each side through 360° in 1° steps and checked the gear meshes separately. With the hubs and gear rotations locked, a joint constraint calculation left local pin and captive shaft rotations, including the passive rollers. No leg, post or body assembly had a free fold. The check assumes seated press fits. Check the real bushes for creep and the pulleys for free rotation.
- Estimated mass with cables at 664 g with the rechargeable brick or 703 g with AA cells. Used 249/288 g for the loaded brick, 76 g per motor, 29 g for the sensor, 8 g per lead and estimated part masses. At 1,440 phases per battery, accounting for the currently loaded feet and rollers and resulting body tilt, the smallest static margin was about 29 mm at the rear. Calculated roll was at most 2.31°. The corresponding rear tipping ratio was about 0.25 g. These are static estimates on level ground.
- Checked both battery envelopes, top and side access, USB and charging space, keyed plug travel and the leads against the moving parts. Modelled routes B, C and 4 measure 24.61, 24.62 and 23.99 cm tip to tip. Use the three black 25 cm leads. Keep the motor loops high behind the hump. Check the short bend at the sensor, real connector reach and the release tabs. The battery cannot come out through the motor frame. Disconnect at the EV3, take the left side off as a unit and lift the brick off the right pins, as shown after step 110.
- First try a full turn by hand, then a short level run with room in front. Check for drag, rocking, steering drift and motor disagreement. The high eyes need an obstacle at their height. Use a tall book and keep away from edges.

See [rebuild instructions](BUILD.md), [drawing and software licences](CREDITS.md), [part notices](credits.json) and [the three programs](../../../../../robots/desert-walker/PYTHON.md).

# Color Sorter

Original design by LEGO Education, © 2013 The LEGO Group. [LEGO Education EV3 Core Set 45544, Color Sorter, 115 pages](https://assets.education.lego.com/v3/assets/blt293eea581807678a/bltc07cd1e69ab4c867/5f8801f31e95ad78fa1e8bac/ev3-model-core-set-color-sorter.pdf?locale=en-us). The original manual and its illustrations belong to the LEGO Group.

Redrawn by Brick Studio, with parts from [LDraw.org](https://www.ldraw.org/) under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [individual authors and licences](../../../../../ldraw/AUTHORS.md).

The independent drawings and captions are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The build order, lead paths, manual touch sensor check, tray positions, empty motor test and batch procedure are Brick Studio’s interpretation. Source links identify the relevant original PDF pages, including both halves of combined roller steps and the earlier introductions of the two red pivots in step 140. LEGO shows the eight samples on a flat surface and illustrates scanning and loading on its final page. Cup spacing and encoder angles are trial settings for this guide.

## Rebuild

The [step plan standard](../../../../../STEP-PLANS.md) describes the editable assembly format. This recipe was tested with CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Open3D CPU 0.19.0, Pillow 13.0.0, GNU C++ 14.2.0 with C++17 support and DejaVu Sans. Install the fonts and compiler first. From a POSIX shell at the repository root with an active Python environment, run the following commands. The SHA-256 digest of `ldraw/used-parts.zip` is `c2c3f2aa7c0560c88dee0352a78010e8d2954fbc54d166ca879fdf64a1e32ffb`.

```sh
D=cad/rovers/geometry/models/color-sorter
python -m pip install numpy==2.3.5 scipy==1.17.0 open3d-cpu==0.19.0 pillow==13.0.0
python tools/prepare_drawings.py
python cad/step_plan.py "$D"
python "$D/illustrate.py" --only motor-mount,67
python "$D/illustrate.py" --images
python "$D/verify.py"
python "$D/verify.py" --full
```

The illustrator writes to `build/color-sorter/`. After inspecting a complete render copy `BUILD.md` into the model folder and `model.json` plus the WebP images into `robots/color-sorter/guide/`. Then run both checks against the saved guide. To inspect the geometry after a named step run `python cad/step_plan.py "$D" --step gate-close --output build/gate.ldr`. All placement numbers in the model and exceptions are stable IDs. The checker maps them to the order of insertion for the routine report.

Color Sorter uses `illustrate.py` and the shared parts box and socket marker code. In the parts file, `95646c01` combines the programmable brick and rechargeable pack. The view at step 17 separates those two pieces for installation.

## What the checks cover

The quick check compares the plan with the saved captions, pages, trays and parts. It checks pin collars against the approach side, the rocker holes in all four languages, the named exceptions and the double-pin connector arrows. It also follows every step number quoted in a caption and compares the values of the direction test and the distance in step 245 in all four languages. For buried sockets, see the matching sections in steps 130, 140 and 175. Steps 42, 46, 85 and 90 show the seated wheel shafts with 7.8 mm outside each rail. Step 134 shows the sleeve with 27.8 mm of axle on each side. Step 103 shows the first contact, with the two red pins started and the six other tips level within 0.4 mm. The outer holes are also shown before alignment at step 139.

The full check replays moves in their loose assemblies. It treats the eight samples as separate builds, checks the slide as a captive ten-piece group and distinguishes the unconnected cover picture from the numbered views. The rocker rises from below. The chute pivots through 30° on the lower peg. For the black panels in steps 216–217, the near edge of each socket starts 6 mm clear of the blue pin tip. That same edge slides 14 mm downhill to the grey elbow, including 8 mm of engagement on the pin. The sections use the final positions of panels 18 and 17. The check also measures the flush faces on the black arm and the red slide elbow in steps 119 and 193.

## Belt and touch sensor

The 50 treads include the seven already mounted on the feeder. The guides count that short strip from the free end opposite the touch sensor. Mounting links 2 and 6 are placements 238 and 234. The section in step 224 shows link 2 above the inner sprocket on the touch sensor side. The exposed bar faces the touch sensor. The clips on the 25-link return run lead as the builder feeds the strip from the opposite end. A helper holds the feeder upright while the loop is open.

Step 219 uses four five-link strips and step 226 uses three four-link strips. Each tray counts all copies once. The check treats each short strip as a loose build until the next step joins them. It follows one tread along the entire straight path, the approach to the teeth, one pitch of the straight run and five pitches around the sprocket at the touch sensor at 3° intervals. Neighbouring clip lips need to flex at the final snap. The rigid mesh check distinguishes contacts within 12 LDraw units of those fitted hinge axes from other obstructions.

Steps 234–235 use the two visible orange marks. Look straight at the front, with the touch sensor on your left. Measure horizontally from the centre of the exposed sprocket axle end (73) to the centre of the nearer open hole in the dark grey moving foot (256). The foot hides the hinge of link 6 on the touch sensor side. The marked hole is 6.8 mm farther from the touch sensor than that hinge. At first contact with the button, the visible centres are nominally 12 mm apart. At 10 mm the hinge is still 3.2 mm from the sprocket axis. These are calculated positions. A ruler cannot establish that the touch sensor has clicked.

Roll by hand with power off. Stop at the first click or when the horizontal spacing reaches 10 mm, whichever comes first. Stop sooner if unsure. Without a click, end the trial and recheck the touch sensor, bumper, belt and clearance. Only after a click, mark the outlet centre. Measure the four tray positions in step 236 from that mark. The angles in step 237 are estimates for the large motor on D. The distance diagrams omit the belt to avoid showing stationary mounts at a different feeder position. Repeat the empty hand test before a lesson as in step 243.

The touch sensor checks and limit, tray dimensions, motor angles, direction test and return procedure are additions by Brick Studio. The manual shows the complete sorter on page 114 and the yellow sample on page 115. Test the touch sensor, feeder motion and tray positions with the actual parts before relying on the calibration.

## Unpowered gate check

Try the unloaded half-turn at step 122 with the black arm exposed and the shaft separate from the motor. Follow the round end towards the yellow bushes and reverse back down. The check samples the approach from the open face every 0.4 mm from 20 mm away and the turn every degree. A 6 mm radius sphere touching the rim clears neighbouring parts by at least 5.3 mm in those poses. Stop if the shaft binds. Check the grey bush and leave enough play before fitting the motor.

With the slide and side walls in place, clearance near the raised arm is only about 4 mm. Keep fingers out of the chute. Do not try to turn the connected black arm by hand. The drawing at step 239 shows the orientation of a sample held over the entrance. Lift it out again. The check samples a centred approach to the rails, which leave just 0.8 mm on each side. These estimates cannot establish grip, friction, gate lift under load or a safe landing. Return the empty feeder to the first click by hand before starting a lesson.

## Empty direction test

Steps 240–242 check both motor directions once before any powered lesson. The chute stays empty. The outlet starts above the yellow tray, 102 mm from the click mark, so either sign of motor D has room to move. One belt link is 12 mm and one turn is ten links, so 36° at 10 % moves the feeder 12 mm. With the wrong sign the outlet still ends 90 mm from the click mark. Motor A then turns the black arm 10° and back.

The published [Pybricks example](https://pybricks.com/ev3-micropython/examples/color_sorter.html) for the same LEGO model seeks the touch sensor with a negative conveyor speed and lifts the gate with a positive feeder speed. This agrees with the signs expected here, but it is not a test of this build. With the wrong sign the black arm would meet the grey block (198) after about 16°, so the test stops at 10°. The gate starts to lift only at about 93°, well beyond this test. From behind, 92 % of the round end remains visible over the EV3 in the calculated view.

The model check repeats these distances, both directions of the black arm and the view from behind. It cannot establish the sign of a real motor or lead, the stopping distance, or free movement under power. Stop with Back at the first wrong move. Step 243 returns the feeder by hand with the power off. The touch sensor is never sought with a motor.

## Battery change

Steps 244–248 are an addition by Brick Studio for AA batteries. The rechargeable battery is charged through its own socket in the finished robot. Six AA batteries also fit, but the frame, both white arms and their pins cover the lid. The EV3 comes out in one piece with the upright and the brace on the touch sensor side. It slides sideways off the pins, which reach 8 mm into it, and then straight out along the axis of step 22. Only lead 3 has to be unplugged, because it runs through the light grey frame. The other three leads reach at their real length with the EV3 on its screen behind the robot. The counts above cover the build only.

The model check moves the EV3 out in 1.2 mm steps, which is also its way back in. It is free after 9.6 mm sideways. The seated plugs keep the same 0.2 mm at the latch as in step 22, and the feeder may stand anywhere on the belt. In all four poses the leads stay at least 1.6 mm from the parts and 6.5 mm from each other. The check cannot tell how tightly the pins hold or which half of a pin stays behind. Try this once with the actual parts.

## Lead clearance

The drawing uses 0.4 mm per LDraw unit. Every lead is a flat cable, 6.4 × 2.4 mm, between two keyed 933c01 plugs with an offset latch. The plugs sit in the sockets of the LDraw parts. The section and the point where the lead leaves the plug follow the moulded stub of 933c01. The ribbon twists along its path so that it bends over its flat faces. The path between the plugs is an estimate for a real lead. The colours in the pictures only trace the black leads.

Input 1 opens beside the light grey 5 × 7 frame from step 16. The side view in step 22 shows this plug with its latch and the first bend of the lead. Feed the free plug of lead 3 through the opening first. The EV3 then slides along the same axis. The check moves both plugs and leads through that motion in 0.4 mm steps. The housings stay 4.0 mm from the frame and the first bend of lead 1 stays 2.2 mm away. The tips of both latches come within 0.4 mm of it, and the latch of plug 1 within 0.2 mm. A plug that is not fully in will touch. Stop and lift the EV3 out if a plug, latch or lead touches the frame. Never squeeze a plug or kink a lead to make it fit.

| Lead | Drawn length | Real length | Smallest bend over the flat faces | Smallest bend across the width | Smallest gap to a part |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 to the touch sensor | 342 mm | 350 mm | 5.3 mm at the socket | 59 mm | 2.0 mm |
| 3 to the colour sensor | 243 mm | 250 mm | 17.5 mm | 37 mm | 2.4 mm |
| D to the large motor | 490 mm | 500 mm | 7.6 mm | 25 mm | 4.7 mm |
| A to the medium motor | 350 mm | 350 mm | 8.6 mm | 59 mm | 5.5 mm |

Lengths run from nose to nose of the plugs. Each plug slides 24 mm out of its socket without touching a part, with at least 7 mm of room beside its latch. The loose leads of steps 20 to 33 are drawn at their full length. Later parts pass the fitted leads with at least 1.8 mm to spare. A has no spare length in this estimate. Its loop opens and closes through 49 sampled poses and stays at least 15 mm from the other leads.

Check real lead length, stiffness, slack and balance at both ends of travel. No program runs during the manual trials in steps 234–240 and 243. Before a powered lesson verify the click of the touch sensor, braking distance, free gate return and discharge with a supervisor.

## Catch trays and feed order

Use [batch.py and the loading instructions](../../../../../robots/color-sorter/BATCH.md)
after the empty trials. The long trays allow for forward motion after the
sample leaves the sloping chute. Draw the three revised trial views with
`python "$D/illustrate.py" --only 236,237,240` and rebuild the text with
`python "$D/illustrate.py"`. Parts, wires, cam and step IDs are unchanged.

# One-motor Rover

One 45544, 174 pieces plus three 25 cm leads. See [sources](../SOURCES.md). The arrows in the instructions show insertion. In step 129 the chassis, tyres and motor case are left out to reveal both drives.

The red 99617c01 hub is 24 mm across. Centre the 96 mm axle at step 19. The nominal exposed length is 36 mm each side, about 35.8 mm to the bevel in the drawing. Leave 4 mm on each side of the hub before the bush and gear. The outer faces are then 24 mm from the centre. They sit just inside the rails. An additional 24 mm of axle projects per side before fitting the rails. Use a yellow half bush alongside as a gauge, then put it back.

The central tooth bands of the two 16-tooth gears span x = 45.25 to 54.75 LDU. Their equal 16 mm centre distance in the side plane cannot compensate for an axial error. Against the red hub the driving band would end at 44.75 LDU and miss. With both gears in line the nominal overlap is 3.8 mm. A combined 1 mm shift still leaves 2.8 mm. In step 31 turn the pair by hand. Both must turn in opposite directions without binding. Check both gaps again if one gear slides while the rails go on.

## Which side moves?

In a side view put the wheel at (0,0). Coordinates are forward and down in 8 mm pitches. The sensor end is forward. With forward to the right, positive rotation is clockwise. The large motor drives the left shaft at (−1,−4). Two equal 16-tooth gears reverse the right shaft at (1,−4). Each shaft has an 8-tooth pinion driving a 24-tooth wheel on a swinging arm of radius 2. The blue pin turns with that gear. Friction at its round end pulls the arm into or out of mesh. When engaged the intermediate gear drives a second 24-tooth gear on the wheel, so three motor turns give one wheel turn. The other wheel can coast forward.

For pivot P and arm angle h, the idler centre is I = P + 2(cos h, sin h). Solve |I| = 3 for engagement. The left arm travels from 21.94° to 32.65°, the right from 45.34° to 60.72°. At the stops the tooth tips clear by roughly 0.99 and 2.29 mm. A full revolution per wheel sampled every degree and 80 arm positions per side in the chassis showed the expected contacts at the joints. Sweeping the tooth outlines separately gives nominal gaps of about 0.04, 0.15 and 0.20 mm for the three mesh types. Verify actual teeth, axle support and drag at steps 83–84.

## How far before the tyre moves?

Let A be input angle on the selected side, B idler angle, O wheel angle and β the direction from I towards the output. With the phase of the model, 3B = 4h − A + 22.5° and B + O = 2β + 7.5° modulo tooth pitch. Thus A = 4h − 6β + 3O modulo 45°. Through tooth entry, with the wheel held, the input changes about 4.65–5.33° per degree of arm movement. This branch has no dead point. The first free travel is about 3.6° on the left or 8.3° on the right, then about 35.7° of input to mesh. Allow up to 45° for indexing. Estimated take-up is 39–84° left and 44–89° right plus up to about 8° and 11° of gear play respectively. Tooth tips can meet. Never push them together by force.

Start with 60° of take-up for each side and tune separately. A 180° stroke then gives 120° of useful input, 40° or about 19.55 mm at the 56 mm tyre and about 8.75° of yaw assuming the free side stays still. The track is 128 mm. Coasting changes the result.

## Wheel stops

The yellow half bushes sit inside the rails. Outside, preserve slight gear play before fitting the grey bushes. Each rim hub touches the outer face at 56 mm from the centre line, 8 mm inside the wheel centre. At 64 mm the shoulder mark reaches 78.24 mm, leaving 1.76 mm to the outer rail. The inner tyre edge is at 50 mm. The axle tip is 95.8 mm from the centre line. Check for about 18 mm beyond the bare tyre at 78 mm. The seated hub sets the position. Keep at least 1 mm each side and check a full turn after closing the frame.

## Stops on the outside

The red arm turns on a smooth grey pin at (−1,−5). A keyed 8-tooth gear three holes away traces the 40-tooth gear as a catch. It cannot spin on the arm. A projected tooth sweep every 0.01° over the repeating 9° sector and arm samples 0.025° apart give a seat near 42.6–47.0°, about 1.31 mm of lift. Gravity brings it back. From each sampled seat, following contact backwards predicts a catch after 0.34–9.33° of wheel movement, up to 4.56 mm at the tread. This is a one-way stop with play. A tip mass falling freely through 4.4° takes about 0.023 s compared with 0.146 s per tooth at 185°/s motor speed. Test all 40 clicks on each side by hand. Reject a sticky pivot, a loose tip gear or skipping under reverse load.

With 3.2 g for an idler and pin plus 1 g for the link, the larger gravity torque about its pivot is about 0.54 mNm. Relative rotation at the blue pin is one third of the input-to-arm difference. Allow at least 1.62 mNm of pin drag plus bearing losses for reliable lifting. With 850 g design load, 4% rolling resistance, 70% transmission efficiency and 5–20 mNm drag per blue pin the motor needs roughly 9–24 mNm before latch drag, starting and tyre scrub. Worn blue pins may fail to lift the arms. Binding pins may stall the motor.

## Frame and service

For estimated loaded brick masses of 265–330 g, approximate rover mass is 764–829 g. With the steel ball 80 mm behind the axle, the body slopes back about 2.16°. The mass centre projects 34–35 mm behind the wheel line with at least 23.5 mm lateral static margin after allowing the entire 1.44 mm inward shift of each contact point. Allowing a further 4.8 mm uncertainty gives an estimated tipping threshold near 2.0 m/s². Try slow starts on a flat floor. The sensor housing clears the floor by about 9 mm. Test the light readings on both surfaces.

Both battery types fit. Charge below the numbered sockets. Release the tape, unplug and lift the EV3 off the four pins to open the battery compartment. Both packs clear on the vertical path. The B, 3 and 2 routes use about 21.68, 22.52 and 21.90 cm including plug allowances. Sampled bend radii are at least 9.9, 7.9 and 18.2 mm. The six cable exits and six straight plug approaches were checked in the model. Keep slack up by the case with paper tape. Test all latches and the lead bends by hand and repeat the wheel checks with the leads in place.

## Regeneration

Use Python 3.12, NumPy, Pillow, Open3D CPU 0.19, DejaVu Sans and the repository LDraw archive. From the root, run the commands below. The editable inputs are model.ldr and plan.json. The outputs are guide/model.json, guide/cover.webp, numbered WebP files and temporary check images in build/one-motor-rover. For a selection append space-separated step numbers to render.py. Use meta to refresh the reader and cover only.

```sh
python ldraw/check.py robots/one-motor-rover/cad
python cad/step_plan.py robots/one-motor-rover/cad
python robots/one-motor-rover/cad/render.py
python tools/routine-check/routine.py robots/one-motor-rover/cad/model.ldr build/one-motor-rover/reader.json --library ldraw/used-parts.zip --sets 45544
python tools/routine-check/battery.py robots/one-motor-rover/cad/model.ldr
```

See [drawing terms](../../../DRAWINGS.md).

## Heading and steering

The gyro on 2 faces upwards, fixed to the upper outer 13-hole rail on the left from step 96 at two holes 16 mm apart. The 2.16° pitch reduces the vertical reading by about 0.07%. Check that a right turn gives a positive angle. Keep the rover stationary during startup. Sampling can take longer when a device loses contact, so every powered pulse ends in a brake command before another gyro sample.

If the idle tyre rolls a fraction k of the selected tyre's distance, the heading change per motor degree after engagement is 28 × (1 − k) / (3 × 128) degrees. Forward travel instead scales with 1 + k. The short steering strokes use the ratio (1 − k) / (1 + k) to keep travel approximately constant. A half-degree offset allows for whole-degree reporting and brake travel. Carrying the rounding remainder into the next pair shares the error. For the long turns, aim directly at 90°, 180°, 270° and 360° from the start. A 1510° cap allows 90° up to a theoretical 18.26% coast with perfect pickup calibration. A delayed pickup, tyre slip, gyro drift or movement during braking can reduce this margin. Abort and check the catches when the turn cannot finish.

The floor check is essential. A gyro can detect the absence of the requested turn while the motor turns. It cannot tell whether a wheel slid or rolled, and drift can imitate slow motion. Cut six bright 4 × 8 mm tape strips per tyre. Wrap each over the outer shoulder, equally spaced like the hours 12, 2, 4, 6, 8 and 10. Keep the middle tread bare. Power off. Remove both ends of B. Have an adult turn each wheel forward once by hand. From above keep the display and a mark on each tyre in sight throughout. Reject the run if any start is hidden. A stroke count alone proves nothing. Film both shoulders from above. Do not run with a sticky or skipping catch, poor release or unstable readings.


## Weighted catches and a second attempt

The two black 20-tooth gears are weights. Each rides outside the red arm on a 3L axle. Its inner face is 104 mm from the centre plane, beyond the frame and the 40-tooth wheel. It cannot mesh with that wheel. Even at maximum drop, a 12 mm radius leaves about 38 mm to the floor. Keep the two outer faces clear, including when using the stand.

At 47° plus 3° pitch and play the tip has a horizontal lever of at least 15.4 mm. Even 1 g of added mass gives 0.151 mNm more restoring torque, before counting the longer axle. A larger mass alone cannot shorten a frictionless fall. With half that extra torque lost to pin drag the tip alone would still cover 4.4° in about 35 ms. At 210°/s the 3:1 drive allows 129 ms per tooth. This estimate assumes a loose grey pivot. The 40 manual drops per side test the assumption.

At 850 g on the heavier battery, 6% rolling resistance and 60% efficiency, tyre demand reflected to B is 7.8 mNm. Two 20 mNm idler drags at one third speed add about 13.3 mNm. Even lifting two extra 2 g weights by 1.31 mm each tooth only adds 0.19 mNm on average at that efficiency. Breakaway and scrubbing can be higher. The timed progress check stops a stalled shaft.

A level heading after the slack setting plus 60° can mean tooth tips meeting. Allow 40° for a late pickup and 20° for the first visible degree. At 12% coast and 2% slip one degree needs about 15.9° of input. Brake, unload by 18° with a 30° measured ceiling, then try once towards the original heading. Require at least 40° in both the minimum and middle settings on the opposite side. The lower bound comes from the last settled sample before any tyre movement. The 30° ceiling leaves 10° for variation. Stop on a tighter setting. Check both tyres because a gyro cannot distinguish straight rolling from a missed change. A second miss stops. Long turns reduce power for the last 4°. At 12% coast 90° needs 1403° before slip. With another 2% loss it needs 1431°. Allow another 40° for a late pickup. The 1510° ceiling covers this combination with 39° remaining. At 18% coast even without slip it needs 1505°. Check drag and the floor above 12%. At 8% coast and 2% slip the estimate is 1369°.


The yellow stand supports the two lower rails 56 mm apart, from z = −70 mm to +8 mm. Its top is 36 mm above the board and 3.6 mm below the axle centre. Nominal tyre clearance is 11.6 mm. The ball lies behind the supports. Fix the frame to prevent motion while the mechanism runs. The stand program brakes before sampling, waits 40 ms to settle, displays B and holds for 140 ms. Reject a bracket wider than 10°. Do not touch the drive while powered.

On the stand use 141°, 150°, 159°, 168°, 177° and 141° for each pair. With no idle rollback the intervening shaft travel sets the next pickup modulo one 45° tooth. The five 9° offsets sample that pitch. Record the actual angles after braking. Zero minima disable backoff until measured. A minimum above the median invalidates the setup.

A recurring start delay can consume a 20 ms command. If the shaft stays still or falls at least 14° behind, check it every 10 ms for at most 210 ms more, up to 28° per pulse or 5° near the target and on the stand. Brake before each gyro read. After pickup, 90° of shaft travel without a new heading towards the target stops a corner. At 12% coast and 2% slip, 90° should give about 5.5° of yaw.

For straight strokes in the square allow 192° beyond the slack setting. At zero coast, 2% slip and 40° of extra pickup delay, a 10° yaw change needs about 180° including the delay. The heading still ends the stroke. The last few degrees of commanded travel call for at least 16% while progress is needed. During reverse relief use the same 18° threshold for starting and extending a pulse. A 20 ms delay after each brake could otherwise trap a partially completed reverse.


### Check rolling distance

On a level floor with a ruler in the video, follow the midpoint of the wheel axle along its whole path. Include coasting. Sum signed turns of the two tyres independently and use the average. With no skid this predicts the length of the midpoint path, including curved strokes. Each of six equal intervals represents π × 56 / 6 = 29.3 mm. A stationary wheel contributes zero. Lost motion before pickup also contributes zero.

For a clear view with start and end within an eighth of an interval and a ruler trace within 3 mm, allow 7.4 + 3 mm reading error. Even an effective radius 2 mm below nominal changes the prediction by 13.3 mm over 186 mm. A whole interval of disagreement is reason to stop. A 185 mm roll giving 139 mm ground travel fails this check. A 145 mm roll giving 143 mm travel passes. If the view is too poor to decide, repeat the recording. This screen is for gross slip. Smaller losses still affect the measured result.

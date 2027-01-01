# Open Rocker

Use the [illustrated build](../../../../../robots/open-rocker/GUIDE.md) with one Core Set 45544. Keep both ends of the motor lead out for the first exercise. The paper, pad and calibration tools are not in the kit. Keep hands out of the whole sweep. Stop and switch off before going near the arm.

## Set the strip

Face the sensor end and look from above. Tape stiff card 64 × 5 mm across the top rails at their third holes from that end. Use the white rail centre as the datum. The shaft lies 24 mm left of it. Put fine marks 24, 43 and 52 mm to the left of the dot at the white hole. Look along the rails to align the axle centre with 28 and 19 mm. A 1 mm thick strip raises the lines to within 1 mm of the axle end. A 3° sighting error then contributes about 0.05 mm compared with 2.52 mm at the floor. Check for curling, loose tape and an angled view. Repeat the alignment after any knock. The 5 mm strip spans 61.5 to 66.5 mm from the hub along the rails. A 56 mm arm with a 4 mm end radius stays inside 60 mm. Remove the strip before plugging in the motor. Replace it for the final check with A unplugged.

The sensor foot moves one pitch and the motor foot two pitches toward the sensor. Two black pins hold each red foot independently. On each of the four rods put a full bush above the upper rail and two half bushes below the lower rail. The bottom of each pair lies at 28 mm below the shaft plane, even with the original grey foot. Pick the frame up and put it down again before trying the rocker. Check for rocking, missing pins or bushes that slide off.

The straight arm in model.ldr is the assembly position. The cover shows the working position.

## Travel and load

The roller centre is 56 mm from the shaft. From a line through the shaft parallel to the rails the start angle is asin(28/56) = 30°. Half a millimetre of placement error changes it by 0.60°. The switch must close by 19 mm or 19.83° in all three hand trials. The guards are 32 mm from the hub, with a combined half-width of about 7.6 mm. They meet at about 13.74°. This leaves about 6.09° after the latest acceptable contact. Allow 0.5 mm of extra width and that limit rises to 14.67°. An additional half millimetre of error reading the trip reduces the gap to 4.6°. Check the gap from above and reject any rubbing.

A 4 mm radius bush at the nominal guard is 13.3 mm off centre. With the button face 4 mm off centre at full stroke, the pad still has about 5.3 mm of depth. The 4 mm spacer test checks compliance beyond this point. A net 200 g on the scale is about 1.96 N. This is a static acceptance test on the pad, not a certified dynamic force limit. Discard foam that hardens, creeps, slips, bottoms early or fails to return. A pad can pass this test and still be too soft to close the switch. The unpowered trial rejects that case.

Reset means the switch opened again and the shaft returned close to its starting count. Check the 28 mm line with the motor unplugged before every launch. The controller uses short taps separated by brakes. At 1000°/s no load, 22% for 6 ms represents 1.32° before coast. It checks contact at the brake and every requested 5 ms during the 80 ms pause, latches a trip, rejects a rebound or a second contact, accepts no contact before 5°, ends an unsuccessful search at 12° and rejects readings above 13°. A trip must remain present for a further 100 ms under brake. On the way back the program now aims for encoder zero. Normally the motor gets a 6 ms tap and a brake. A second attempt gets 7 ms, limited to 6 ms near either end. A third attempt after demonstrated motion checks the shaft and switch after 3 ms and then every 2 ms of requested wait. Brake on a change. Give up after 35 ms. A confirmed release may precede the next degree. If the third tap just releases the switch, start a new count from there. The return uses 11% duty.

Only two missed taps at the unloaded zero can select the slow startup path. In that case monitor every start with the same checks and a 100 ms limit. A stalled shaft stops the run. A switch that closes at a frozen zero stops it too. Requested waits exclude controller and sensor latency. The encoder cannot protect against both frozen feedback and a failed switch. Keep the guards, use the qualified foam and test the switch by hand before connecting A.

At a 220°/s upper estimate, 6 ms plus 8 ms of full-speed travel for sampling delay and braking gives 3.08°. For 11.5° of prior travel and a 29.4° starting angle this leaves 14.82°, about 1.08° before the nominal guard. This estimate requires working feedback. Actual delays and speed matter. In 540 simulations with recurring startup delays of 0, 2, 4, 6, 8, 10, 20, 40, 60 and 80 ms, coast of 0, 5 or 8 ms, three voltages, three settings and two play values, every run pressed and released once. At encoder home 172 tips needed more than half a millimetre of adjustment. The largest error was 0.92 mm. Even a fixed 2° overrun per brake gave one press and full release at 6.6, 7.5 and 9 V in the model. Fixed 3–5° overruns went past home and failed the return test. Do not start another run from there.

Sampling can miss a change faster than the sensor or controller. Check the real machine for chatter. A late trip, excessive play, slipping tape or a delayed brake can eat into the guard clearance. Stop after any contact with the guard. Never increase the power to overcome a missed contact.

The example load model in tests/test_open_rocker.py uses a 0.54 N trip, 4 mm travel, a 0.23 N/mm initial pad slope and a softer slope after 3 mm. It checks 6.6, 7.5 and 9 V, half a degree of lost motion and starting error. These are sensitivity cases. Real switch force, short-pulse motion, compression and recovery require measurements.

## Support and service

The beam pairs and red elbows straddle both devices. Both rings on the inner axle take the stop load. Use holes 2 and 8 on both grey EV3 feet. The EV3 stays separate with its display, USB, keys and charging socket accessible. Release both cables and feet before changing batteries. Each 25 cm lead has its own loop on the socket side.

From the repository root, prepare the drawing library as in DRAWINGS.md, run python cad/step_plan.py cad/machines/geometry/models/fll-662 and then python cad/machines/geometry/models/fll-662/render.py. The numbered frames, cable views and setup diagrams use [the plan](plan.json). See [sources](SOURCES.md).

# Open Rocker

Use the [illustrated build](../../../../../robots/open-rocker/GUIDE.md) with one Core Set 45544. Keep both ends of the motor lead out for the first exercise. The paper, pad and calibration tools are not in the kit. Keep hands out of the whole sweep. Stop and switch off before going near the arm.

## Set the paper lines

The front is the sensor end. Look down and use a ruler parallel to the white rail. Extend the motor centre line onto paper beyond the feet, then measure 28 and 19 mm to the left at two points. Join each pair. Tape the feet to the paper if they shift. The axle at the free end starts on 28 mm with the arm pointing towards the sensor. The straight arm in model.ldr is the assembly position. The illustrated cover is the working position.

## Travel and load

The roller centre is 56 mm from the shaft. From a line through the shaft parallel to the rails the start angle is asin(28/56) = 30°. Half a millimetre of placement error changes it by 0.60°. The switch must close by 19 mm or 19.83° in all three hand trials. The guards are 32 mm from the hub, with a combined half-width of about 7.6 mm. They meet at about 13.74°. This leaves about 6.09° after the latest acceptable contact. Allow 0.5 mm of extra width and that limit rises to 14.67°. An additional half millimetre of error reading the trip reduces the gap to 4.6°. Check the gap from above and reject any rubbing.

A 4 mm radius bush at the nominal guard is 13.3 mm off centre. With the button face 4 mm off centre at full stroke, the pad still has about 5.3 mm of depth. The 4 mm spacer test checks compliance beyond this point. A net 200 g on the scale is about 1.96 N. This is a static acceptance test on the pad, not a certified dynamic force limit. Discard foam that hardens, creeps, slips, bottoms early or fails to return. A pad can pass this test and still be too soft to close the switch. The unpowered trial rejects that case.

Reset means the switch opened again and the shaft returned close to its starting count. Check the 28 mm line with the motor unplugged before every launch. The controller uses short taps separated by brakes. At 1000°/s no load, 22% for 6 ms represents 1.32° before coast. It checks contact at the brake and every requested 5 ms during the 80 ms pause, latches a trip, rejects a rebound or a second contact, accepts no contact before 5°, ends an unsuccessful search at 12° and rejects readings above 13°. A trip must remain present for a further 100 ms under brake. On the way back the program now aims for encoder zero. Across 18 load cases the largest predicted line displacement from the initial position fell from 1.26 to 0.31 mm. Any original line error adds to this. Sampling can miss a change faster than the sensor or controller. Check the real machine for chatter. A late trip, excessive play, slipping tape or a delayed brake can eat into the guard clearance. Stop after any contact with the guard. Never increase the power to overcome a missed contact.

The example load model in tests/test_open_rocker.py uses a 0.54 N trip, 4 mm travel, a 0.23 N/mm initial pad slope and a softer slope after 3 mm. It checks 6.6, 7.5 and 9 V, half a degree of lost motion and starting error. These are sensitivity cases. Real switch force, short-pulse motion, compression and recovery require measurements.

## Support and service

The beam pairs and red elbows straddle both devices. Both rings on the inner axle take the stop load. Use holes 2 and 8 on both grey EV3 feet. The EV3 stays separate with its display, USB, keys and charging socket accessible. Release both cables and feet before changing batteries. Each 25 cm lead has its own loop on the socket side.

From the repository root, prepare the drawing library as in DRAWINGS.md, run python cad/step_plan.py cad/machines/geometry/models/fll-662 and then python cad/machines/geometry/models/fll-662/render.py. The numbered frames, cable views and setup diagrams use [the plan](plan.json). See [sources](SOURCES.md).

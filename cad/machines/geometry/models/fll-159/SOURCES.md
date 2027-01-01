# Twin Ball Collector

Our own design, checked in CAD, not built yet. The idea of a robot that collects table tennis balls in two lanes comes from [FLLCasts material 159](https://www.fllcasts.com/materials/159-wro-better-robot-for-collecting-ping-pong-balls), [160](https://www.fllcasts.com/materials/160-wro-better-robot-attachment) and [tutorial 168](https://www.fllcasts.com/tutorials/168-contain-and-release-ping-pong-balls-wro-elementary-2015-part-3). Our chassis, lanes and paddle shaft are different. The balls stay on the floor. There are no belts and no raised container.

## How the collector works

Use both paddle banks as one gate. The assembly drawing shows the meshed gears with the arms 15° from vertical. Step 70 shows the open position at 120°. Turn D by hand with the leads out. Set the long arms straight down with the short tips pointing to the EV3. This closes the two 48 mm lanes. Now swing the long arms forward to 30° above horizontal. This is open. The two gears reverse the rotation. D negative closes the gate and D positive opens it. B and C positive take the robot towards the balls.

Each 40 mm ball stays on the floor. The shaft is 64 mm ahead of the centre of the back stop. At rest the ball centre is about 40 mm behind and 34 mm below the shaft. The tips reach less than 29 mm. Raising the arms alone leaves the balls behind the shaft. Roll the chassis back with the gate raised. The 11L divider ends 28 mm beyond the shaft. The whole ball must pass it.

## Offline checks

See the [two-ball test](../../../../../tests/test_twin_ball_collector.py). It follows each centre on a horizontal hard floor. Both balls must meet a closing paddle, meet the closed gate on the reverse test, and clear the divider after opening. Start the centres 29 and 31 mm ahead of the shaft. The two tracks have different rolling resistance. In 48 combinations of program, motor rate (72% or 125%), traction (80% or 100%), radius (19.8 or 20.2 mm) and angle offset (±6°), the last reverse covered at least 118 mm. Both rear edges finished over 58 mm forward of the shaft. Allow another 6 mm for play. These are calculations with inelastic contact. The balls must roll freely. Side drift, bounce, motor response at low battery and grip still need a floor test.

Two grey slotted tubes replace two pairs of bushes. The red joiner only connects the two ends in the middle. Each 10L wheel axle has an inside bush and two outer bushes. Two braced 11L beams take the place of a second large frame. This leaves two independent bays with a common shaft. Three black leads connect the drives on B and C and the gate on D. The centre paths are 32.56, 33.70 and 23.51 cm. Use 35, 35 and 25 cm. Release the rear support as a unit before changing the battery.

[Regenerate the guide](BUILD.md) · [Part and drawing credits](CREDITS.md)

# Through Shaft

[Four-language steps](../../../../../robots/through-shaft/BUILD.md) · [Kit](kit.md) · [Origin](SOURCES.md) · [Program](../../../../../robots/through-shaft/PYTHON.md)

## What carries the load

The large motor on B turns a single 12L rear axle. Keep the 56 mm rims deep face out. Two bushes between each hub and the motor centre the shaft. The ends take yellow half bushes. The existing two frames and rails carry the EV3 on four pins. Charge at the rear. Hold the bars down while lifting the brick off for the battery lid. Route the 25 cm B lead below the front USB socket and keep both cables clear of the steering motor.

A drives a 7L spindle through the new red beam. This fixed round bearing is one hole below the socket. Its two pins go directly into the motor. It takes transverse force beside the 8 mm socket engagement. The wheel axle line trails the steering axis by 8 mm. The steering spindle passes through the centre of the forward grey bar into the keyed black block. Keep the bush under that block and both spacers above. The lowest part clears the floor by 2.87 mm. Budget 1 mm for tyre compression, 0.5 mm for end play and 0.4 mm for roll. Check for daylight under the bush on a flat hard floor.

The two 4L front axles stop 16 mm apart. Leave the central round hole empty. Hold one front tyre and spin the other before fitting the carrier. The section views show the bearing at the inner end of each 4L shaft. If a wheel drags, ease the inner yellow retainer away from the black block a fraction. The centre bush must stay against the spindle end. Both wheels clear the stationary frame by at least 20 mm throughout the hand check at ±12°. There are no stops for forcing a tighter angle.

## Rolling test

Use bends.py in Brick Studio. Start straight and hands off. The large motor starts 180 ms before the steering motor. The drive stays on through both bends. A correction on A requires 2–42° of signed travel on B since the last sample. A is held between 60 ms corrections. Both bends need at least 12 samples near the requested 8° of lock. The straight sections need a reading within 1° before continuing. Only a complete trace earns the short reverse. An encoder cannot see a detached spindle or sliding wheels.

At 168 mm wheelbase and 8° lock the ideal radius is 1.20 m. The front wheels, 68 mm apart, need about 5.7% different speeds. Their independent bearings allow this. The rear pair still needs about 3% slip per tyre. A rolling transition at 8° requires each front wheel to travel about 4.75 mm relative to the pivot. The two rollers can now turn in opposite directions. For a stress estimate at 3 N front load, the locked static pair at friction 0.6 could demand 0.065 N m. Even allowing 0.10 rolling resistance and another 0.6 times load at the 8 mm trail gives about 0.025 N m. This is a conditional comparison, not a motor rating. Check the rear tread can scuff gently on the chosen surface. Stop for chatter or visible twist.

## Replay

Run check_floor.py with Brick Studio and its matching library on the Python path. It compiles and simulates the classroom file, then replays the same decisions with 1.5–2.95° per steering pulse and 81–160°/s at B for low to high battery response and load. The floor cases include 0–25% slip, 0–1.5° backlash, 65–100% yaw response and drift up to 0.4° per 100 mm either way. The 480 cases give 250–721 mm forward travel with two opposite turns of 1.47–13.29°, each greater than twice the straight drift over the same distance. Seven faults stop without reverse. These are trial assumptions. Mark actual direction on the floor before and after each bend.

With the model repository and ev3-libs on the Python path, check_turn.py tests the separate finite-pulse encoder exercise, including seven faults. check_fit.py checks geometry, sweep, USB and cable paths. For drawings use cad/vehicles/generate.py through-shaft --images. Generate service views with battery.py and an output folder. Copy the six web images to the robot battery folder before regenerating the full reader.

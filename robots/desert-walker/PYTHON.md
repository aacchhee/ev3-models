# Desert Walker

Our own design, checked in CAD, not built yet.

Fit the rechargeable battery or six AA cells. Facing the same direction as the camel, connect the right large motor to B, the left large motor to C and the ultrasonic eyes to 4. Check the crank positions at step 105. Lift it and turn a rear gear gently by hand for one revolution. Stop if either side binds.

In **Model files**, download a program and use **Open code** in Brick Studio. Transfer it to the EV3 and run it there with the camel on a dry, flat floor. Keep fingers out of the gears. The motors share an axle. Both use the same positive speed to walk towards the head. Never command a turn with this drive.

| File | What to try |
|---|---|
| [walk.py](walk.py) | Three shaft turns at speed 12, at most 12 seconds. Measure six steps along a ruler. Expect about 68 mm before slip. |
| [stop.py](stop.py) | Same limit. Stand a wide book higher than the eyes 20 cm ahead. A reading of 180 mm or less, or no echo, stops both motors. Low objects may escape the high sensor. |
| [stride.py](stride.py) | Three turns at speed 9, at most 16 seconds. Mark alongside the eyes in the five-second pause. Three more turns at 12 follow a completed first run. Divide each distance by six. The crank sets the stroke. Grip and slip change the distance. |

Each run samples both encoders every 80 ms plus instruction time. Loss of forward progress, more than 20° difference, either angle limit or the timer stops both outputs. If it stops early, check the alignment, shaft and leads before trying again.

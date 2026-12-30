# Driving the wheelchair

Download [drive.py](drive.py), [wall.py](wall.py) or [smooth.py](smooth.py) under Model files and choose **Open code** in Brick Studio. The programs run on the brick. The simulation shows the shaft angles. The linkage and real echoes require the model.

The eyes on 2 face forward. Connect the upright gyro to 3. Use steps 123–130 with power off before each run. Remove the two yellow handles, both guides and the card before switching on. From the rider’s seat C is the left hand and B the right hand. Set both short black wheel cranks level and pointing forward, with the short red motor cranks pointing up and about 17° towards the back. Start drive.py on a clear floor. Tap Left for one short straight test. The centre button requests a stop. Keep hair, sleeves and fingers away. Watch both tyre tops move towards the eyes. The message Forward? asks you to verify this. Stop if either wheel reverses or the chair does not advance. Only after a successful trial, switch off, unplug B and C, reset both cranks as in 128–130 and remove all tools. Reconnect both leads. Start the selected file afresh and tap Right for the full run. Only use a clear level floor away from edges.

- **drive.py** stops at 55° per motor without pivoting in the Left test. Right commands both hands together for one revolution. Both hands must be at the forward index for ten samples (about 0.2 s) before C holds and B turns once more. Expect about 176 mm straight, a left turn of about 115° and matching final phases. The program slows the outside wheel for a lagging turn and uses the gyro on 3 to reject a missed pivot. Compare Left turn with the floor marks.
- **wall.py** watches the distance on 2. It stops at a reading at or below 180 mm, above 2400 mm including loss of echo, or after three turns. Allow braking room. If the wall threshold is missed, a second limit uses half the larger hand angle in degrees as millimetres, with 100 mm reserved from the initial reading. On the nominal linkage the ripple above this estimate is under 18 mm. This cannot detect an initially wrong range. Both range projects also require a fall of 7–65 mm per 55° of left-hand rotation. A stationary reading, excessive slip or bad echoes can trip this guard. Use a broad wall and stop manually on any discrepancy.
- **smooth.py** starts 600–850 mm from a broad flat wall. At the default 45 degrees per second the display compares the first two seconds of each revolution. First the hands turn evenly. Then a table of target hand angles compensates for the wheel speed. Do three runs with the same start marks and compare the two distances within each pair. The ideal readings are 39 and 19 mm, then 22 and 22 mm. Only the default rate gives one-second windows. Noise, backlash and the starting phase all affect the readings.

These programs use direct shaft angles. Negative motor rotation rolls the wheels forward. If you move a plug, update LEFT, RIGHT, EYES and GYRO where used in the program. Keep rate between 35 and 50 degrees per second. Each loop limits duty to 40%, checks the encoders, direction, progress and target lag and cuts power after 34 seconds. Use two distinct motor ports. Operator stop means the centre button was pressed. Check echo/range means a missing or unsuitable wall return. Drive fault means stop and inspect the mechanism. If either side sticks, stop, unplug and check both shaft tips before retrying. Disconnect and restore both forward marks after each trial. Measure straight travel and turn against marks on the floor. A moving hand alone cannot confirm tyre travel.

For the model API use body coordinates with positive speed for forward motion. Raw motor commands use the shaft direction. Dimensions are in metres.

```python
from models import robot_for
from robot import brick_lesson

Chair = robot_for("chebyshev-wheelchair", left_motor="C", right_motor="B",
                  eyes=2, wheel_diameter=0.056, track_width=0.088)

@brick_lesson(robot=Chair)
def sample(r):
    r.move(degrees=360, speed=6)
```

The mean ratio is −1. The geometry API is an approximation for partial turns. See [the calculation](cad/BUILD.md).

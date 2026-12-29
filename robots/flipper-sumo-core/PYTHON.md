# Find an opponent · Flipper Sumo Core

Use the Core version with the fork down. Put it on a dark mat with a broad, bright border on the floor. Keep hands away from the fork. Use A for the fork, B for the left wheel, C for the right wheel, 3 for colour and 4 for ultrasound.

## Try it in Brick Studio

Open Python, replace the example with the lesson below and switch to Blocks. If the virtual brick panel is closed, select **Simulate** once to open it and let the run finish.

Choose a preview length of 30 seconds. **Before each run**, set the brick button, reflection on port 3 and distance on port 4. Then select **Simulate** and let the program stop by itself. The preview uses the values it had at the start. Try each row as a separate run.

| Brick button | Reflection on 3 | Distance on 4 | What to watch for |
|---|---:|---:|---|
| Center | 20% | 800 mm | The wheels turn in opposite directions 15 times. |
| Center | 20% | 200 mm | Both wheels drive forward in 15 short moves. |
| Center | 20% | 50 mm | Motor A lifts the fork once and lowers it. |
| Center | 60% | 50 mm | The bright edge takes priority. The robot backs up and turns away. |
| Center | 20% | 29 mm | The object is too close. The motors stay still. |
| None | 20% | 800 mm | The robot waits five seconds without moving. |

## On the mat

Press the centre button within five seconds of starting the program. The program reads both sensors before each short move. It stops after one lift, one retreat, a reading below 30 mm, or 15 moves. Without a button press it times out with the motors still. Use the Home Set 31313 version for remote control.

The wheels are 56 mm across and 136 mm apart. A 35° move covers about 17 mm. Reversing 70° covers about 34 mm. A 36° spin of each wheel turns the chassis about 15°, and 364° turns it about 150°. These estimates assume no slip. The colour sensor is higher than on the Home build. Check that your mat reads below 60 and its border at least 60 before driving. Adjust the threshold to suit the surface.

```python
from studio import classroom, ClassroomRobot


@classroom
def lesson(robot: ClassroomRobot):
    running = 0
    for _ in range(25):
        if running == 0:
            if robot.button(2):
                running = 1
            else:
                robot.wait(0.2)
    turns = 0
    while running == 1 and turns < 15:
        turns += 1
        light = robot.reflection(3)
        mm = robot.distance_mm(4)
        if light >= 60:
            robot.drive(degrees=70, speed=-12)
            robot.drive(degrees=364, speed=12, turn=200)
            running = 0
        elif mm < 30:
            running = 0
        elif mm <= 55:
            robot.motor("A", degrees=15, speed=-10)
            robot.wait(0.2)
            robot.motor("A", degrees=15, speed=10)
            running = 0
        elif mm <= 600:
            robot.drive(degrees=35, speed=12)
        else:
            robot.drive(degrees=36, speed=10, turn=200)
        robot.wait(0.05)
```

## Changing ports in the Python API

Keep the wiring in step 101 for the Brick Studio lesson above. In a separate Python program using this repository, you can assign the ports by role. For example, put the fork on D, the left and right wheels on C and A, the colour sensor on 1 and the ultrasonic sensor on 2.

```python
from examples.catalog import DEMOS

ports = dict(flipper_motor="D", left_motor="C", right_motor="A",
             edge_sensor=1, ultrasonic=2)
lesson = DEMOS["flipper-sumo-core"].lesson(**ports)
```

This prepares the lesson with those assignments. It does not start the motors. Give each device its own port and match the assignments to the cables.

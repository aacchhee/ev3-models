# Find an opponent · Flipper Sumo Core

Use the Core version with the fork down. Put it on a dark mat with a broad, bright border on the floor. Keep hands away from the fork. Use A for the fork, B for the left wheel, C for the right wheel, 3 for colour and 4 for ultrasound.

## Try it in Brick Studio

Open Python, replace the example with the lesson below and switch to Blocks. Select Simulate. Set reflected light to 20 and distance to 800 mm. Press the centre button within five seconds. Set the distance to 200 mm, then to 50 mm. The robot should turn, approach, lift and lower. Try again with light at 60. It should reverse and turn away even if something is close.

The program reads both sensors before each short move. It stops after one lift, one retreat, a reading below 30 mm, or 15 moves. Without a button press it times out with the motors still. Use the Home Set 31313 version for remote control.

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

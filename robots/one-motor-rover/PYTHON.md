# One motor, two choices

Under Model files at the bottom of the guide, download [switch.py](switch.py), [line.py](line.py) or [square.py](square.py). In Brick Studio choose **Open code**, select the file and check the ports before Run on robot. Repeat the transfer after changing a setting. Ordinary simulation has no moving floor or gyro. A stationary gyro stops these floor programs.

Connect the large motor to B, the upward-facing gyro to 2 and the front colour sensor to 3. To remap, edit SELECTOR, HEADING and FLOOR in the chosen program. Keep the two sensor ports distinct.

## Check before driving

1. With power off and the motor unplugged, check both selector directions in 83–84. Try the catches on all 40 teeth in 105–106 and 127–128. Reject skips, binding, half engagement or two meshed branches. Do not force the teeth.
2. Power off, B out. Ask an adult to fix two equal strips 8 × 36 × 78 mm on a wide board, centres 56 mm apart. Rest the two low black rails on them between ball and axle. Secure the frame. Both wheels and the ball must hang free. Cut six bright 4 × 8 mm tape strips per tyre. Wrap each over the outer shoulder, equally spaced like the hours 12, 2, 4, 6, 8 and 10. Keep the middle tread bare. Power off. Remove both ends of B. Have an adult turn each wheel forward once by hand. From above keep the display and a mark on each tyre in sight throughout. Reject the run if any start is hidden. A stroke count alone proves nothing.
3. Set stand = True in switch.py. With power off reconnect both ends of B. Film the display and both tyres from above during the stand run. Keep clear. Left moves first, then right. Skip the first pair. For each of the next five pairs, note the last angle before each tyre starts and the first reading after. Stop for a skip or backwards roll. Choose Run on robot, then tap right. Hold centre to stop. The display shows B in degrees at each pause. Film six left–right pairs. For each side take the smallest “before” reading for left_min or right_min. Sort the five “after” readings. Put the middle one in left_slack or right_slack. Use all four values in each program. Keep to 0–110°. Repeat if a gap exceeds 10°.
4. Restore stand = False and transfer again. Use a clear, level floor well away from edges. Press and release right and stay still during the gyro check. After a missed turn the rover tries once more only with at least 40° opposite slack in both settings. Hold centre if a wheel misses again, the rover turns the wrong way or both arms engage. After any stop switch off, unplug, inspect and repeat the checks from the start. Never free a jam under power.

## Projects

- **switch.py** starts with 12 pairs. Film the marks for all 24 strokes. Check about 147 mm forward travel, then repeat with pairs = 3 and 6. On the floor measure how far the idle tyre rolls forward compared with the driven one. Set coast to that percentage, 0–12, in switch.py and square.py. If the free wheel travels 1 cm for every 10 cm of the driven wheel, use 10. Repeat the trial from the same start.
- **line.py** reads reflected light before starting. Restart over black and over white to measure both. Use the nearest whole midpoint for edge, 10–85. Face along the right edge of 20 mm matte black tape on white, sensor centred over that edge. Dark selects the left wheel, light the right. Watch 32 small turns. A sixth request on one side stops the run. Realign and restart after losing the line.
- **square.py** alternates six pairs per side then drives the left wheel through a long turn. Measure straight segments near 117 mm at the axle midpoint and turns near 90° clockwise. Compare the starting and ending marks on two runs. Corner is an input limit, 1000–1510° after take-up. The gyro ends each turn. Above roughly 12% free travel the full 1510° may be too short. Check the floor, rolling ball and gears before retrying.

Keep rate between 155 and 210°/s. The programs check shaft direction and progress, heading, input ceiling and the 125 s run limit. Motor duty is capped at 38%. Stroke counts cannot certify the tyre paths. Compare the video and floor marks with the [calculation](cad/BUILD.md).

For a short model API example with the wheels clear, use the two setup strokes below.

```python
from models import robot_for
from robot import brick_lesson

Rover = robot_for("one-motor-rover", selector="B", heading=2, floor=3)

@brick_lesson(robot=Rover)
def sample(r):
    r.try_selector()
```

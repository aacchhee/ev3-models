# One motor, two choices

Under Model files at the bottom of the guide, download [switch.py](switch.py), [line.py](line.py) or [square.py](square.py). In Brick Studio choose **Open code**, select the file and check the ports before Run on robot. Repeat the transfer after changing a setting. Ordinary simulation has no moving floor or gyro. A stationary gyro stops these floor programs.

Connect the large motor to B, the upward-facing gyro to 2 and the front colour sensor to 3. To remap, edit SELECTOR, HEADING and FLOOR in the chosen program. Keep the two sensor ports distinct.

## Check before driving

1. With power off and the motor unplugged, check both selector directions in 83–84. Try the catches on all 40 teeth in 105–106 and 127–128. Reject skips, binding, half engagement or two meshed branches. Do not force the teeth.
2. Mark both tyre sidewalls. With a paper angle scale at the motor hub, turn it by hand from the opposite engagement to first tyre movement. Use the median of five reversals per side for left_slack and right_slack, each 0–110°. The first stroke also gets an allowance.
3. With an adult, support the frame upright on a steady stand with both wheels free. Keep hands, sleeves and hair away. Reconnect while off. For **switch.py only**, set stand = True, transfer it, then press and release right. After one still second, two short input strokes should drive the left tyre forward, then the right. **Hold centre to stop**. The stand test only checks the mechanism.
4. Restore stand = False and transfer again. Use a clear, level floor well away from edges. Press and release right and stay still during the gyro check. The rover relieves a failed pickup once on the floor. Hold centre if a wheel misses again, the rover turns the wrong way or both arms engage. After any stop switch off, unplug, inspect and repeat the checks from the start. Never free a jam under power.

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

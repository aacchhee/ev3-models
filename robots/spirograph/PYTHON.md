# Three shafts, one drawing

Download [clover.py](clover.py), [rosette.py](rosette.py), [orbit.py](orbit.py), [numbers.py](numbers.py) or [surprise.py](surprise.py) from Model files at the bottom of the guide. In Brick Studio choose **Open code**, select one file and use the standalone EV3 program. The model card has a short empty-table test. Keep the pen out for that test.

Look from the large motor cables towards the paper. The higher left crank is A, the lower right crank D and the medium paper drive C. Edit LEFT, RIGHT and TABLE if you change ports. Keep one motor per port. A repeated letter displays “Stopped” before any motor gets power. The compiler requires one motor letter from A to D per role.

1. Follow steps 62–63 and 80–84 with both crank pins one pitch forward from the crosses, parallel to the rails. Keep the pen out.
2. Run one file. The screen shows the reduced numbers, in left, right, table order, and 420 line segments. Wait for “Ready? RIGHT”. Set the pen in the square without pushing down. Keep clear and press and release right. Hold centre during drawing to abort.
3. Lift the pen when the motors stop. After a successful surprise.py run copy Left, Right and Table before pressing Centre. Use those counts in numbers.py after resetting both rear holes to their case marks. If the display says “Stopped”, unplug, check that the shafts and pen are free and reset the starting pose before another run. Before removing the old paper, switch off and unplug. Check all four pencil lines and the tooth dot. Reject any shift. Fit fresh centred paper and reset both pins parallel to the rails. Replace the loose tape and repeat the free-turn check. Reject gaps, slipping paper or a closure error wider than one nib. A thick spot at the start or end can mean the pen sat too long.

| File | Left | Right | Table |
|---|---:|---:|---:|
| clover.py | 3 | 3 | 1 |
| rosette.py | 4 | 4 | 7 |
| orbit.py | 2 | 5 | 3 |
| numbers.py | 1 | 2 | 3 |
| surprise.py | random | random | random |

In numbers.py set left, right and table to whole turns from 1 through 7. The program divides by the greatest common divisor. For 2, 4, 6 the first simultaneous return is 1, 2, 3. A self-intersection before then need not finish the pattern. Reproduce a surprise by entering its displayed numbers. Compare the screen with the paper, allowing for a rotation of the loose disc. For a dry run, leave the pen out. Check both pins come home and note the angle of a small pencil mark on the paper rim before and after.

The fastest shaft targets 90° per second. Keep rate within 70–105. Every 20 ms plus processing time the shared phase is limited by the slowest encoder. A target cannot run more than 10° ahead of its shaft. A delay greater than 30° measured at the fastest shaft stops all three. The program limits power to 35%, checks for reverse travel beyond 3°, overshoot beyond 4°, progress under 2° in half a second on an unfinished shaft, and a 48 s drawing timeout. The pre-brake acceptance window is −1° to +4° for each motor. It must stay in that window during ten further brake checks, about 0.2 s. Brake travel, pen drag, actual speed and ink closure need real measurements.

The short demonstration can also be compiled from the model API.

```python
from models import robot_for
from robot import brick_lesson

Plotter = robot_for("spirograph", left_crank="A", right_crank="D", table="C")

@brick_lesson(robot=Plotter)
def empty_table(r):
    r.try_table()
```


After a port change keep LEFT, RIGHT and TABLE consistent across all five files. Before first ink and after reassignment, run numbers.py without a pen. Set left, right and table to 1, 2 and 3. With the paper ahead, look down from above. The high left pin should go once clockwise, the lower right twice counterclockwise and the paper three times clockwise. Stop for lifting supports or reversed roles. Switch off and unplug before correcting any lead or resetting the pins.

Each shaft has its own highest reading. A retreat over 3° stops all three. Check overrun means a shaft passed its intended angle by more than 4° during the 200 ms brake check. Remove the pen and check the closure and registration before the next attempt.

At step 81 use the measured pen fit from the parts list. The 16 mm ring checks free movement and ink contact. To check the load from both arms, run clover.py on spare paper and repeat on fresh paper after lifting and resetting. Try orbit.py after a further reset. Each line must be continuous and close within its own width, at most 1 mm. Check against a ruler. Reject any movement of the pen sleeve or paper marks.

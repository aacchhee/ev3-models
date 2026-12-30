# Robotsquare · 12 Home bonus builds

[Robotsquare's collection](https://robotsquare.com/2013/08/01/lego-mindstorms-ev3-bonus-models/)
groups these LEGO 31313 designs by their creators. Some LEGO filenames
differ from the names on that page. The links below go to the individual
[LEGO building guides](https://www.lego.com/en-us/service/building-instructions/31313).
The [classes](robotsquare.py) and [Python exercises](examples/robotsquare.py)
use the same compiler and simulated inputs as the rest of the catalog.

```powershell
python -m examples robotsquare
python -m examples rac3r --keys 3 --steps
python -m examples bobb3e --keys 9 --steps
python -m examples ev3meg --csv simulated-edge.csv
python -m examples sh3ll-game --csv empty-bars.csv
```

**Offline only.** These commands compile and replay in memory. Every
mechanism still needs a physical check of the port order, polarity, range
and starting position. The table describes our lesson wiring. A is medium
and B and C are large unless specified. For a pair the left motor comes
first. An asterisk in the listing marks optional devices. The examples
use bounded relative motion with no homing or automatic limit detection.
Treat the forklifts, arms, paddles and carriage as empty, manually
centered mechanisms. Motor release does not hold a suspended load.

## Vehicles and moving robots

| Guide and designer | Profile and wiring | Offline exercise |
|---|---|---|
| [RAC3R / RAC3 TRUCK](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_RAC3%20TRUCK.pdf) · Laurens Valk | `rac3r` · A steering, B+C rear, 4 IR | From straight, hold 1 for left or 3 for right. A turns 25° and the inner rear wheel slows. Release to brake and recenter. Use 5 and 8 for straight travel. [Brick Studio program](robots/rac3r/remote.py). |
| [ROBODOZ3R](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_ROBODOZ3R.pdf) · Mark Crosbie, Philippe “Philo” Hurbain | `robodoz3r` · C+B tracks, A blade, 1 touch, 4 IR | Set both red cranks upright. Key 9 requests a 15° blade excursion and return. By calculation 25° puts the blade on the floor. The program doesn’t use the touch sensor. Key 5 drives forward, blade first, and key 8 backward. By calculation forward power is negative. |
| [BOBB3E](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_BOBB3E.pdf) · Kenneth R. Madsen | `bobb3e` · B+C tracks, A fork, 4 IR | Same lesson as the dozer with a 40° fork check. No lifting test. The forks and the infrared sensor are the front. Seen from the screen, B is the left motor and C the right one, as in the building guide. A real build showed that forward power is negative. |
| [DINOR3X](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_DINOREX.pdf) · Lasse Lauesen | `dinor3x` · B+C legs, A jaw, 1 touch, 4 IR | The remote controls walking and turning at speed 20. Press the beacon button to open the jaw and press it again to close it. Key 4 checks the leg switch. Start with the jaw closed and the two outer cranks pointing in opposite directions, so the left and right legs take turns. By calculation forward power is negative, and negative power on A opens the jaw. [Program for Brick Studio](robots/dinor3x/PYTHON.md). |
| [EV3D4](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EV3D4.pdf) · Vassilis Chryssanthakopoulos | `ev3d4` · C+B wheels, 4 IR, optional A head, 1 touch, 3 color | Drive from ten simulated channel-one codes. Beacon changes the LED. Head travel is a separate class command. |
| [EV3MEG](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EV3MEG.pdf) · Martyn Boogaarts | `ev3meg` · C+B wheels, 3 color, 4 IR | Follow a light boundary at target 45. Stop at proximity 25 or lower. The log includes the proposed turn even on the last, inhibited sample. |
| [KRAZ3](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_KRAZ3.pdf) · Marc-André Bazergui | `kraz3` · C+B tracks, A wag, 1 touch, 3 color, 4 IR | Red or touch inhibits key 5 travel and key 9 wag. Key 5 drives forward, toward the display side and the infrared sensor. By calculation forward power is negative. |

On `robodoz3r`, `bobb3e`, `ev3d4`, `ev3meg` and `kraz3` a positive speed drives the end with the infrared sensor
first in `go()`, `move()`, `drive_straight()` and the `drive_until` commands, and in `remote_step()` where the robot
has it. `dinor3x` does the same in `go()`. Plain `drive()` and `motors()` keep the motors' own direction, so forward
is negative there.

In Brick Studio, choose the front ↑− in the wheels block, or write `robot.wheels("C", "B", "turned")` with the
left motor first. BOBB3E and DINOR3X have motor B on their left, so write `robot.wheels("B", "C", "turned")`
there. Positive speed in Movement then drives the same end first. `"front": "minus"` in `profile.json` marks
these robots.

The colour sensor of KRAZ3 is behind the tracks. `follow_line()` therefore drives display
last, and `drive_until_color()` and `drive_until_dark()` stop when the back of the robot is
over the line. The touch sensor of ROBODOZ3R is at the back as well. Nothing in front can
press it, so press it by hand to end `drive_until_touch()`.

For `rac3r`, approach straight from the left before starting. The example waits for a neutral
reading and up to 2.3 seconds for a press. It checks the key before each of at most 23
intervals of 0.16 seconds. One replay code supplies that held key. For repeated
commands and trim, use `remote.py`. The truck uses B on the left and C on the right.
Negative shaft speeds go forward. Set B, C with ↑− for your own Movement blocks.

For `rac3r`, `robodoz3r`, `bobb3e` and `kraz3`, use one remote code with
`--keys`. Code 0 is idle. The [existing dinosaur and droid lessons](examples/robots.py)
remain available as `dinosaur` and `droid`. The dinosaur uses a fixed
sequence. Try `python -m examples ev3d4 --keys 5 9 9 0` to change the droid replay.

## Mechanisms and games

| Guide and designer | Profile and wiring | Offline exercise |
|---|---|---|
| [MR. B3AM](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_MR%20B3AM.pdf) · Kenneth R. Madsen | `mr-b3am` · A feed, 3 reflection | While Enter is held, feed a beam by about one hole per step (106° on A) until reflection drops below 40, at most 17 steps. Start with the front of the beam at the sensor. The count is then close to its number of holes. Measure the limit 40 on your model first. No calibrated sorting. |
| [PLOTT3R / BANNER PRINT3R](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_BANNER%20PRINT3R.pdf) · Ralph Hempel | `plott3r` · A carriage, B pen lift, C paper | Enter tests the three axes individually with the pen removed. The 25° on B only shows that the motor turns. `pen(180)` lifts the pen when the grey rod starts at its lowest, `pen(-180)` lowers it. A full lettering program would require calibration. |
| [WACK3M](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_WACK3M.pdf) · Martyn Boogaarts | `wack3m` · paddles C, A, B, 1 touch, 4 IR | Check clearance and an initially released switch. Start with every crank at its stop. Enter lifts the center paddle with 90° on A. The next simulated touch scores a hit. No continuous hit timing. [Program for Brick Studio](robots/wack3m/PYTHON.md). |
| [SH3LL Game / EV3 GAME](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EV3%20GAME.pdf) · Ricardo Oliveira | `sh3ll-game` · B and C swaps, A lift | Enter indexes the empty bars B then C. Each goes forward 237° and backs up 57°. The CSV predicts 1 → 2 → 3. For cups, a guess and a witnessed A lift, follow the [supervised game](robots/sh3ll-game/PYTHON.md). |
| [EL3CTRIC GUITAR](https://www.lego.com/cdn/product-assets/product.bi.additional.extra.pdf/31313_X_EL3CTRIC%20GUITAR.pdf) · Daniele Benedettelli | `el3ctric-guitar` · 1 touch, 4 IR, optional D medium | The [silent fret display](examples/interface.py) logs position, touch and a zone from 0 to 11. No audio or powered movement. The original `guitar` name works too. |

## Try the same program on two different classes

The fork and blade share the same student function. Each class supplies
its own `try_tool()` command. Both calls below produce local previews.

```python
from examples.robotsquare import bobb3e, robodoz3r

for make_lesson in (bobb3e, robodoz3r):
    print(*make_lesson().steps(), sep="\n")
```

# Wytch3 · sources and rebuilding

Original design by Ahmad Sahar, Tomafuwi Productions. [Original building guide](https://ev3lessons.com/RobotDesigns/instructions/wytch3.pdf) © 2020 EV3Lessons.com. Chassis: TRACK3R by LEGO, [digital model](https://library.ldraw.org/omr/sets/1018) by Philippe Hurbain under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Redrawn by Brick Studio, with parts from LDraw.org under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Individual LDraw authors and terms](../../../../../ldraw/AUTHORS.md). The original and this adaptation retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Build from the [numbered drawings](BUILD.md). The [author's 97 pages](../../../../../studio/guides/lessons/ev3lessons/wytch3/) remain as a separate reference. The author starts from a finished TRACK3R chassis. Steps 1–55 build that chassis from loose pieces and follow pages 8–40 of [LEGO's TRACK3R booklet](https://www.lego.com/cdn/product-assets/product.bi.core.pdf/6124045.pdf). LEGO's pictures are not copied. Steps 158–165 are our own and show how to change the batteries.

| Author's pages | Changes in the numbered adaptation |
| --- | --- |
| Chassis | The EV3 stands one stud higher, on two 5L beams (32316) and four long pins (6558), so that the rechargeable battery fits. The medium motor moves up with it. Its bent beams share one hole less and hold on two red pins (32054) on each side, in place of one red pin and a 3L axle with a bush. |
| 2–3 | The author shows the finished chassis without LEGO's four white side panels and their pins. Steps 1–55 leave them out too. |
| 4–10 | Same blades, bearing and motor mount. The six blades go into the pulley two at a time. |
| 11–20 | Same broom handle, one beam at a time. |
| 21–34 | Same back and legs. |
| 35–39 | Same 9L steering links. The lower ball pin sits two holes lower on the EV3, in the lowest hole of the front column. The upper one sits two holes further along the long arm of the leg. In the author's holes the two balls would be 4.8 cm apart, while the link needs 6.4 cm, so it would bend the broom upwards. Here they are 6.45 cm apart. The lower pins go in at step 12, before the EV3 sits between the motors, because the cable sockets of the motors leave no way in afterwards. The links snap on at steps 98 and 99. |
| 40–53 | Same thighs, chest beams and arms. The author hangs each curved chest panel on a lower chest pin and on the black pin of the arm. Both pins together press its plate 2 to 4 mm into the beams of the back. Here the panel hangs on the black pin of the arm alone and turns until its plate lies in front of those beams, 7 mm from the author's place. The lower chest pin then ends in the 5L beam, so it is a black pin instead of a long blue one. The panels go on at steps 108 and 113. |
| 54–61 | Same handle panels and cloak. The tips of the two long panels on each side of the cloak rest on each other, as in the author's pictures. In the drawing the upper tip dips up to 0.8 mm into the lower panel. We keep the author's place: the thin tip is 4.7 cm from its nearest pin and can give way that much. The panel that lies underneath goes on first. The cloak turns on its front pin and its rear end rests on the back. |
| 62–81 | Same head. Its red blocks turn on one pin in the back and the head on one pin in the blocks. It is tilted 11° back, so that the hat clears the back. The author's photos show about 9°. |
| 82–94 | Same hat. |
| 95–97 | The finished robot. The cables are routed anew, see below. |

The author's photos are small. Hole positions were read from the [author's slide show](https://www.youtube.com/watch?v=feP-9Xp7YA4), which shows the same pictures in more detail.

## Wiring and motion

The witch looks towards the infrared sensor. The broom blades and the medium motor are behind her. Seen from her seat, C drives the left track and B the right one. A turns the blades and input 4 is the infrared sensor. Use 25 cm cables on B and C and 35 cm cables on A and 4. LEGO's TRACK3R uses 25 cm on A with a shorter route. Input 4 needs 35 cm because the EV3 sits higher here and the plug has to stay clear of the medium motor.

By calculation, positive power on B and C drives the chassis with the medium motor first, as on LEGO's TRACK3R. That is backwards for the witch. The [profile](../../../../../robots/wytch3/profile.json) and `robot_for("wytch3")` take care of it: `ride`, `twirl`, `move` and `beacon` count forwards as the way she looks. `drive` and `motor` keep the raw motor directions.

```python
from models import robot_for
from robot import brick_lesson

@brick_lesson(robot=robot_for("wytch3"))
def patrol(witch):
    witch.ride()
    witch.sweep()
    witch.twirl()
```

Colours in the cable drawings tell the routes apart and the badges name the EV3 ports. The cables of the set are black. They are drawn flat, 6.4 × 2.4 mm (16 × 6 LDU). This is the cable exit of the LDraw plug, not a measurement of a real cable. Each run in [flat_cable.py](../../../../flat_cable.py) shares the twist it needs evenly along its length. The close-ups at 36, 37, 49 and 55 show each plug before and after seating. To unplug, press the latch and pull the plug.

| Cable | Length with plugs | Smallest gap to the model | Lowest point above the floor |
| --- | ---: | ---: | ---: |
| B, 25 cm | 24.8 cm | 2.8 mm | 8.0 mm |
| C, 25 cm | 24.8 cm | 1.4 mm | 5.2 mm |
| A, 35 cm | 34.8 cm | 1.4 mm | 8.4 mm |
| 4, 35 cm | 34.7 cm | 1.8 mm | 5.2 mm |

Real cables bend and sag differently. The checks sample the cable runs, the way in for each plug and the room to press each latch, and move every later part past the cables. Check the latches, the slack and the floor by hand, above all under the sensor.

The blades turn 0.4 mm beside the short beams of their bearing and the red band clears its beam by 1.4 mm. Turn the pulley by hand before the first run. The two steering links hold the broom up. If one end jumps off its ball, press it on again until it clicks.

## Parts

[Inventory by design and colour](stock.csv). The model has 442 solid placements and four cables. All fit one 31313, except that it uses 12 yellow half bushes (32123) and the set has 11. At step 138 a red bush (6590) takes the place of the half bush on one eye. It touches the red block and holds on the last 4 mm of the axle, the same length as a half bush, and clears the hat by calculation. This has not been built. The model uses four of the nine red bushes. Substituting a different colour of the same mould is fine.

The rechargeable battery (95656) and six AA batteries both fit. 31313 comes without the rechargeable one, so the EV3 is drawn with the cover for AA batteries. The rechargeable battery is 7 mm deeper and stays 0.8 mm above the frame. Its charging plug reaches the socket below inputs 1 to 4 on the finished robot. For AA batteries the EV3 has to come off, as steps 158–165 show. The way out of each part was checked on the model. No battery has been tried in a real robot.

## Recipe

The verified LDraw library is release 2026-11. The [preserved archive](../../../../../ldraw/used-parts.zip) holds the part files and [belt4544143.dat](belt4544143.dat) the red band around the two pulleys. The saved PNGs are [here](../../../../../studio/guides/lessons/cad-tracked/) with filenames beginning `wytch3-`.

The LDraw file contains the placements. Edit [plan.json](plan.json) for the steps, translations, cable paths and views. The [plan standard](../../../../../STEP-PLANS.md) explains how to split or reorder steps. The last chapter is the list `batteries` in the plan, read by [battery_steps.py](../../../../battery_steps.py). Run from the repository root using the [drawing dependencies](../../../../README.md#regenerating-pictures).

```sh
model=cad/classroom/geometry/models/wytch3
python tools/prepare_drawings.py
python ldraw/check.py "$model"
python tools/hole-marks/check_shapes.py
python cad/step_plan.py "$model" --step blades-first --output build/wytch3-blades.ldr
python "$model/generate.py" --only blades-first,95-98 --output build/wytch3-preview
python "$model/generate.py" --images
python "$model/generate.py" --check --bundle build/wytch3
python "$model/check_fit.py"
python tools/routine-check/routine.py build/wytch3/models/wytch3/model.ldr --library build/wytch3/library.zip --sets 31313
python -m studio.guides.catalogue
python tools/inventory.py --check
python -m unittest tests.test_wytch3 tests.test_ev3lessons
```

The routine check lists three points. One is the twelfth half bush, see [Parts](#parts). The other two are the rear rims of the tracks at steps 21 and 32, which it takes for blocked by the 3L beam next to them. It works with cubes of 0.8 mm. Measured on the part surfaces, each rim slides out over the beam with 0.8 mm of air all round, so both are false alarms.

Motion and clearance checks use nominal geometry. No physical build is recorded.

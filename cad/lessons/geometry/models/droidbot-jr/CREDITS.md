# DroidBot Jr · sources and rebuilding

Original design by Sanjay Seshan and Arvind Seshan, building instructions by Anderson Harayashiki Moreira, © 2020 EV3Lessons.com. [Building guide](https://ev3lessons.com/RobotDesigns/instructions/DroidJR.pdf) and [digital model](https://ev3lessons.com/RobotDesigns/instructions/DroidJR.lxf). Redrawn by Brick Studio, with parts from LDraw.org under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Individual LDraw authors and terms](../../../../../ldraw/AUTHORS.md). The original and this adaptation retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Build from the [numbered drawings](BUILD.md). The [authors' 63 pages](../../../../../studio/guides/lessons/ev3lessons/droidbot-jr/) remain as a separate reference. Their guide leaves out the infrared sensor and all cables. The sensor and its supports come from the digital model. The cable runs are ours.

| Authors' pages | Steps | Changes in the numbered adaptation |
| --- | --- | --- |
| 4–14 | 1–14 | Same motor frame, built upside down. |
| 29–35 | 15–20 | Same colour sensor. It goes in here, while the frame still lies upside down. |
| 37–42 | 21–25 | Same rear rims. The authors push the right axle in last, with its bush, half bush and rim held in the narrow gap. Here the two rims go onto the red tube first. The bush and half bush are held in each gap and the axle goes through from outside. |
| 15–18, 44 | 26–30, 65–66 | Same four small wheels, second frame and pins. The red stop pins go in when the EV3 is on, as on page 55. |
| 20–28, 43 | 31–39 | Same medium motor, touch sensor and side beams. The black pin of page 43 goes into each side beam together with the beam, in steps 36 and 39. |
| none | 40–44, 52, 70–75 | Six cables. The motor and sensor ends are plugged in before the EV3 covers them. |
| none | 45–53 | Infrared sensor with its supports and the black pin in the back of each large motor, after the digital model. |
| 45–54 | 54–64 | Same EV3 with its frame. Page 53 shows a 13L beam as the lower upright on each side. The digital model uses 11L beams with a black pin above, and so do we, because the Home Set has only four 13L beams. |
| 57–62 | 67–69, 76–79 | Same bent beams and drive wheels. |

The authors' pages show some parts in other colours. The drawings and captions use the colours that the Home Set 31313 has in [LEGO's parts list](https://brickset.com/inventories/31313-1/rebrickable).

## Wiring and motion

Forwards is where the medium motor and the drive wheels are. B drives the left wheel and C the right one. A is the medium motor, input 1 the touch sensor, 3 the colour sensor and 4 the infrared sensor. The infrared sensor looks backwards, so the [Python lesson](../../../../../examples/ev3lessons.py) drives in reverse towards what it sees. Use 35 cm cables on 3 and 4 and 25 cm cables on the others.

By calculation, positive power on B and C drives the robot forwards. The rear rims roll on the floor and turn together on one axle, so the back slides a little in curves.

Colours in the cable drawings tell the routes apart and the badges name the EV3 ports. The cables of the set are black. They are drawn flat, 6.4 × 2.4 mm (16 × 6 LDU). This is the cable exit of the LDraw plug, not a measurement of a real cable. Each run in [flat_cable.py](../../../../flat_cable.py) shares the twist it needs evenly along its length. While one end is still loose, the drawings show the cable held aside. To unplug, press the latch and pull the plug.

| Cable | Length with plugs | Smallest gap to the model | Lowest point above the floor |
| --- | ---: | ---: | ---: |
| A, 25 cm | 24.9 cm | 0.7 mm | 59 mm |
| 1, 25 cm | 24.8 cm | 2.8 mm | 61 mm |
| 3, 35 cm | 34.8 cm | 0.7 mm | 30 mm |
| 4, 35 cm | 34.8 cm | 0.9 mm | 51 mm |
| B, 25 cm | 24.8 cm | 2.8 mm | 42 mm |
| C, 25 cm | 24.8 cm | 2.8 mm | 42 mm |

Real cables bend and sag differently. The checks sample the cable runs, the way in for each plug and the room to press each latch, and move every later part past the cables. Cables B and C loop out behind the robot, one on each side of the infrared sensor, and cross above it. Check by hand that no cable hangs in front of the sensor or touches a wheel.

The checks turn the drive wheels, the rear rims and the four small wheels.

## Parts

[Inventory by design and colour](stock.csv). The model has 148 solid placements and six cables. All fit one 31313. The four 13L beams of the set (41239) are the four long beams at the bottom.

The rechargeable battery (95656) and six AA batteries both fit. The rechargeable one is 7 mm deeper than the lid, and cables 3 and 4 run below it with at least 1.6 mm to spare. 31313 comes without the rechargeable one, so the EV3 is drawn with the cover for AA batteries. The charging plug of the rechargeable battery reaches its socket on the finished robot. For AA batteries the EV3 has to come off, as steps 80–86 show. The way out of each part was checked on the model. No battery has been tried in a real robot.

## Recipe

The verified LDraw library is release 2026-11. The [preserved archive](../../../../../ldraw/used-parts.zip) holds the part files. The saved PNGs are [here](../../../../../studio/guides/lessons/cad-tracked/) with filenames beginning `droidbot-jr-`.

The LDraw file contains the placements. Edit [plan.json](plan.json) for the steps, translations, cable paths and views. The [plan standard](../../../../../STEP-PLANS.md) explains how to split or reorder steps. The last chapter is the list `batteries` in the plan, read by [battery_steps.py](../../../../battery_steps.py). Run from the repository root using the [drawing dependencies](../../../../README.md#regenerating-pictures).

```sh
model=cad/lessons/geometry/models/droidbot-jr
python tools/prepare_drawings.py
python ldraw/check.py "$model"
python tools/hole-marks/check_shapes.py
python cad/step_plan.py "$model" --step colour-join --output build/droidbot-jr-colour.ldr
python "$model/generate.py" --only frame,70-75 --output build/droidbot-jr-preview
python "$model/generate.py" --images
python "$model/generate.py" --check --bundle build/droidbot-jr
python "$model/check_fit.py"
python tools/routine-check/routine.py build/droidbot-jr/models/droidbot-jr/model.ldr --library build/droidbot-jr/library.zip --sets 31313
python -m studio.guides.catalogue
python tools/inventory.py --check
python -m unittest tests.test_droidbot_jr tests.test_ev3lessons
```

Motion and clearance checks use nominal geometry. No physical build is recorded.

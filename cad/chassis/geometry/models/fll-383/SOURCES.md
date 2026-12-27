# Open Axle

[Model inspired by Fllcasts](https://www.fllcasts.com/materials/383-dwell-lego-mindstorms-ev3-car-with-a-medium-motor)

One medium motor drives the rear wheels through an open differential. A second medium motor steers the whole front axle. The two sets contain one medium motor, so one extra is needed. The frame, build order, pictures and text are our own. All checks here are made on the CAD model. No model has been built with bricks yet. LDraw units (LDU) are 0.4 mm, 20 to a hole.

## Drive

- The 20-tooth input gear turns the 28-tooth ring of the differential case. The case makes 5/7 of a turn for each motor turn.
- Each rear 9L axle starts in its side gear and runs through the frame, the 13L beam and a red 3L beam. The bush at x = ±80 sits between the two beams, so the axle cannot leave its side gear. Four long pins hold the red beams.
- The outer bush at x = ±180 touches the wheel hub. The wheel cannot slide off.
- At step 5 the CAD teeth of 32269 and 62821 overlap by about 0.875 LDU (0.35 mm) at the 9 degree start angle. Gear faces in the library are simplified. Step 6 asks for one full turn by hand.

## Steering

- The 6L axle passes the crossbar with one hole length above it for the motor. The bush under the bar and the lower blocks stop the axle upwards.
- The range is 10 degrees to each side. `fit.py` finds at least 4.15 LDU between the front tyres and the frame. The program must keep this limit, because the frame has no hard stop.
- The socket of the drive motor has 16 mm of free space in front of the steering arms. Step 41 asks for a hand check with the cable.
- By calculation, positive speed on port B drives forward and positive speed on port A steers to the left. The motor directions come from the CAD model.

## Battery and balance

The rechargeable pack and the plain cover both fit between the rails. The EV3 lifts off its four pins. Both crossbars can tilt on their grey blocks while the EV3 is off. The EV3 locks them. Steps 37 and 38 ask for a hand under the blocks and bars.

Weights used: EV3 270 g, large motor 82 g, medium motor 36 g. The calculated mass is about 494 g without cables. The centre of mass is 61 mm above the floor, with 40 % of the weight on the front wheels. The calculated side tipping angle is about 44 degrees.

Two 25 cm cables and the battery are not in the parts list.

## Rebuild

Use the ZIP pinned by [prepare.py](../../../prepare.py) in a scratch folder as ldraw-library.zip. From this directory run the following.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-383
python -B fit.py
quarto render guide.qmd --to html
```

[Steps](BUILD.md) · [Parts](parts.md) · [Kit comparison](kit.md) · [LDraw authors and licences](credits.json)

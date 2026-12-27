# Curve Gauge

Our own design, checked in CAD, not built yet. The idea of a hand-held wheel that measures a line comes from [FLLCasts material 757](https://www.fllcasts.com/materials/757-rollbar-a-lego-mindstorms-ev3-distance-measuring-robot). Our frame, grip and pointer are different. The large motor only counts turns. The touch sensor can start a reading.

## Fit checks

1. **Wheel, steps 16 and 17.** The 7L axle turns the red hub directly. A net angle θ in degrees gives the length π × D × θ / 360. A 56 mm tyre gives 175.93 mm for one turn. Port View on the EV3 shows θ: 1 degree is about 0.49 mm and 1 m about 2046 degrees. Roll the wheel along a ruler and correct D in the program. Rolling forwards counts up, rolling back counts down.
2. **Pointer, steps 12 to 15.** The arm with the pointer is built on the table and goes on from the wheel side. A 7L axle hangs in the middle plane of the tyre, 40 mm in front of the point where the tyre touches the paper. Its tip ends 8 mm above the paper. A half bush moves the wheel out by 4 mm, so that tyre and pointer share the plane x = −80. The tyre stays 6 mm away from the grey 11L beam. The tyre must follow the line, the pointer only helps to aim.
3. **Frame, steps 1 to 9.** Both sides are built on the table with their white beams and then go onto the motor fork from left and right. The round ends of the blocks point to the rear. Turned round, the white beams sit 16 mm further forward and the rechargeable battery hits the grey 13L beams. Two blocks on each grey 13L beam carry the white 15L beams. Yellow half bushes lock their axles. The room between the white beams takes the rechargeable battery.
4. **EV3, step 18.** The plain cover and the rechargeable battery both fit. Put the battery in first. For a new battery unplug both cables and lift the EV3 off its four pins; frames and grip can stay on.
5. **Grip, steps 21 to 23.** Two frames and two 11L beams form the grip. All EV3 buttons stay free. The pins hold the weight by friction only, so lift the tool 2 cm above the table first.
6. **Leads.** The motor uses port A and a 25 cm lead. The touch sensor uses port 1 and a 35 cm lead that leaves the sensor from below. Its spare length lies between motor and EV3 on top of the two grey beams.

Grip load, tyre compression and slip are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-757
python -B fit.py
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

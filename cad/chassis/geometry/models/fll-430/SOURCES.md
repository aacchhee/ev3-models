# Open Bed

Our own design, checked in CAD, not built yet. The idea of a truck with a cab and an open bed comes from [FLLCasts material 430](https://www.fllcasts.com/materials/430-mack-truck-built-from-lego-mindstorms-ev3). Our frame, drive and steering are different. A large motor drives the right rear wheel. By calculation, positive speed on port B drives the truck backwards. A medium motor turns the front wheels on one central pivot. The wheelbase is 200 mm.

## Fit checks

1. **Rear axles, steps 4 to 6.** The 10L drive axle reaches the middle of the red hub and stops with a half bush against the inner rail. The 8L axle on the other side ends 16 mm before the drive axle and has the same stop. It must turn freely while the motor stands still.
2. **Wheels, steps 6, 26, 27 and 35.** The grey bushes set the depth. All four wheel centres stand 64 mm from the centre line. A grey bush in the deep side holds each rear wheel, a half bush each front wheel.
3. **Bed, steps 7 to 11.** Each side has one 7L post behind the wheel and one upright 5×7 frame in front of it. The frame has two pins at the top and two at the bottom, so the bed cannot fold forward or back.
4. **Steering, steps 20 to 28.** The cross hole of the black lever carries the motor torque. A black pin ties the lever to the rear bar. A T beam with three pins ties the rear bar to the front bar, so the wheels cannot turn against the motor. The [check](fit.py) turns the front axle to 15° on each side in quarter-degree steps. The mesh check finds contact between the blocks and the rails from 27.5°. There are no stops, so the program must keep the limit. The wheel axle stands 8 mm in front of the pivot. By a rough estimate the side force on the front wheels turns the pivot with about 2 N cm, which the medium motor holds easily while port A brakes or holds. The notes ask for that.
5. **Leads.** The drive lead goes into the motor in step 32, before the EV3 is mounted, because the socket is hard to reach later. It runs from the front socket up and back over the motor and goes into port B in step 36. The steering lead runs along the right edge of the EV3 into port A in step 37. Two 25 cm leads are long enough.
6. **EV3, steps 30 to 34.** The plain cover and the rechargeable battery both fit. The EV3 sits 16.4 mm above the large motor and 12.8 mm behind the steering motor. Put the battery in first, because two posts on one side must come off to reach it, see step 39.

Pin friction, axle play, steering force and load are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy, Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-430
python -B fit.py SCRATCH/ldraw-library.zip
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

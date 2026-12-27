# Snow Scout

Our own design, checked in CAD, not built yet. The idea of a snow animal on two large motors comes from [FLLCasts material 431](https://www.fllcasts.com/materials/431-polar-bear-lego-mindstorms-ev3-robot-that-looks-like-a-polar-bear). Our robot rolls on four wheels. Frame, axles and sensor mount are our own.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Axles.** Every wheel sits on a 9L axle. A half bush at each end holds it. A grey bush between white beam and wheel keeps the tyre off the beam. The rear axles turn freely in the round holes of motor, red beam and white beam.
2. **Wheels.** The wheelbase is 180 units, the tyres are 140 high. The tyres pass the white beams with 5 units of room and each other with 40. The mesh check turns all four through 360°.
3. **Balance.** The centre of mass lies 44 to 53 units behind the front axle, depending on the mass estimates. The calculated margin is 0.26 to 0.37 g to the front and about 0.8 g to the rear. A hard stop from full speed can lift the rear wheels, so the guide asks for speed 50 or slower.
4. **Direction.** Positive speed on B and C drives forward, 176 mm for each turn (calculated from the tyre size).
5. **Batteries.** The rechargeable battery leaves 11 units to the motors. The left side comes off after two half bushes, then the battery cover is free.

Grip, sliding in turns and driving on snow are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-431
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-431
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 431
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

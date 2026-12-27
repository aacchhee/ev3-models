# Six-foot Crawler

Our own design, checked in CAD, not built yet. The idea of a six-foot walker with geared sides comes from [FLLCasts material 372](https://www.fllcasts.com/materials/372-anty-lego-mindstorms-robot-that-behaves-like-an-ant). Frame, gear train, feet and sensor mount are our own.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Drive.** A 40-tooth gear on each motor axle turns two 24-tooth gears, 80 units away. The outer gears stand 7.5° turned so that the teeth mesh. Their crank pins carry one 13L beam, which moves on a circle of 14.1 units and stays level.
2. **Full turn.** The mesh check moves both sides through 360° in steps of 5°. No foot, link or gear touches another part.
3. **Feet.** With the sides half a turn apart, one side stands on its two white feet and the other on its grey sole. All six touch only for a moment, when they change over. The centre of mass stays inside with a calculated margin of 0.38 g. For any other phase between the sides the margin is at least 0.29 g. Masses are estimates.
4. **Direction.** The gears reverse the turn. Negative speed on B and C walks forward, about 15 mm for each motor turn (calculated). Only one side pushes at a time, so the robot swings about 5° left and right while it walks.
5. **Batteries.** The rechargeable battery leaves 20 units to the motors. The left side comes off after two half bushes, then the battery cover is free.
6. **Leads.** The shortest paths are 12 cm for the sensor and 11 cm for the motors.

Friction, gear play and walking on a real floor are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-372
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-372
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 372
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

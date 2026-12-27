# Desert Walker

Our own design, checked in CAD, not built yet. The idea of a four-legged walker with a neck comes from [FLLCasts material 416](https://www.fllcasts.com/materials/416-camel-built-from-lego-ev3-mindstorms). Frame, gear train, legs and gait are our own.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Drive.** An axle joiner couples both motors. On each side three 24-tooth gears turn the same way, with an 8-tooth gear between each pair, 40 units apart. The 8-tooth gears stand 22.5° turned so that the teeth mesh.
2. **Full turn.** The crank pins carry one 15L beam on each side, which moves on a circle of 14.1 units and stays level. The mesh check moves both sides through 360° in steps of 5°. No leg, beam or gear touches another part.
3. **Feet.** For half a turn the robot stands on all four legs, for the other half on its two soles. The change is level, so the robot does not tilt. The calculated margin is 0.53 g to the rear on the soles and 0.76 g on the legs. Masses are estimates.
4. **Direction.** Positive speed on B and C walks forward, about 11 mm for each motor turn (calculated).
5. **Batteries.** The rechargeable battery leaves 20 units to the motors. The left side comes off after two half bushes, then the battery cover is free. The axle fits back into its joiner in four positions, so the guide names the pin holes for refitting.

Friction, gear play and walking on a real floor are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-416
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-416
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 416
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

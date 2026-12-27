# Bevel-wing Bird

Our own design, checked in CAD, not built yet. The idea of a two-legged bird with wings on bevel gears comes from [FLLCasts material 646](https://www.fllcasts.com/materials/646-alice-the-rooster-robot-built-with-lego-mindstorms-ev3). Frame, gear train, feet, wings and gait are our own.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Drive.** An axle joiner couples both motors, so the feet stay half a turn apart. On each side three 24-tooth gears turn the same way, with an 8-tooth gear between each pair, 40 units apart. The 8-tooth gears stand 22.5° turned so that the teeth mesh.
2. **Full turn.** Three crank pins in one line carry each foot, so it moves on a circle of 14.1 units and stays level. The mesh check moves both feet through 360° in steps of 5°, with the wings as drawn and turned 30° each way. No foot, wing, beam or gear touches another part.
3. **Standing.** The feet take turns: the left one stands from about 230° to 50° of the motor turn, the right one from 50° to 230°. The toes reach 110 units past the middle. The calculated margin on one foot is never below 0.37 g. Masses are estimates.
4. **Direction.** Positive speed on B and C walks forward, about 23 mm for each motor turn (calculated).
5. **Wings.** Two 12-tooth bevel gears, one of them turned half a tooth (15°). The wings are free for 40° each way from the drawn position, the guide allows 30°.
6. **Batteries.** The rechargeable battery leaves 11 units to the parts below. The left side comes off after the left wing and two half bushes, then the battery cover is free. The axle fits back into its joiner in four positions, so the guide names the pin holes for refitting.

Friction, gear play and walking on a real floor are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-646
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-646
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 646
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

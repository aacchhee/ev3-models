# Rocking Ice Bird

Our own design, checked in CAD, not built yet. The idea of an upright bird with the screen on its belly comes from [FLLCasts material 373](https://www.fllcasts.com/materials/373-penguin-lego-mindstorms-robot). Frame, legs, wings and sensor mount are our own.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Body.** Each motor hangs on three pins in a white beam. The top pin also goes into the EV3. The left motor stands 4 units in front of the upper tab of the battery cover. It has to come off its three pins before the battery can come out. The charging socket stays free.
2. **Lean.** Both feet are pinned to the motor hubs. The mesh check turns the body 45° forward and back in steps of 1°. No part touches the feet, and the body stays at least 60 units above the floor.
3. **Balance.** The calculated margin is 0.50 g upright, 0.39 g at 30° forward and 0.30 g at 30° back. Masses are estimates. The program limit is 30° each way.
4. **Direction.** Positive speed on B and C leans the bird forward.
5. **Leads.** The shortest paths are 27 cm from the sensor down the back to port 4 (35 cm lead) and 11 cm for the motors (25 cm leads).

The bird does not walk. Whether the switched-off motors hold the body in every position is not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-373
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-373
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 373
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

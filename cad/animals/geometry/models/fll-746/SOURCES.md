# Tidepool Crab

Our own design, checked in CAD, not built yet. The idea of a six-legged crab that walks sideways comes from [FLLCasts material 746](https://www.fllcasts.com/materials/746-sebastian-a-crab-robot-built-with-lego-mindstorms-ev3). Frame, gears, legs and claws are our own. Two wide middle legs are fixed to the body. Four outer legs hang on two beams that run in a circle. For less than half a turn the outer legs carry the body one step to the side. Then the middle legs carry it while the outer legs swing back.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Drive.** The medium motor turns 8 teeth against 40. A gear with 24 teeth links both shafts, so all four cranks stay parallel. Each crank pin sits 20 units from its shaft.
2. **Full turn.** No shaft crosses the plane of a moving beam. A sweep in steps of 2° is free with the plain cover and with the rechargeable battery.
3. **Steps.** The outer legs stand for 155° of the turn and carry the body 38.6 units (15.4 mm) sideways. They lift it by 16 units. In the air they clear the ground by up to 23 units. All feet on the ground move together, so none has to slip.
4. **Balance.** The calculated margin is at least 0.45 g on the middle legs and 0.83 g on the outer legs. Masses are estimates.
5. **Middle legs.** Each leg has two pins. The 9L axles with bushes tie the leg tips together.
6. **Battery.** Pull out the eight red pins and lift the EV3 off.
7. **Lead.** The path straight behind the motor socket is free for the whole turn. The lead runs up between the middle leg and the moving beam.
8. **Ground clearance.** The motor is 19 units above the ground when the crab stands on its middle legs. The guide asks for a flat, smooth floor.
9. **Direction.** Positive speed on A walks towards ports 1 to 4. This follows from the motor pose and the gears.

Friction and the real step are not tested. The CAD leaves out the lead and the batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-746
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-746
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 746
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

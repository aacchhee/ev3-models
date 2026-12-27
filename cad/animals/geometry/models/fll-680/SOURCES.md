# Geared Mantis

Our own design, checked in CAD, not built yet. The idea of a mantis with pincers comes from [FLLCasts material 680](https://www.fllcasts.com/materials/680-mantissa-a-lego-mindstorms-ev3-mantis-robot) and its [head module](https://www.fllcasts.com/materials/972-mantis-head-and-pincers-from-lego-mindstorms-ev3). Frame, wheels, gears, pincers and mast are our own. Two large motors drive the wheels. A medium motor opens and closes the pincers.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Front frame.** Each cross block sits on two pins, so the three 9L beams lock both motors.
2. **Wheels.** Bushes on both sides of the hub and outside the wheel stop each 8L axle.
3. **Pincers.** Two gears with 16 teeth turn the arms against each other. At 15° open the root of the right arm touches the front cross block, at 8° closed the arms meet. The guide allows 10° open and 5° closed. The tips stand 38 mm apart in the drawn pose, 76 mm at 10° open and 18 mm at 5° closed.
4. **Mast.** The 9L beam to the EV3 stops the mast from tipping.
5. **Balance.** The calculated margin is 0.30 to 0.32 g to the front, 0.84 g to the rear and 0.70 g to the side. The wheels carry 72 percent of the weight. Masses are estimates.
6. **Batteries.** The plain cover and the rechargeable battery both fit. The EV3 comes off after the 9L beam on its side.
7. **Leads.** The socket of the medium motor has 75 units of room below the sensor. Its lead leaves to the front. Ports 1 to 3 are 24 units behind the mast, so the sensor uses port 4.
8. **Direction.** Positive speed on B and C drives with the pincers first. Positive speed on A closes the pincers. Both follow from the motor poses.

Friction, gear play and grip are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-680
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-680
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 680
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

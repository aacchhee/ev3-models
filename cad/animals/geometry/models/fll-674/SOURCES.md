# Trunk Lifter

Our own design, checked in CAD, not built yet. The idea of a standing animal with a trunk comes from [FLLCasts material 674](https://www.fllcasts.com/materials/674-elephant-lego-mindstorms-ev3-robot-that-looks-like-an-elephant). Body, head hanger, trunk and feet are our own. The legs do not move. One large motor lifts and lowers the trunk.

## Fit checks

Lengths are LDraw units (0.4 mm).

1. **Head.** Two L beams hold the motor rib by two pins each. One reaches the front pair of cross blocks, the other the rear pair. The motor cannot swing.
2. **Trunk travel.** The mesh check turns the trunk to 24° up and 24° down. Nothing touches. At 25° down the tip meets the floor, at 26° up it meets the sensor. Programs stay within 20°.
3. **Feet.** Each rim rests against two bushes under the leg frame, so the load does not depend on friction. The cross hole of the rim is on top and holds the axle over its full 20 units. The axles end 22 units above the floor.
4. **Balance.** The calculated margin is 0.39 g to the front, 0.69 g to the rear and 0.62 g to the side for every trunk position. Masses are estimates.
5. **Batteries.** The plain cover and the rechargeable battery both fit. The EV3 pulls straight up off four pins.
6. **Leads.** The motor lead runs from the tail end of the motor up to port B, the sensor lead to port 4. Both are 25 cm long.

Friction, play and lifting are not tested. The CAD leaves out leads and batteries.

## Rebuild

Use Python 3.11 or newer with NumPy (and python-fcl for the last check), Node 22.15 or newer and a scratch directory containing the [pinned LDraw ZIP](../../../prepare.py). From this folder run the following commands, substituting the path for SCRATCH.

```sh
python -B assemble.py SCRATCH
python -B ../kit.py fll-674
python -B ../../check.py SCRATCH/ldraw-library.zip model.ldr
python -B ../check_fieldguide.py --replay SCRATCH fll-674
python -B ../check_animal_fit.py SCRATCH/ldraw-library.zip --ids 674
quarto render guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).

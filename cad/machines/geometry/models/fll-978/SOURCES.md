# Frame Clock

Our own design, checked in CAD, not built yet. The idea of a clock with two motors comes from [FLLCasts material 978](https://www.fllcasts.com/materials/978-chronos-lego-mindstorms-ev3-clock-robot). Our frames, dial, hands and the place of the EV3 are different. The front motor turns the short hand on port B, the rear motor turns the long hand on port C.

## Fit checks

1. **Hands.** Both turn through a full 360° without touching anything, checked every 3°. They reach 28 and 44 mm from the hub. The dial opens at 60 mm. 8 mm lie between the two hands. Seen from the front, the front motor hides more than half of both hands between 6 and 8 o’clock.
2. **Direction.** Both motors sit the same way round. A positive speed turns both hands clockwise, seen from the front. There are no gears.
3. **Rear motor.** With the 12L axle pulled 28 mm forward the motor goes straight down onto its two pins, with the long hand already on it.
4. **EV3.** It stands on its own two beams and hangs on the right frame by two pins. It slides off to the right, below the dial. The plain cover and the rechargeable battery both fit. The cover overlaps a white beam by about 1 mm on its way out. Without the EV3 the centre of mass is about 80 mm high and only about 10 mm inside the right edge, so the clock is laid down.
5. **Balance.** Calculated with estimated masses: the centre of mass lies 48 mm above the table and 48 mm inside the nearest edge.
6. **Leads.** The motor sockets face down, 25 mm above the feet. The leads must be in the motors before the motors go on. The way to ports B and C is about 15 cm from the rear motor and 22 cm from the front motor.

Friction, motor heat and the play of the dial on its axle are not tested. The CAD leaves out leads and the battery.

## Rebuild

From the parent folder, with the [pinned LDraw ZIP](../../../prepare.py) in SCRATCH, Python with NumPy, and Node:

```sh
python -B fll-978/assemble.py SCRATCH
python -B fll-978/fit.py
python -B ../check.py SCRATCH/ldraw-library.zip fll-978/model.ldr
python -B check_fieldguide.py --replay SCRATCH fll-978
quarto render fll-978/guide.qmd --to html
```

All pictures are rendered from LDraw geometry. See the [counted inventory](parts.md) and the [kit comparison](kit.md). Keep the [part author notices and licences](credits.json).
